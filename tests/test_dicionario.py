"""Toda coluna de silver e gold tem comentário, e as chaves do modelo estão declaradas."""

import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src" / "05_governanca"))
sys.path.insert(0, str(RAIZ / "src" / "03_silver"))

from dicionario import COMENTARIOS, ESQUEMA_GOLD, TABELAS, ddl, esquema_silver, tabela_gold  # noqa: E402
from regras import PADRONIZACAO  # noqa: E402

GOLD = {
    "dim_data", "dim_produto", "dim_cliente", "dim_canal", "dim_regiao",
    "fato_vendas", "fato_metas", "fato_chamados",
}


def test_silver_completa():
    for entidade, colunas in PADRONIZACAO.items():
        assert set(colunas) <= set(COMENTARIOS[f"silver.{entidade}"])
        quarentena = COMENTARIOS[f"silver.quarentena_{entidade}"]
        assert set(colunas) | {"motivo_quarentena", "_arquivo_origem"} <= set(quarentena)
    assert {"__START_AT", "__END_AT"} <= set(COMENTARIOS["silver.clientes_historico"])


def test_toda_tabela_e_coluna_tem_comentario_util():
    for tabela, colunas in COMENTARIOS.items():
        assert TABELAS[tabela].strip()
        for coluna, comentario in colunas.items():
            assert len(comentario) > 10 and comentario.lower() != coluna.lower(), (tabela, coluna)


def test_gold_do_prd_com_chave_primaria():
    assert set(ESQUEMA_GOLD) == GOLD
    for tabela in GOLD:
        assert "PRIMARY KEY" in tabela_gold(tabela, "cat")["schema"]


def test_chaves_estrangeiras():
    total = sum(tabela_gold(t, "cat")["schema"].count("FOREIGN KEY") for t in GOLD)
    assert total == 8
    assert "REFERENCES cat.gold.fato_vendas(id_venda)" in tabela_gold("fato_chamados", "cat")["schema"]


def test_ddl_escapa_aspas():
    assert "COMMENT 'caixa d''agua'" in ddl([("a", "STRING")], {"a": "caixa d'agua"})


def colunas_de(schema):
    return [(linha.split()[0], linha.split()[1]) for linha in schema.split(",\n")]


def test_schema_da_silver_segue_a_ordem_das_colunas():
    # o pipeline só grava comentário de coluna quando o schema é declarado
    for entidade, colunas in PADRONIZACAO.items():
        validos = [c for c, _ in colunas_de(esquema_silver(f"silver.{entidade}"))]
        assert validos == [*colunas, "_arquivo_origem", "_data_carga"]
        quarentena = colunas_de(esquema_silver(f"silver.quarentena_{entidade}"))
        assert [c for c, _ in quarentena] == [*colunas, "motivo_quarentena", "_arquivo_origem"]
        assert {t for _, t in quarentena} == {"STRING"}


def test_tipos_da_silver():
    vendas = dict(colunas_de(esquema_silver("silver.vendas")))
    assert vendas["data_venda"] == "DATE"
    assert vendas["quantidade"] == "INT"
    assert vendas["preco_unitario"] == "DECIMAL(14,2)"
    assert vendas["_data_carga"] == "TIMESTAMP"
    assert dict(colunas_de(esquema_silver("silver.reconciliacao")))["linhas_bronze"] == "BIGINT"
