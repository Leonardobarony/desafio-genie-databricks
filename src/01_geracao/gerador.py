"""Gera os dados sintéticos da Electrolux (cenário fictício).

Objetivo: arquivos CSV e JSON Lines em dois lotes, com a sujeira do PRD §5.
Entrada: semente (padrão 42). Saída: <pasta>/<lote>/<entidade>/ e sujeira.json.
Uso: python src/01_geracao/gerador.py --saida data

Primeiro nasce uma base limpa, com as histórias da demo. A sujeira que invalida
um registro entra como linha extra, para nunca derrubar dado bom junto.
"""

import argparse
import csv
import json
import random
from collections import Counter
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path

INICIO, FIM = date(2024, 12, 1), date(2026, 11, 30)
INICIO_LOTE_2 = date(2026, 11, 1)
ITENS_LIMPOS = 97_000
FORMATO_ARQUIVO = {"clientes": "json", "chamados": "json"}  # os demais são CSV

# uf, estado, região
UFS = [
    ("AC", "Acre", "Norte"), ("AL", "Alagoas", "Nordeste"), ("AP", "Amapá", "Norte"),
    ("AM", "Amazonas", "Norte"), ("BA", "Bahia", "Nordeste"), ("CE", "Ceará", "Nordeste"),
    ("DF", "Distrito Federal", "Centro-Oeste"), ("ES", "Espírito Santo", "Sudeste"),
    ("GO", "Goiás", "Centro-Oeste"), ("MA", "Maranhão", "Nordeste"),
    ("MT", "Mato Grosso", "Centro-Oeste"), ("MS", "Mato Grosso do Sul", "Centro-Oeste"),
    ("MG", "Minas Gerais", "Sudeste"), ("PA", "Pará", "Norte"), ("PB", "Paraíba", "Nordeste"),
    ("PR", "Paraná", "Sul"), ("PE", "Pernambuco", "Nordeste"), ("PI", "Piauí", "Nordeste"),
    ("RJ", "Rio de Janeiro", "Sudeste"), ("RN", "Rio Grande do Norte", "Nordeste"),
    ("RS", "Rio Grande do Sul", "Sul"), ("RO", "Rondônia", "Norte"), ("RR", "Roraima", "Norte"),
    ("SC", "Santa Catarina", "Sul"), ("SP", "São Paulo", "Sudeste"), ("SE", "Sergipe", "Nordeste"),
    ("TO", "Tocantins", "Norte"),
]
PESO_REGIAO = {"Sudeste": 43, "Nordeste": 22, "Sul": 17, "Centro-Oeste": 10, "Norte": 8}
# atingimento de meta que cada região deve apresentar
ATINGIMENTO = {"Sudeste": 1.06, "Sul": 1.04, "Centro-Oeste": 1.05, "Norte": 0.96, "Nordeste": 0.82}

# linha: (tipos de produto, preço mínimo, preço máximo, chance de chamado por unidade)
LINHAS = {
    "refrigeração": (["Geladeira", "Freezer", "Frigobar", "Adega"], 1200, 6500, 0.076),
    "lavanderia": (["Lavadora", "Lava e Seca", "Secadora", "Tanquinho"], 700, 4800, 0.187),
    "cocção": (["Fogão", "Cooktop", "Forno", "Micro-ondas"], 450, 3800, 0.072),
    "portáteis": (["Aspirador", "Liquidificador", "Air Fryer", "Cafeteira"], 90, 900, 0.067),
}
SEM_ACENTO = str.maketrans("çãá", "caa")
SEGMENTOS = ["residencial", "pequeno negócio", "corporativo"]
DEFEITOS = ["não liga", "ruído", "vazamento", "não refrigera ou não aquece", "peça quebrada", "painel eletrônico"]
SAZONALIDADE = {1: 0.9, 2: 0.85, 3: 0.95, 4: 0.9, 5: 1.1, 6: 0.95, 7: 0.95, 8: 0.95, 9: 0.95, 10: 1.0, 11: 1.65, 12: 1.3}


@dataclass
class Dados:
    lotes: dict[str, dict[str, list[dict]]]
    sujeira: dict[tuple[str, str], int]


def _lote(dia: date) -> str:
    return "lote_2" if dia >= INICIO_LOTE_2 else "lote_1"


def _formatar_diferente(rng: random.Random, dia: date) -> str:
    return dia.strftime(rng.choice(["%d/%m/%Y", "%Y%m%d"]))


def _regioes() -> list[dict]:
    return [{"uf": u, "estado": e, "regiao": r} for u, e, r in UFS]


def _canais(rng, sujeira) -> list[dict]:
    canais = []
    for tipo, nomes in (
        ("varejista", ["Alfa", "Boreal", "Cardeal", "Delta", "Estrela", "Farol", "Girassol", "Horizonte", "Ipê", "Jatobá"]),
        ("e-commerce próprio", ["Site", "Aplicativo"]),
        ("revenda", ["Kappa", "Lume", "Mirante", "Norte Sul", "Orla", "Pioneira", "Quartzo", "Rota"]),
    ):
        prefixo = {"varejista": "Varejo", "e-commerce próprio": "Loja Online", "revenda": "Revenda"}[tipo]
        for nome in nomes:
            canais.append({"id_canal": f"C{len(canais) + 1:02d}", "nome": f"{prefixo} {nome}", "tipo": tipo})
    rng.choice(canais[:10])["tipo"] = "VAREJISTA "
    sujeira["canais", "grafia"] = 1
    return canais


def _produtos(rng) -> list[dict]:
    produtos = []
    for linha, (tipos, minimo, maximo, _) in LINHAS.items():
        for i in range(50):
            tipo = tipos[i % len(tipos)]
            produtos.append({
                "id_produto": f"P{len(produtos) + 1:04d}",
                "nome": f"{tipo} {linha[:3].upper()}-{100 + i}",
                "linha": linha,
                "preco_lista": round(rng.uniform(minimo, maximo), 2),
            })
    return produtos


def _sujar_produtos(rng, produtos, sujeira) -> list[dict]:
    """Devolve cópia com grafias variadas, nomes nulos e 2 linhas fora do domínio."""
    sujos = [dict(p) for p in produtos]
    escolhidos = rng.sample(sujos, 14)
    for p in escolhidos[:10]:
        linha = p["linha"]
        variantes = [linha.upper(), linha.capitalize(), f" {linha} ", linha.translate(SEM_ACENTO).title()]
        p["linha"] = rng.choice(variantes)
    for p in escolhidos[10:]:
        p["nome"] = None
    for i, linha in enumerate(["eletrônicos", "climatização"]):
        sujos.append({"id_produto": f"P{201 + i:04d}", "nome": f"Item {i + 1}", "linha": linha, "preco_lista": 999.9})
    sujeira["produtos", "grafia"] = 10
    sujeira["produtos", "descritivo_nulo"] = 4
    sujeira["produtos", "dominio_invalido"] = 2
    return sujos


def _clientes(rng) -> dict[str, list[tuple[date, dict]]]:
    """Versões de cada cliente em ordem: a primeira é anterior ao período."""
    ufs = [u for u, _, _ in UFS]
    por_regiao = Counter(r for _, _, r in UFS)
    pesos = [PESO_REGIAO[r] / por_regiao[r] for _, _, r in UFS]

    def versao(id_cliente, dia):
        uf = rng.choices(ufs, pesos)[0]
        return (dia, {
            "id_cliente": id_cliente,
            "segmento": rng.choices(SEGMENTOS, [80, 15, 5])[0],
            "cidade": f"Cidade {rng.randint(1, 8)} {uf}",
            "uf": uf,
            "atualizado_em": f"{dia.isoformat()}T00:00:00",
        })

    clientes = {}
    for i in range(1, 5001):
        id_cliente = f"CL{i:05d}"
        clientes[id_cliente] = [versao(id_cliente, date(2024, 11, 30) - timedelta(days=rng.randint(0, 300)))]
    for id_cliente in rng.sample(list(clientes), 750):
        dia = INICIO + timedelta(days=rng.randint(0, (FIM - INICIO).days))
        clientes[id_cliente].append(versao(id_cliente, dia))
    return clientes


def _vendas(rng, produtos, clientes, canais) -> list[tuple[date, dict]]:
    dias = [INICIO + timedelta(days=i) for i in range((FIM - INICIO).days + 1)]
    mes_de = lambda d: (d.year - 2024) * 12 + d.month - 12  # 0 a 23
    pesos_dia = [SAZONALIDADE[d.month] * (1 + 0.006 * mes_de(d)) for d in dias]

    itens_por_pedido = []
    while sum(itens_por_pedido) < ITENS_LIMPOS:
        itens_por_pedido.append(rng.choices([1, 2, 3], [70, 20, 10])[0])
    datas = sorted(rng.choices(dias, pesos_dia, k=len(itens_por_pedido)))

    por_tipo = {t: [c["id_canal"] for c in canais if c["tipo"].strip().lower() == t] for t in ("varejista", "e-commerce próprio", "revenda")}
    ids_clientes = list(clientes)
    vendas = []
    for pedido, (dia, n_itens) in enumerate(zip(datas, itens_por_pedido), 1):
        # o e-commerce próprio ganha participação ao longo dos 24 meses
        pesos_tipo = [60, 12 * (1 + 1.4 * mes_de(dia) / 23), 28]
        tipo = rng.choices(list(por_tipo), pesos_tipo)[0]
        id_canal = rng.choice(por_tipo[tipo])
        id_cliente = rng.choice(ids_clientes)
        for _ in range(n_itens):
            produto = rng.choice(produtos)
            quantidade = rng.choices([1, 2, 3], [80, 15, 5])[0]
            preco = round(produto["preco_lista"] * rng.uniform(0.9, 1.05), 2)
            bruto = quantidade * preco
            desconto = round(bruto * rng.uniform(0, 0.1), 2)
            impostos = round((bruto - desconto) * 0.18, 2)
            devolucao = round((bruto - desconto - impostos) * rng.uniform(0.3, 1), 2) if rng.random() < 0.03 else 0.0
            vendas.append((dia, {
                "id_venda": f"V{len(vendas) + 1:07d}",
                "id_pedido": f"PD{pedido:07d}",
                "data_venda": dia.isoformat(),
                "id_cliente": id_cliente,
                "id_produto": produto["id_produto"],
                "id_canal": id_canal,
                "quantidade": quantidade,
                "preco_unitario": preco,
                "valor_desconto": desconto,
                "valor_devolucao": devolucao,
                "valor_impostos": impostos,
                "status": "cancelada" if rng.random() < 0.03 else "concluida",
            }))
    return vendas


def _metas(rng, vendas, produtos, clientes) -> list[tuple[date, dict]]:
    """Meta = receita líquida realizada dividida pelo atingimento desejado."""
    linha_de = {p["id_produto"]: p["linha"] for p in produtos}
    regiao_de = {u: r for u, _, r in UFS}
    realizado = Counter()
    for dia, v in vendas:
        if v["status"] != "concluida":
            continue
        # região do cliente na data da venda
        uf = [c["uf"] for d, c in sorted(clientes[v["id_cliente"]], key=lambda x: x[0]) if d <= dia][-1]
        liquida = v["quantidade"] * v["preco_unitario"] - v["valor_desconto"] - v["valor_devolucao"] - v["valor_impostos"]
        realizado[dia.replace(day=1), regiao_de[uf], linha_de[v["id_produto"]]] += liquida
    return [
        (mes, {
            "mes": mes.isoformat(),
            "regiao": regiao,
            "linha": linha,
            "valor_meta": round(valor / ATINGIMENTO[regiao] * rng.uniform(0.97, 1.03), 2),
        })
        for (mes, regiao, linha), valor in sorted(realizado.items())
    ]


def _chamados(rng, vendas, produtos) -> list[tuple[date, dict, date]]:
    """Devolve (data de abertura, chamado, data da venda)."""
    linha_de = {p["id_produto"]: p["linha"] for p in produtos}
    chamados = []
    for dia, v in vendas:
        if v["status"] != "concluida" or rng.random() >= LINHAS[linha_de[v["id_produto"]]][3] * v["quantidade"]:
            continue
        # 85% dentro da garantia de 12 meses
        atraso = rng.randint(5, 365) if rng.random() < 0.85 else rng.randint(366, 600)
        abertura = dia + timedelta(days=atraso)
        if abertura > FIM:
            continue
        recente = (FIM - abertura).days < 30
        status = rng.choice(["aberto", "em_andamento"]) if recente or rng.random() < 0.03 else "fechado"
        fechamento = min(abertura + timedelta(days=rng.randint(1, 30)), FIM)
        chamados.append((abertura, {
            "id_chamado": f"CH{len(chamados) + 1:06d}",
            "id_venda": v["id_venda"],
            "data_abertura": abertura.isoformat(),
            "data_fechamento": fechamento.isoformat() if status == "fechado" else None,
            "tipo_defeito": rng.choice(DEFEITOS),
            "status": status,
        }, dia))
    return chamados


def _sujar_vendas(rng, vendas, sujeira) -> list[tuple[date, dict]]:
    n = len(vendas)
    linhas = [(d, dict(v)) for d, v in vendas]
    for i in rng.sample(range(n), round(n * 0.10)):
        dia, v = linhas[i]
        v["data_venda"] = _formatar_diferente(rng, dia)
    sujeira["vendas", "formato_data"] = round(n * 0.10)

    extras = []

    def extra(problema, quantidade, estragar):
        for dia, original in rng.sample(vendas, quantidade):
            numero = 9_000_000 + len(extras)
            v = {**original, "id_venda": f"V{numero}", "id_pedido": f"PD{numero}"}
            estragar(v)
            extras.append((dia, v))
        sujeira["vendas", problema] = quantidade

    extra("chave_nula", round(n * 0.005), lambda v: v.update({rng.choice(["id_venda", "id_cliente", "id_produto"]): None}))
    extra("chave_orfa", round(n * 0.005), lambda v: v.update(id_produto=f"P{rng.randint(9000, 9999)}"))
    extra("quantidade_ou_preco_invalido", round(n * 0.005), lambda v: v.update(
        rng.choice([{"quantidade": 0}, {"quantidade": -1}, {"preco_unitario": 0.0}, {"preco_unitario": -10.0}])))
    extra("data_invalida", 20, lambda v: v.update(data_venda=rng.choice(["31/02/2026", "2026-13-01", "", "sem data"])))

    duplicadas = [(d, dict(v)) for d, v in rng.sample(linhas, round(n * 0.02))]
    sujeira["vendas", "duplicado"] = len(duplicadas)
    return linhas + extras + duplicadas


def _sujar_chamados(rng, chamados, sujeira) -> list[tuple[date, dict]]:
    n = len(chamados)
    linhas = [(d, dict(c)) for d, c, _ in chamados]
    for i in rng.sample(range(n), round(n * 0.10)):
        dia, c = linhas[i]
        c["data_abertura"] = _formatar_diferente(rng, dia)
    sujeira["chamados", "formato_data"] = round(n * 0.10)

    extras = []

    def extra(problema, origem, quantidade, estragar):
        for abertura, original, dia_venda in rng.sample(origem, quantidade):
            c = {**original, "id_chamado": f"CH{900_000 + len(extras)}"}
            abertura = estragar(c, abertura, dia_venda) or abertura
            extras.append((abertura, c))
        sujeira["chamados", problema] = quantidade

    def antes_da_venda(c, _, dia_venda):
        abertura = dia_venda - timedelta(days=rng.randint(1, 30))
        c.update(data_abertura=abertura.isoformat(), data_fechamento=None, status="aberto")
        return abertura

    extra("chave_nula", chamados, round(n * 0.005), lambda c, *_: c.update(id_venda=None))
    extra("chave_orfa", chamados, round(n * 0.005), lambda c, *_: c.update(id_venda=f"V{rng.randint(8_000_000, 8_999_999)}"))
    extra("dominio_invalido", chamados, round(n * 0.01), lambda c, *_: c.update(status=rng.choice(["???", "desconhecido"])))
    com_folga = [x for x in chamados if x[2] >= INICIO + timedelta(days=31)]
    extra("anterior_a_venda", com_folga, round(n * 0.003), antes_da_venda)
    extra("data_invalida", chamados, 5, lambda c, *_: c.update(data_abertura="31/02/2026"))
    return linhas + extras


def _sujar_clientes(rng, clientes, sujeira) -> list[tuple[date, dict]]:
    linhas = [(d, dict(c)) for versoes in clientes.values() for d, c in versoes]
    n = len(linhas)
    nulos = rng.sample(range(n), round(n * 0.02))
    for i in nulos:
        linhas[i][1][rng.choice(["segmento", "cidade"])] = None

    # UF inválida só em alterações extras: a versão original do cliente continua valendo
    extras = []
    for id_cliente in rng.sample(list(clientes), round(n * 0.01)):
        dia = INICIO + timedelta(days=rng.randint(0, (FIM - INICIO).days))
        base = clientes[id_cliente][0][1]
        extras.append((dia, {**base, "uf": rng.choice(["XX", "ZZ"]), "atualizado_em": f"{dia.isoformat()}T12:00:00"}))

    duplicadas = [(d, dict(c)) for d, c in rng.sample(linhas, round(n * 0.02))]
    sujeira["clientes", "descritivo_nulo"] = len(nulos)
    sujeira["clientes", "dominio_invalido"] = len(extras)
    sujeira["clientes", "duplicado"] = len(duplicadas)
    return linhas + extras + duplicadas


def gerar(semente: int = 42) -> Dados:
    rng = random.Random(semente)
    sujeira: dict[tuple[str, str], int] = {}

    canais = _canais(rng, sujeira)
    produtos = _produtos(rng)
    clientes = _clientes(rng)
    vendas = _vendas(rng, produtos, clientes, canais)
    metas = _metas(rng, vendas, produtos, clientes)
    chamados = _chamados(rng, vendas, produtos)

    metas_duplicadas = [(m, dict(r)) for m, r in rng.sample(metas, round(len(metas) * 0.02))]
    sujeira["metas", "duplicado"] = len(metas_duplicadas)

    com_data = {
        "vendas": _sujar_vendas(rng, vendas, sujeira),
        "clientes": _sujar_clientes(rng, clientes, sujeira),
        "metas": metas + metas_duplicadas,
        "chamados": _sujar_chamados(rng, chamados, sujeira),
    }
    lotes = {
        "lote_1": {"produtos": _sujar_produtos(rng, produtos, sujeira), "canais": canais, "regioes": _regioes()},
        "lote_2": {},
    }
    for entidade, linhas in com_data.items():
        for dia, linha in linhas:
            lotes[_lote(dia)].setdefault(entidade, []).append(linha)
    return Dados(lotes, sujeira)


def gravar(dados: Dados, pasta: Path) -> None:
    for lote, entidades in dados.lotes.items():
        for entidade, linhas in entidades.items():
            formato = FORMATO_ARQUIVO.get(entidade, "csv")
            destino = Path(pasta) / lote / entidade / f"{entidade}_{lote}.{formato}"
            destino.parent.mkdir(parents=True, exist_ok=True)
            with open(destino, "w", encoding="utf-8", newline="") as arquivo:
                if formato == "csv":
                    escritor = csv.DictWriter(arquivo, fieldnames=list(linhas[0]), lineterminator="\n")
                    escritor.writeheader()
                    escritor.writerows(linhas)
                else:
                    arquivo.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in linhas)
    resumo = [{"entidade": e, "problema": p, "quantidade": q} for (e, p), q in sorted(dados.sujeira.items())]
    (Path(pasta) / "sujeira.json").write_text(json.dumps(resumo, ensure_ascii=False, indent=2), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--saida", type=Path, default=Path("data"))
    parser.add_argument("--semente", type=int, default=42)
    args = parser.parse_args()
    dados = gerar(args.semente)
    gravar(dados, args.saida)
    for lote, entidades in dados.lotes.items():
        print(lote, {e: len(linhas) for e, linhas in entidades.items()})


if __name__ == "__main__":
    main()
