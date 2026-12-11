"""Gabarito (calculado na gold) igual à conferência independente (calculada na silver).

Compara os dois arquivos de respostas; não consulta o workspace.
"""

import json
from pathlib import Path

import pytest

BENCHMARK = Path(__file__).resolve().parents[1] / "benchmark"
GABARITO = json.loads((BENCHMARK / "respostas" / "respostas.json").read_text(encoding="utf-8"))
CONFERENCIA = json.loads((BENCHMARK / "conferencia" / "respostas.json").read_text(encoding="utf-8"))


def n(valor, escala=1):
    return round(float(valor) * escala, 2)


# pergunta: (como ler o gabarito, como ler a conferência)
LEITURA = {
    1: (lambda r: n(r["chamados"]), lambda r: n(r["chamados"])),
    2: (lambda r: n(r["produtos"]), lambda r: n(r["produtos"])),
    3: (lambda r: (r["regiao"], n(r["receita_liquida"])),) * 2,
    4: (lambda r: (r["produto"], n(r["receita_liquida"])), lambda r: (r["nome"], n(r["receita_liquida"]))),
    5: (lambda r: (r["tipo_canal"], n(r["ticket_medio"])),) * 2,
    6: (
        lambda r: (n(r["setembro_2026"]), n(r["outubro_2026"]), n(r["variacao_pct"])),
        lambda r: (n(r["receita_set_2026"]), n(r["receita_out_2026"]), n(r["variacao_pct"])),
    ),
    7: (
        lambda r: (r["linha"], n(r["jan_nov_2025"]), n(r["jan_nov_2026"]), n(r["variacao_pct"])),
        lambda r: (r["linha"], n(r["receita_2025"]), n(r["receita_2026"]), n(r["variacao_pct"])),
    ),
    8: (
        lambda r: (int(r["mes"][5:7]), n(r["receita_acumulada"])),
        lambda r: (int(r["mes"]), n(r["receita_acumulada"])),
    ),
    9: (lambda r: (r["linha"], n(r["taxa_acionamento"], 100)), lambda r: (r["linha"], n(r["taxa_pct"]))),
    10: (lambda r: (r["regiao"], n(r["atingimento"], 100)), lambda r: (r["regiao"], n(r["atingimento_pct"]))),
    11: (
        lambda r: (r["canal"], n(r["chamados_em_garantia"])),
        lambda r: (r["canal"], n(r["chamados_garantia"])),
    ),
}
LEITURA[12] = LEITURA[3]
LEITURA[13] = LEITURA[10]


@pytest.mark.parametrize("numero", range(1, 14))
def test_dois_caminhos_dao_a_mesma_resposta(numero):
    do_gabarito, da_conferencia = LEITURA[numero]
    esquerda = [do_gabarito(r) for r in GABARITO[str(numero)]]
    direita = [da_conferencia(r) for r in CONFERENCIA[str(numero)]]
    # a ordem das linhas não faz parte da resposta, exceto no ranking
    if numero != 4:
        esquerda, direita = sorted(esquerda), sorted(direita)
    assert esquerda == direita
