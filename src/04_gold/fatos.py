"""Fatos da gold, com comentários, PK e FK.

Entrada: silver e dimensões da gold
Saída:   gold.fato_vendas, fato_metas, fato_chamados
Os joins "left_semi" também garantem que a tabela referenciada pela FK exista antes.
"""

import sys

from pyspark import pipelines as dp
from pyspark.sql import functions as F

sys.path.append(f"{spark.conf.get('fonte')}/05_governanca")
from dicionario import tabela_gold  # noqa: E402

CATALOGO = spark.conf.get("catalogo")


def existentes(df, tabela: str, coluna: str, chave: str):
    referencia = spark.read.table(tabela).select(F.col(chave).alias("_chave"))
    return df.join(referencia, df[coluna] == referencia["_chave"], "left_semi")


@dp.materialized_view(name="gold.fato_vendas", **tabela_gold("fato_vendas", CATALOGO))
def fato_vendas():
    v = spark.read.table("silver.vendas").alias("v")
    c = spark.read.table("gold.dim_cliente").alias("c")
    # versão do cliente válida na data da venda
    na_data = F.expr(
        "v.id_cliente = c.id_cliente and v.data_venda >= c.valido_de "
        "and (c.valido_ate is null or v.data_venda < c.valido_ate)"
    )
    df = v.join(c, na_data, "left").selectExpr(
        "v.id_venda",
        "v.id_pedido",
        "v.data_venda",
        "c.sk_cliente",
        "v.id_produto",
        "v.id_canal",
        "v.status",
        "v.quantidade",
        "v.preco_unitario",
        "v.valor_desconto",
        "v.valor_devolucao",
        "v.valor_impostos",
        "cast(v.quantidade * v.preco_unitario as decimal(18,2)) as receita_bruta",
        "cast(case when v.status = 'concluida' then v.quantidade * v.preco_unitario "
        "- v.valor_desconto - v.valor_devolucao - v.valor_impostos else 0 end as decimal(18,2)) "
        "as receita_liquida",
    )
    df = existentes(df, "gold.dim_data", "data_venda", "data")
    df = existentes(df, "gold.dim_produto", "id_produto", "id_produto")
    return existentes(df, "gold.dim_canal", "id_canal", "id_canal")


@dp.materialized_view(name="gold.fato_metas", **tabela_gold("fato_metas", CATALOGO))
def fato_metas():
    df = spark.read.table("silver.metas").select("mes", "regiao", "linha", "valor_meta")
    return existentes(df, "gold.dim_data", "mes", "data")


@dp.materialized_view(name="gold.fato_chamados", **tabela_gold("fato_chamados", CATALOGO))
def fato_chamados():
    ch = spark.read.table("silver.chamados").alias("ch")
    v = spark.read.table("gold.fato_vendas").alias("v")
    df = ch.join(v, F.expr("ch.id_venda = v.id_venda"), "inner").selectExpr(
        "ch.id_chamado",
        "ch.id_venda",
        "ch.data_abertura",
        "ch.data_fechamento",
        "ch.tipo_defeito",
        "ch.status",
        "datediff(ch.data_abertura, v.data_venda) as dias_apos_venda",
        "ch.data_abertura <= add_months(v.data_venda, 12) as em_garantia",
    )
    return existentes(df, "gold.dim_data", "data_abertura", "data")
