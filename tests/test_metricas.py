"""Regra do projeto: toda medida de toda metric view tem display_name, format e synonyms.

As views são descobertas no próprio SQL, então uma metric view ou medida nova
também é cobrada.
"""

import re
from pathlib import Path

import pytest

SQL = (Path(__file__).resolve().parents[1] / "src" / "05_governanca" / "gold_ai.sql").read_text(encoding="utf-8")
METRIC_VIEWS = dict(re.findall(r"gold_ai\.(\w+)\s+with metrics.*?\$\$(.*?)\$\$", SQL, re.S))


def medidas(yaml: str) -> dict[str, str]:
    blocos = re.split(r"^  - name: ", yaml.split("\nmeasures:\n")[1], flags=re.M)[1:]
    return {b.split("\n")[0].strip(): b for b in blocos}


def sinonimos(bloco: str) -> list[str]:
    lista = re.search(r"^    synonyms:\n((?:      - .+\n?)+)", bloco, re.M)
    return re.findall(r"- \"?([^\"\n]+)\"?", lista.group(1)) if lista else []


def faltas(bloco: str) -> list[str]:
    """O que falta ou está errado nos metadados de uma medida."""
    problemas = []
    if not re.search(r"^    display_name: \S", bloco, re.M):
        problemas.append("display_name")
    formato = re.search(r"^    format:\n      type: (\w+)$", bloco, re.M)
    if not formato:
        problemas.append("format")
    elif formato.group(1) == "currency" and "currency_code: BRL" not in bloco:
        problemas.append("currency_code BRL")
    if not 1 <= len(sinonimos(bloco)) <= 10:  # 10 é o limite do Databricks
        problemas.append("synonyms (de 1 a 10)")
    return problemas


def test_encontra_as_metric_views():
    assert {"mv_comercial", "mv_pos_venda"} <= set(METRIC_VIEWS)


@pytest.mark.parametrize("view", METRIC_VIEWS)
def test_toda_medida_tem_os_metadados(view):
    incompletas = {nome: faltas(b) for nome, b in medidas(METRIC_VIEWS[view]).items() if faltas(b)}
    assert not incompletas, f"{view}: {incompletas}"


@pytest.mark.parametrize("view", METRIC_VIEWS)
def test_sinonimo_nao_aponta_para_duas_medidas(view):
    todos = [s.lower() for b in medidas(METRIC_VIEWS[view]).values() for s in sinonimos(b)]
    assert len(todos) == len(set(todos))


def test_medida_sem_metadados_e_reprovada():
    assert faltas("nova\n    expr: sum(x)\n    comment: \"y\"\n") == [
        "display_name", "format", "synonyms (de 1 a 10)",
    ]
