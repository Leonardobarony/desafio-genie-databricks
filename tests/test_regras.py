"""As regras da silver cobrem toda sujeira do PRD §5 que vai para a quarentena."""

import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src" / "03_silver"))
sys.path.insert(0, str(RAIZ / "src" / "01_geracao"))

from regras import CHAVES, ORDEM, PADRONIZACAO, REGRAS  # noqa: E402

QUARENTENA = {
    ("vendas", "chave_nula"): ["chaves_preenchidas"],
    ("chamados", "chave_nula"): ["chaves_preenchidas"],
    ("vendas", "chave_orfa"): ["produto_existente"],
    ("chamados", "chave_orfa"): ["venda_existente"],
    ("vendas", "quantidade_ou_preco_invalido"): ["quantidade_positiva", "preco_positivo"],
    ("produtos", "dominio_invalido"): ["linha_valida"],
    ("clientes", "dominio_invalido"): ["uf_valida"],
    ("chamados", "dominio_invalido"): ["status_valido"],
    ("chamados", "anterior_a_venda"): ["abertura_apos_venda"],
    ("vendas", "data_invalida"): ["data_valida"],
    ("chamados", "data_invalida"): ["data_abertura_valida"],
}


@pytest.mark.parametrize("sujeira,regras", QUARENTENA.items())
def test_toda_sujeira_tem_regra(sujeira, regras):
    for regra in regras:
        assert regra in REGRAS[sujeira[0]]


def test_toda_entidade_tem_padronizacao_regras_e_chave():
    from gerador import gerar

    lote = gerar(42).lotes["lote_1"]
    assert set(PADRONIZACAO) == set(REGRAS) == set(CHAVES) == set(ORDEM) == set(lote)
    for entidade, linhas in lote.items():
        assert list(PADRONIZACAO[entidade]) == list(linhas[0]), entidade
        assert set(CHAVES[entidade]) <= set(PADRONIZACAO[entidade])


def test_referenciadas_vem_antes():
    assert ORDEM.index("produtos") < ORDEM.index("vendas")
    assert ORDEM.index("clientes") < ORDEM.index("vendas")
    assert ORDEM.index("canais") < ORDEM.index("vendas")
    assert ORDEM.index("vendas") < ORDEM.index("chamados")
