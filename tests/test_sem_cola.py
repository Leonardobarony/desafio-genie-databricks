"""O material do Genie (genie/) não pode copiar o benchmark: nem pergunta, nem SQL do gabarito."""

import csv
import json
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def norma(texto: str) -> str:
    return re.sub(r"[\W_]+", " ", texto.lower()).strip()


def trechos_do_genie() -> list[str]:
    saida = []
    for arquivo in (RAIZ / "genie").glob("*"):
        if arquivo.suffix == ".json":
            dados = json.loads(arquivo.read_text(encoding="utf-8"))
            if isinstance(dados, list):  # sql_exemplo.json
                saida += [i["question"] for i in dados] + [i["sql"] for i in dados]
                continue
            for grupo in dados.values():
                for item in grupo:
                    saida += [item["sql"], item["alias"], item.get("display_name", "")]
        elif arquivo.suffix in {".sql", ".md"}:
            saida.append(arquivo.read_text(encoding="utf-8"))
    return saida


def test_nenhuma_pergunta_do_benchmark_aparece_no_genie():
    perguntas = [norma(r["pergunta"]) for r in csv.DictReader(open(RAIZ / "benchmark/perguntas.csv", encoding="utf-8"))]
    material = norma(" ".join(trechos_do_genie()))
    assert not [p for p in perguntas if p in material]


def test_nenhum_sql_do_gabarito_aparece_no_genie():
    gabarito = [norma(f.read_text(encoding="utf-8")) for f in (RAIZ / "benchmark/gabarito").glob("q*.sql")]
    material = [norma(t) for t in trechos_do_genie()]
    assert not [g for g in gabarito for m in material if m and (m in g and len(m) > 40 or g in m)]
