"""Camada silver: tipar, padronizar, validar e deduplicar.

Entrada: bronze.<entidade>
Saída:   silver.<entidade>               registros válidos, sem duplicata
         silver.quarentena_<entidade>    inválidos, com motivo e arquivo de origem
         silver.reconciliacao            bronze = válidas + quarentena + duplicatas
Ordem: padronizar, validar e só então deduplicar as válidas.
"""

import sys
from functools import reduce

from pyspark import pipelines as dp
from pyspark.sql import Window
from pyspark.sql import functions as F

sys.path.append(f"{spark.conf.get('fonte')}/03_silver")
sys.path.append(f"{spark.conf.get('fonte')}/05_governanca")
from dicionario import TABELAS, esquema_silver  # noqa: E402
from regras import CHAVES, ORDEM, PADRONIZACAO, REFERENCIAS, REGRAS  # noqa: E402


def declarar(entidade: str) -> None:
    regras = REGRAS[entidade]

    @dp.materialized_view(name=f"{entidade}_avaliado", private=True)
    @dp.expect_all(regras)
    def avaliado():
        bruto = spark.read.table(f"bronze.{entidade}")
        originais = [c for c in bruto.columns if not c.startswith("_")]
        df = bruto.select(
            F.struct(*originais).alias("_original"),
            *[F.expr(e).alias(c) for c, e in PADRONIZACAO[entidade].items()],
            "_arquivo_origem",
            "_data_carga",
        )
        for coluna, tabela, chave, valor, nome in REFERENCIAS.get(entidade, []):
            referencia = (
                spark.read.table(f"silver.{tabela}")
                .select(F.col(chave).alias("_chave"), F.col(valor).alias(nome))
                .dropDuplicates(["_chave"])  # clientes tem várias versões por id
            )
            df = df.join(referencia, df[coluna] == referencia["_chave"], "left").drop("_chave")
        falhas = [
            F.when(~F.coalesce(F.expr(condicao), F.lit(False)), F.lit(nome))
            for nome, condicao in regras.items()
        ]
        return df.withColumn("motivo_quarentena", F.concat_ws(", ", *falhas))

    @dp.materialized_view(
        name=f"silver.{entidade}",
        comment=TABELAS[f"silver.{entidade}"],
        schema=esquema_silver(f"silver.{entidade}"),
    )
    def validos():
        mais_recente = Window.partitionBy(*CHAVES[entidade]).orderBy(
            F.col("_data_carga").desc(), F.col("_arquivo_origem").desc()
        )
        return (
            spark.read.table(f"{entidade}_avaliado")
            .where("motivo_quarentena = ''")
            .withColumn("_ordem", F.row_number().over(mais_recente))
            .where("_ordem = 1")
            .select(*PADRONIZACAO[entidade], "_arquivo_origem", "_data_carga")
        )

    @dp.materialized_view(
        name=f"silver.quarentena_{entidade}",
        comment=TABELAS[f"silver.quarentena_{entidade}"],
        schema=esquema_silver(f"silver.quarentena_{entidade}"),
    )
    def quarentena():
        # mesma ordem do schema (o JSON chega em ordem alfabética)
        originais = [f"_original.{c}" for c in PADRONIZACAO[entidade]]
        return (
            spark.read.table(f"{entidade}_avaliado")
            .where("motivo_quarentena <> ''")
            .select(*originais, "motivo_quarentena", "_arquivo_origem")
        )


for entidade in ORDEM:
    declarar(entidade)


@dp.materialized_view(
    name="silver.reconciliacao",
    comment=TABELAS["silver.reconciliacao"],
    schema=esquema_silver("silver.reconciliacao"),
)
def reconciliacao():
    def contar(tabela, coluna, filtro="true"):
        return spark.read.table(tabela).where(filtro).agg(F.count(F.lit(1)).alias(coluna))

    partes = []
    for entidade in ORDEM:
        partes.append(
            contar(f"bronze.{entidade}", "linhas_bronze")
            .crossJoin(contar(f"silver.{entidade}", "linhas_validas"))
            .crossJoin(contar(f"silver.quarentena_{entidade}", "linhas_quarentena"))
            .crossJoin(contar(f"{entidade}_avaliado", "aprovadas", "motivo_quarentena = ''"))
            .select(
                F.lit(entidade).alias("entidade"),
                "linhas_bronze",
                "linhas_validas",
                "linhas_quarentena",
                (F.col("aprovadas") - F.col("linhas_validas")).alias("duplicatas_removidas"),
            )
        )
    return reduce(lambda a, b: a.unionByName(b), partes)
