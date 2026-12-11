"""Camada bronze: cópia fiel das origens.

Entrada: /Volumes/<catalogo>/landing/arquivos/<entidade>/
Saída:   bronze.<entidade>, tudo em texto, com _arquivo_origem e _data_carga.
Sem regra de negócio. O Auto Loader lê cada arquivo uma única vez.
"""

from pyspark import pipelines as dp
from pyspark.sql import functions as F

CATALOGO = spark.conf.get("catalogo")
FORMATOS = {
    "vendas": "csv",
    "produtos": "csv",
    "canais": "csv",
    "regioes": "csv",
    "metas": "csv",
    "clientes": "json",
    "chamados": "json",
}


def declarar(entidade: str, formato: str) -> None:
    @dp.table(
        name=f"bronze.{entidade}",
        comment=f"Cópia fiel dos arquivos de {entidade}, em texto, com metadados de carga",
    )
    def tabela():
        leitura = spark.readStream.format("cloudFiles").option("cloudFiles.format", formato)
        if formato == "csv":
            leitura = leitura.option("header", "true")
        return (
            leitura.load(f"/Volumes/{CATALOGO}/landing/arquivos/{entidade}/")
            .withColumn("_arquivo_origem", F.col("_metadata.file_path"))
            .withColumn("_data_carga", F.current_timestamp())
        )


for entidade, formato in FORMATOS.items():
    declarar(entidade, formato)
