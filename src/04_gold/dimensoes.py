"""Dimensões da gold, com comentários, PK e FK.

Entrada: silver
Saída:   gold.dim_data, dim_regiao, dim_produto, dim_canal, dim_cliente (SCD2)
"""

import sys

from pyspark import pipelines as dp

sys.path.append(f"{spark.conf.get('fonte')}/05_governanca")
from dicionario import tabela_gold  # noqa: E402

CATALOGO = spark.conf.get("catalogo")


@dp.materialized_view(name="gold.dim_data", **tabela_gold("dim_data", CATALOGO))
def dim_data():
    return spark.sql(
        "select explode(sequence(date'2024-12-01', date'2026-11-30')) as data"
    ).selectExpr(
        "data",
        "year(data) as ano",
        "quarter(data) as trimestre",
        "month(data) as mes",
        "element_at(array('janeiro','fevereiro','março','abril','maio','junho','julho',"
        "'agosto','setembro','outubro','novembro','dezembro'), month(data)) as nome_mes",
        "cast(date_trunc('MONTH', data) as date) as inicio_mes",
    )


@dp.materialized_view(name="gold.dim_regiao", **tabela_gold("dim_regiao", CATALOGO))
def dim_regiao():
    return spark.read.table("silver.regioes").select("uf", "estado", "regiao")


@dp.materialized_view(name="gold.dim_produto", **tabela_gold("dim_produto", CATALOGO))
def dim_produto():
    return spark.read.table("silver.produtos").select("id_produto", "nome", "linha", "preco_lista")


@dp.materialized_view(name="gold.dim_canal", **tabela_gold("dim_canal", CATALOGO))
def dim_canal():
    return spark.read.table("silver.canais").select("id_canal", "nome", "tipo")


@dp.materialized_view(name="gold.dim_cliente", **tabela_gold("dim_cliente", CATALOGO))
def dim_cliente():
    historico = spark.read.table("silver.clientes_historico").selectExpr(
        "concat(id_cliente, '-', date_format(__START_AT, 'yyyyMMddHHmmss')) as sk_cliente",
        "id_cliente",
        "segmento",
        "cidade",
        "uf",
        "cast(__START_AT as date) as valido_de",
        "cast(__END_AT as date) as valido_ate",
        "__END_AT is null as versao_atual",
    )
    # o join garante que dim_regiao exista antes, por causa da FK
    return historico.join(spark.read.table("gold.dim_regiao").select("uf"), "uf", "left_semi")
