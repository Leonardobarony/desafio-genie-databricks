"""Histórico de clientes (SCD tipo 2) com AUTO CDC.

Entrada: bronze.clientes (streaming)
Saída:   silver.clientes_historico, com __START_AT e __END_AT por versão.
Registros fora de ordem são tratados pelo AUTO CDC usando atualizado_em.
"""

import sys

from pyspark import pipelines as dp
from pyspark.sql import functions as F

sys.path.append(f"{spark.conf.get('fonte')}/03_silver")
from regras import PADRONIZACAO, REGRAS  # noqa: E402

sys.path.append(f"{spark.conf.get('fonte')}/05_governanca")
from dicionario import COMENTARIOS, TABELAS, ddl  # noqa: E402

TIPOS = [
    ("id_cliente", "STRING"),
    ("segmento", "STRING"),
    ("cidade", "STRING"),
    ("uf", "STRING"),
    ("atualizado_em", "TIMESTAMP"),
    ("__START_AT", "TIMESTAMP"),
    ("__END_AT", "TIMESTAMP"),
]


@dp.temporary_view(name="clientes_para_historico")
def clientes_para_historico():
    df = spark.readStream.table("bronze.clientes").select(
        *[F.expr(e).alias(c) for c, e in PADRONIZACAO["clientes"].items()]
    )
    return df.where(" and ".join(f"coalesce({r}, false)" for r in REGRAS["clientes"].values()))


dp.create_streaming_table(
    name="silver.clientes_historico",
    comment=TABELAS["silver.clientes_historico"],
    schema=ddl(TIPOS, COMENTARIOS["silver.clientes_historico"]),
)

dp.create_auto_cdc_flow(
    target="silver.clientes_historico",
    source="clientes_para_historico",
    keys=["id_cliente"],
    sequence_by=F.col("atualizado_em"),
    stored_as_scd_type="2",
)
