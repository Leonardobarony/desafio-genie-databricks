"""Cria o Genie Agent da rodada R0 (só tabelas de baseline) com as 15 perguntas do benchmark.

Uso: python tools/genie.py criar-r0 | tabelas SPACE SCHEMA | gold-ai SPACE | expressoes SPACE | instrucoes SPACE | rodar SPACE | exportar SPACE RUN RODADA
Imprime o space_id. Q14 e Q15 não têm SQL de resposta e a API só aceita benchmark com SQL: ficam fora
do espaço e são avaliadas à mão (benchmark/criterios_q14_q15.md).
"""

import os
import csv
import json
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PERFIL = os.environ.get("DATABRICKS_PROFILE", "DEFAULT")
WAREHOUSE = os.environ.get("DATABRICKS_WAREHOUSE_ID", "")
CATALOGO = "electrolux"
TABELAS_BASELINE = [
    "dim_data", "dim_regiao", "dim_produto", "dim_canal", "dim_cliente",
    "fato_vendas", "fato_metas", "fato_chamados",
]


def novo_id() -> str:
    return uuid.uuid4().hex


def benchmarks() -> list[dict]:
    saida = []
    with open(RAIZ / "benchmark/perguntas.csv", encoding="utf-8", newline="") as f:
        for linha in csv.DictReader(f):
            numero = int(linha["numero"])
            item = {"id": novo_id(), "question": [linha["pergunta"]]}
            arquivo = RAIZ / f"benchmark/gabarito/q{numero:02d}.sql"
            if arquivo.exists():
                sql = arquivo.read_text(encoding="utf-8").replace("${catalogo}", CATALOGO).strip()
                item["answer"] = [{"format": "SQL", "content": sql.splitlines(keepends=True)}]
                saida.append(item)
    # a API exige ids em ordem crescente
    return sorted(saida, key=lambda b: b["id"])


def espaco_r0() -> dict:
    return {
        "version": 2,
        "data_sources": {
            "tables": sorted(
                ({"identifier": f"{CATALOGO}.baseline.{t}"} for t in TABELAS_BASELINE),
                key=lambda t: t["identifier"],
            )
        },
        "benchmarks": {"questions": benchmarks()},
    }


def criar_r0() -> str:
    corpo = {
        "title": "Assistente Comercial Electrolux",
        "description": "Genie do desafio: comercial e pós-venda da Electrolux (dados sintéticos).",
        "warehouse_id": WAREHOUSE,
        "parent_path": f"/Workspace/Users/{_cli('current-user', 'me')['userName']}",
        "serialized_space": json.dumps(espaco_r0(), ensure_ascii=False),
    }
    with tempfile.TemporaryDirectory() as pasta:
        arq = Path(pasta) / "espaco.json"
        arq.write_text(json.dumps(corpo, ensure_ascii=False), encoding="utf-8")
        r = subprocess.run(
            ["databricks", "api", "post", "/api/2.0/genie/spaces", "--json", f"@{arq}", "-p", PERFIL],
            capture_output=True, text=True, encoding="utf-8",
        )
    if r.returncode:
        raise RuntimeError(r.stderr or r.stdout)
    return json.loads(r.stdout)["space_id"]


def _cli(*args: str, corpo: dict | None = None) -> dict:
    comando = ["databricks", *args, "-p", PERFIL, "-o", "json"]
    with tempfile.TemporaryDirectory() as pasta:
        if corpo is not None:
            arq = Path(pasta) / "corpo.json"
            arq.write_text(json.dumps(corpo, ensure_ascii=False), encoding="utf-8")
            comando += ["--json", f"@{arq}"]
        r = subprocess.run(comando, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise RuntimeError(r.stderr or r.stdout)
    return json.loads(r.stdout)


def trocar_tabelas(space_id: str, schema: str) -> None:
    """Aponta o espaço para as 8 tabelas de `schema`; o resto da configuração fica igual."""
    atual = _cli("genie", "get-space", space_id, "--include-serialized-space")
    espaco = json.loads(atual["serialized_space"])
    espaco["data_sources"]["tables"] = sorted(
        ({"identifier": f"{CATALOGO}.{schema}.{t}"} for t in TABELAS_BASELINE),
        key=lambda t: t["identifier"],
    )
    _cli("genie", "update-space", space_id, "--serialized-space", json.dumps(espaco, ensure_ascii=False))


def usar_gold_ai(space_id: str) -> None:
    """R2 em diante: o espaço lê as views e as metric views de gold_ai, não as tabelas."""
    atual = _cli("genie", "get-space", space_id, "--include-serialized-space")
    espaco = json.loads(atual["serialized_space"])
    ident = lambda nomes: sorted(({"identifier": f"{CATALOGO}.gold_ai.{n}"} for n in nomes), key=lambda x: x["identifier"])
    espaco["data_sources"]["tables"] = ident(["vendas", "metas_realizado", "assistencia_tecnica", "produtos", "comparativo_ano_anterior"])
    espaco["data_sources"]["metric_views"] = ident(["mv_comercial", "mv_pos_venda"])
    _cli("genie", "update-space", space_id, "--serialized-space", json.dumps(espaco, ensure_ascii=False))


def aplicar_expressoes(space_id: str) -> None:
    """R3: cadastra as SQL expressions de genie/sql_expressions.json (medidas, expressões, filtros)."""
    fonte = json.loads((RAIZ / "genie/sql_expressions.json").read_text(encoding="utf-8"))
    atual = _cli("genie", "get-space", space_id, "--include-serialized-space")
    espaco = json.loads(atual["serialized_space"])
    snippets = {}
    for grupo, itens in fonte.items():
        if not itens:
            continue
        novos = []
        for i in itens:
            n = {"id": novo_id(), "sql": [i["sql"]], "display_name": i["display_name"]}
            if grupo != "filters":
                n["alias"] = i["alias"]
            if i.get("synonyms"):
                n["synonyms"] = i["synonyms"]
            novos.append(n)
        snippets[grupo] = sorted(novos, key=lambda x: x["id"])
    espaco.setdefault("instructions", {})["sql_snippets"] = snippets
    _cli("genie", "update-space", space_id, "--serialized-space", json.dumps(espaco, ensure_ascii=False))


def aplicar_instrucoes(space_id: str) -> None:
    """R4: instruções de genie/instrucoes.md e SQL de exemplo de genie/sql_exemplo.json."""
    texto = (RAIZ / "genie/instrucoes.md").read_text(encoding="utf-8")
    exemplos = json.loads((RAIZ / "genie/sql_exemplo.json").read_text(encoding="utf-8"))
    atual = _cli("genie", "get-space", space_id, "--include-serialized-space")
    espaco = json.loads(atual["serialized_space"])
    instr = espaco.setdefault("instructions", {})
    instr["text_instructions"] = [{"id": novo_id(), "content": texto.splitlines(keepends=True)}]
    instr["example_question_sqls"] = sorted(
        ({"id": novo_id(), "question": [e["question"]], "sql": e["sql"].splitlines(keepends=True)} for e in exemplos),
        key=lambda x: x["id"],
    )
    _cli("genie", "update-space", space_id, "--serialized-space", json.dumps(espaco, ensure_ascii=False))


def rodar(space_id: str) -> str:
    """Dispara o benchmark em modo Chat, espera terminar e devolve o id da rodada."""
    run = _cli("genie", "genie-create-eval-run", space_id, corpo={})["eval_run_id"]
    while True:
        time.sleep(30)
        try:
            estado = _cli("genie", "genie-get-eval-run", space_id, run)
        except (RuntimeError, json.JSONDecodeError):
            continue  # resposta vazia momentânea do CLI
        if estado["eval_run_status"] != "RUNNING":
            print(f"{estado['eval_run_status']}: {estado['num_correct']} de {estado['num_questions']} corretas")
            return run


def exportar(space_id: str, run: str, rodada: str, execucao: int = 1) -> None:
    """Grava o detalhe bruto em benchmark/rodadas/<rodada>/ e acrescenta linhas em resultados.csv."""
    pasta = RAIZ / f"benchmark/rodadas/{rodada}"
    pasta.mkdir(parents=True, exist_ok=True)
    lista = _cli("genie", "genie-list-eval-results", space_id, run)["eval_results"]
    detalhes = [_cli("genie", "genie-get-eval-result-details", space_id, run, x["result_id"]) for x in lista]
    (pasta / "resultados_lista.json").write_text(json.dumps({"eval_results": lista}, ensure_ascii=False, indent=1), encoding="utf-8")
    (pasta / "detalhes.json").write_text(json.dumps(detalhes, ensure_ascii=False, indent=1), encoding="utf-8")
    perguntas = {r["pergunta"]: int(r["numero"]) for r in csv.DictReader(open(RAIZ / "benchmark/perguntas.csv", encoding="utf-8"))}
    texto = {x["result_id"]: x["question"] for x in lista}
    veredito = {"GOOD": "certo", "BAD": "errado"}
    linhas = sorted(
        [rodada, execucao, perguntas[texto[d["result_id"]]],
         (d.get("actual_response") or [{}])[0].get("response", "").strip(),
         veredito.get(d["assessment"], d["assessment"]), "", ""]
        for d in detalhes
    )
    with open(RAIZ / "benchmark/resultados.csv", "a", encoding="utf-8", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(linhas)
    print(f"{rodada}: {sum(l[4] == 'certo' for l in linhas)} certas; exportado em {pasta}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["criar-r0"]:
        print(criar_r0())
    elif len(a) == 3 and a[0] == "tabelas":
        trocar_tabelas(a[1], a[2])
    elif len(a) == 2 and a[0] == "gold-ai":
        usar_gold_ai(a[1])
    elif len(a) == 2 and a[0] == "expressoes":
        aplicar_expressoes(a[1])
    elif len(a) == 2 and a[0] == "instrucoes":
        aplicar_instrucoes(a[1])
    elif len(a) == 2 and a[0] == "rodar":
        print(rodar(a[1]))
    elif len(a) == 4 and a[0] == "exportar":
        exportar(a[1], a[2], a[3])
    else:
        sys.exit(__doc__)
