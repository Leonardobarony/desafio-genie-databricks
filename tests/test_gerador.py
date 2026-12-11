"""Gerador de dados sintéticos: volumes, sujeira do PRD §5 e histórias da demo."""

import csv
import json
import sys
from collections import Counter, defaultdict
from datetime import date, datetime
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src" / "01_geracao"))

from gerador import gerar, gravar  # noqa: E402

INICIO, FIM = date(2024, 12, 1), date(2026, 11, 30)
LINHAS = {"refrigeração", "lavanderia", "cocção", "portáteis"}
STATUS_CHAMADO = {"aberto", "em_andamento", "fechado"}


@pytest.fixture(scope="module")
def dados():
    return gerar(42)


def todas(dados, entidade):
    return [r for lote in ("lote_1", "lote_2") for r in dados.lotes[lote].get(entidade, [])]


def data(texto):
    for formato in ("%Y-%m-%d", "%d/%m/%Y", "%Y%m%d"):
        try:
            return datetime.strptime(texto or "", formato).date()
        except ValueError:
            pass
    return None


def unicas(linhas):
    return list({tuple(r.items()): r for r in linhas}.values())


@pytest.fixture(scope="module")
def limpo(dados):
    """Reproduz, de forma simples, o que a silver deve aceitar."""
    ufs = {r["uf"]: r["regiao"] for r in todas(dados, "regioes")}
    # as grafias conhecidas só diferem em caixa, acento e espaços
    simples = lambda t: (t or "").strip().lower().translate(str.maketrans("çãá", "caa"))
    linha_de = {simples(x): x for x in LINHAS}
    produtos = {
        r["id_produto"]: linha_de[simples(r["linha"])]
        for r in todas(dados, "produtos")
        if simples(r["linha"]) in linha_de
    }
    tipos = {}
    for r in todas(dados, "canais"):
        t = simples(r["tipo"])
        tipos[r["id_canal"]] = (
            "e-commerce próprio" if "commerce" in t else "revenda" if "revend" in t else "varejista"
        )
    clientes = defaultdict(list)
    for r in unicas(todas(dados, "clientes")):
        if r["uf"] in ufs:
            clientes[r["id_cliente"]].append((date.fromisoformat(r["atualizado_em"][:10]), r["uf"]))
    for versoes in clientes.values():
        versoes.sort()
    vendas = {}
    for r in unicas(todas(dados, "vendas")):
        dia = data(r["data_venda"])
        if not (r["id_venda"] and r["id_cliente"] in clientes and r["id_produto"] in produtos):
            continue
        if dia is None or int(r["quantidade"]) <= 0 or float(r["preco_unitario"]) <= 0:
            continue
        uf = [u for d, u in clientes[r["id_cliente"]] if d <= dia][-1]
        liquida = 0.0
        if r["status"] == "concluida":
            liquida = (
                int(r["quantidade"]) * float(r["preco_unitario"])
                - float(r["valor_desconto"])
                - float(r["valor_devolucao"])
                - float(r["valor_impostos"])
            )
        vendas[r["id_venda"]] = {
            **r,
            "dia": dia,
            "liquida": liquida,
            "linha": produtos[r["id_produto"]],
            "tipo_canal": tipos[r["id_canal"]],
            "regiao": ufs[uf],
        }
    return {"vendas": vendas, "produtos": produtos, "clientes": clientes}


def test_mesma_semente_mesma_saida(dados):
    outra = gerar(42)
    assert outra.lotes == dados.lotes
    assert outra.sujeira == dados.sujeira


def test_volumes(dados, limpo):
    assert 95_000 <= len(todas(dados, "vendas")) <= 105_000
    assert len(limpo["produtos"]) == 200
    assert 4_800 <= len({r["id_cliente"] for r in todas(dados, "clientes")}) <= 5_200
    assert 18 <= len(todas(dados, "canais")) <= 22
    assert len(todas(dados, "regioes")) == 27
    assert 7_200 <= len(todas(dados, "chamados")) <= 8_800
    assert len({(r["mes"], r["regiao"], r["linha"]) for r in todas(dados, "metas")}) == 24 * 5 * 4


def test_datas_dentro_do_periodo(dados):
    for entidade, coluna in (("vendas", "data_venda"), ("chamados", "data_abertura")):
        dias = [d for d in (data(r[coluna]) for r in todas(dados, entidade)) if d]
        assert INICIO <= min(dias) and max(dias) <= FIM


def test_lote_2_e_so_novembro_de_2026(dados):
    for entidade, coluna in (("vendas", "data_venda"), ("chamados", "data_abertura")):
        for lote, eh_novembro in (("lote_1", False), ("lote_2", True)):
            dias = [d for d in (data(r[coluna]) for r in dados.lotes[lote][entidade]) if d]
            assert dias
            assert all((d >= date(2026, 11, 1)) == eh_novembro for d in dias)
    assert {r["mes"] for r in dados.lotes["lote_2"]["metas"]} == {"2026-11-01"}


TAXAS = {
    ("vendas", "duplicado"): 0.02,
    ("clientes", "duplicado"): 0.02,
    ("metas", "duplicado"): 0.02,
    ("vendas", "formato_data"): 0.10,
    ("chamados", "formato_data"): 0.10,
    ("vendas", "chave_nula"): 0.005,
    ("chamados", "chave_nula"): 0.005,
    ("clientes", "descritivo_nulo"): 0.02,
    ("produtos", "descritivo_nulo"): 0.02,
    ("vendas", "chave_orfa"): 0.005,
    ("chamados", "chave_orfa"): 0.005,
    ("vendas", "quantidade_ou_preco_invalido"): 0.005,
    ("produtos", "dominio_invalido"): 0.01,
    ("clientes", "dominio_invalido"): 0.01,
    ("chamados", "dominio_invalido"): 0.01,
    ("canais", "grafia"): 0.05,
    ("produtos", "grafia"): 0.05,
    ("chamados", "anterior_a_venda"): 0.003,
}


@pytest.mark.parametrize("chave,taxa", TAXAS.items())
def test_taxa_de_sujeira(dados, chave, taxa):
    obtida = dados.sujeira[chave] / len(todas(dados, chave[0]))
    assert 0.5 * taxa <= obtida <= 1.5 * taxa


def test_sujeira_declarada_existe_nos_dados(dados, limpo):
    s = dados.sujeira
    for entidade in ("vendas", "clientes", "metas"):
        linhas = todas(dados, entidade)
        assert len(linhas) - len(unicas(linhas)) == s[entidade, "duplicado"]

    vendas = unicas(todas(dados, "vendas"))
    chaves = ("id_venda", "id_pedido", "id_cliente", "id_produto", "id_canal")
    assert sum(any(not r[c] for c in chaves) for r in vendas) == s["vendas", "chave_nula"]
    cadastrados = {r["id_produto"] for r in todas(dados, "produtos")}
    assert sum(bool(r["id_produto"]) and r["id_produto"] not in cadastrados for r in vendas) == s["vendas", "chave_orfa"]
    assert sum(int(r["quantidade"]) <= 0 or float(r["preco_unitario"]) <= 0 for r in vendas) == s["vendas", "quantidade_ou_preco_invalido"]
    assert sum(data(r["data_venda"]) is None for r in vendas) == s["vendas", "data_invalida"] > 0

    chamados = todas(dados, "chamados")
    assert sum(not r["id_venda"] for r in chamados) == s["chamados", "chave_nula"]
    ids = {r["id_venda"] for r in vendas}
    assert sum(bool(r["id_venda"]) and r["id_venda"] not in ids for r in chamados) == s["chamados", "chave_orfa"]
    assert sum(r["status"] not in STATUS_CHAMADO for r in chamados) == s["chamados", "dominio_invalido"]
    assert sum(data(r["data_abertura"]) is None for r in chamados) == s["chamados", "data_invalida"] > 0
    antes = 0
    for r in chamados:
        venda, abertura = limpo["vendas"].get(r["id_venda"]), data(r["data_abertura"])
        antes += bool(venda and abertura and abertura < venda["dia"])
    assert antes == s["chamados", "anterior_a_venda"]


def test_cadastro_ruim_nao_arrasta_dado_bom(dados, limpo):
    """Review Focus 2: todo cliente tem versão válida anterior ao período."""
    ids = {r["id_cliente"] for r in todas(dados, "clientes")}
    assert ids == set(limpo["clientes"])
    assert all(v[0][0] <= date(2024, 11, 30) for v in limpo["clientes"].values())
    ruins = dados.sujeira
    esperado = len(unicas(todas(dados, "vendas"))) - sum(
        ruins["vendas", p]
        for p in ("chave_nula", "chave_orfa", "quantidade_ou_preco_invalido", "data_invalida")
    )
    assert len(limpo["vendas"]) == esperado


def soma_por(vendas, chave, filtro):
    total = Counter()
    for v in vendas:
        if filtro(v):
            total[v[chave]] += v["liquida"]
    return total


def test_historia_sazonalidade(limpo):
    meses = Counter()
    for v in limpo["vendas"].values():
        meses[v["dia"].year, v["dia"].month] += v["liquida"]
    media = sum(meses.values()) / len(meses)
    assert meses[2025, 11] > 1.2 * media and meses[2026, 11] > 1.2 * media


def test_historia_ecommerce_cresce_mais(limpo):
    vendas = limpo["vendas"].values()
    antes = soma_por(vendas, "tipo_canal", lambda v: v["dia"].year == 2025 and v["dia"].month <= 11)
    depois = soma_por(vendas, "tipo_canal", lambda v: v["dia"].year == 2026)
    crescimento = {t: depois[t] / antes[t] - 1 for t in antes}
    assert max(crescimento, key=crescimento.get) == "e-commerce próprio"


def test_historia_uma_regiao_bem_abaixo_da_meta(dados, limpo):
    q3 = {"2026-07-01", "2026-08-01", "2026-09-01"}
    meta = Counter()
    for r in unicas(todas(dados, "metas")):
        if r["mes"] in q3:
            meta[r["regiao"]] += float(r["valor_meta"])
    real = soma_por(
        limpo["vendas"].values(), "regiao",
        lambda v: v["dia"].year == 2026 and v["dia"].month in (7, 8, 9),
    )
    atingimento = {r: real[r] / meta[r] for r in meta}
    assert [r for r, a in atingimento.items() if a < 0.90] == ["Nordeste"]
    assert sum(a >= 1.0 for a in atingimento.values()) >= 3


def test_historia_lavanderia_aciona_mais_garantia(dados, limpo):
    unidades, chamados = Counter(), Counter()
    for v in limpo["vendas"].values():
        if v["dia"].year == 2025 and v["status"] == "concluida":
            unidades[v["linha"]] += int(v["quantidade"])
    for r in todas(dados, "chamados"):
        v, abertura = limpo["vendas"].get(r["id_venda"]), data(r["data_abertura"])
        if v and abertura and v["dia"].year == 2025 and r["status"] in STATUS_CHAMADO:
            if 0 <= (abertura - v["dia"]).days <= 365:
                chamados[v["linha"]] += 1
    taxas = sorted(((chamados[x] / unidades[x], x) for x in LINHAS), reverse=True)
    assert taxas[0][1] == "lavanderia"
    assert taxas[0][0] >= 1.5 * taxas[1][0]


def test_gravar(dados, tmp_path):
    gravar(dados, tmp_path)
    with open(tmp_path / "lote_1" / "vendas" / "vendas_lote_1.csv", encoding="utf-8", newline="") as f:
        assert len(list(csv.DictReader(f))) == len(dados.lotes["lote_1"]["vendas"])
    linhas = (tmp_path / "lote_2" / "chamados" / "chamados_lote_2.json").read_text(encoding="utf-8").splitlines()
    assert json.loads(linhas[0]).keys() == dados.lotes["lote_2"]["chamados"][0].keys()
    assert not (tmp_path / "lote_2" / "produtos").exists()
    sujeira = json.loads((tmp_path / "sujeira.json").read_text(encoding="utf-8"))
    assert len(sujeira) == len(dados.sujeira)
