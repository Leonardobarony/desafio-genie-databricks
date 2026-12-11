"""O gabarito segue o PRD §8: mesmas perguntas, 13 SQLs, datas fixas."""

import csv
import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
BENCHMARK = RAIZ / "benchmark"
CRITICAS = {3, 4, 6, 7, 9, 10, 15}


def do_prd() -> list[dict]:
    texto = (RAIZ / "prd.md").read_text(encoding="utf-8")
    secao = texto.split("### As 15 perguntas")[1].split("### Como avaliar")[0]
    linhas = re.findall(r"^\| (\d+)( ★)? \| (.+?) \| (.+?) \| (.+?) \|$", secao, re.M)
    return [
        {"numero": n, "categoria": c, "critica": "sim" if estrela else "não", "pergunta": p, "esperado": e}
        for n, estrela, c, p, e in linhas
    ]


def planilha() -> list[dict]:
    with open(BENCHMARK / "perguntas.csv", encoding="utf-8", newline="") as arquivo:
        return list(csv.DictReader(arquivo))


def test_perguntas_identicas_as_do_prd():
    assert len(do_prd()) == 15
    assert planilha() == do_prd()


def test_criticas():
    assert {int(p["numero"]) for p in planilha() if p["critica"] == "sim"} == CRITICAS


def test_um_sql_para_cada_pergunta_de_1_a_13():
    arquivos = sorted(p.name for p in (BENCHMARK / "gabarito").glob("*.sql"))
    assert arquivos == [f"q{n:02d}.sql" for n in range(1, 14)]


def test_datas_fixas_e_um_comando_por_arquivo():
    for arquivo in (BENCHMARK / "gabarito").glob("*.sql"):
        sql = re.sub(r"--[^\n]*", "", arquivo.read_text(encoding="utf-8")).lower()
        assert not re.search(r"current_date|current_timestamp|\bnow\(|getdate", sql), arquivo.name
        assert len([c for c in sql.split(";") if c.strip()]) == 1, arquivo.name
        assert "${catalogo}.gold." in sql, arquivo.name


def test_variacoes_de_fraseado_tem_o_mesmo_sql():
    corpo = lambda n: re.sub(r"--[^\n]*", "", (BENCHMARK / "gabarito" / f"q{n:02d}.sql").read_text(encoding="utf-8")).strip()
    assert corpo(12) == corpo(3)
    assert corpo(13) == corpo(10)


def test_criterios_das_perguntas_sem_sql():
    texto = (BENCHMARK / "criterios_q14_q15.md").read_text(encoding="utf-8")
    for numero in (14, 15):
        secao = texto.split(f"## Pergunta {numero}")[1].split("\n## ")[0]
        assert "**Good**" in secao and "**Bad**" in secao
