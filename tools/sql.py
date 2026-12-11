"""Executa arquivos SQL no SQL Warehouse a partir da máquina local.

Uso:
    python tools/sql.py arquivo.sql [--catalogo workspace] [--validar]

Troca ${catalogo} no arquivo e roda um comando por vez. Com --validar, cada
consulta deve voltar sem linhas; se alguma trouxer linhas, sai com código 1.
"""

import os
import argparse
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

PERFIL = os.environ.get("DATABRICKS_PROFILE", "DEFAULT")
WAREHOUSE = os.environ.get("DATABRICKS_WAREHOUSE_ID", "")
# texto entre aspas, bloco $$, comentários e o separador
PEDACOS = re.compile(
    r"'(?:\\.|[^'\\])*'|\"(?:\\.|[^\"\\])*\"|`[^`]*`|\$\$.*?\$\$|--[^\n]*|/\*.*?\*/|;",
    re.S,
)


def separar(sql: str) -> list[str]:
    cortes = [m.start() for m in PEDACOS.finditer(sql) if m.group() == ";"]
    partes = [sql[i:f] for i, f in zip([0] + [c + 1 for c in cortes], cortes + [len(sql)])]
    sem_comentario = lambda p: re.sub(r"--[^\n]*|/\*.*?\*/", "", p, flags=re.S).strip()
    return [p.strip() for p in partes if sem_comentario(p)]


def preparar(sql: str, catalogo: str) -> list[str]:
    if not re.fullmatch(r"[A-Za-z_]\w*", catalogo):
        raise ValueError(f"nome de catálogo inválido: {catalogo!r}")
    return separar(sql.replace("${catalogo}", catalogo))


def _api(metodo: str, caminho: str, corpo: dict | None = None) -> dict:
    comando = ["databricks", "api", metodo, caminho, "-p", PERFIL]
    with tempfile.TemporaryDirectory() as pasta:
        if corpo is not None:
            arquivo = Path(pasta) / "corpo.json"
            arquivo.write_text(json.dumps(corpo), encoding="utf-8")
            comando += ["--json", f"@{arquivo}"]
        saida = subprocess.run(comando, capture_output=True, text=True, encoding="utf-8")
    if saida.returncode != 0:
        raise RuntimeError(saida.stderr.strip())
    return json.loads(saida.stdout)


def executar(sql: str) -> list[dict]:
    resposta = _api(
        "post",
        "/api/2.0/sql/statements",
        {"warehouse_id": WAREHOUSE, "statement": sql, "wait_timeout": "50s"},
    )
    limite = time.time() + 600
    while resposta["status"]["state"] in ("PENDING", "RUNNING"):
        if time.time() > limite:
            _api("post", f"/api/2.0/sql/statements/{resposta['statement_id']}/cancel")
            raise RuntimeError("consulta cancelada após 10 minutos")
        time.sleep(3)
        resposta = _api("get", f"/api/2.0/sql/statements/{resposta['statement_id']}")
    if resposta["status"]["state"] != "SUCCEEDED":
        erro = resposta["status"].get("error", {})
        raise RuntimeError(erro.get("message", resposta["status"]["state"]))
    colunas = [c["name"] for c in resposta.get("manifest", {}).get("schema", {}).get("columns", [])]
    linhas = resposta.get("result", {}).get("data_array", [])
    return [dict(zip(colunas, linha)) for linha in linhas]


def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arquivo", type=Path)
    parser.add_argument("--catalogo", default="electrolux")
    parser.add_argument("--validar", action="store_true")
    args = parser.parse_args()

    falhas = 0
    for comando in preparar(args.arquivo.read_text(encoding="utf-8"), args.catalogo):
        print(f"> {comando.splitlines()[0][:100]}")
        linhas = executar(comando)
        for linha in linhas[:20]:
            print("  ", linha)
        if args.validar and linhas:
            falhas += 1
            print(f"  FALHOU: {len(linhas)} linha(s)")
    if args.validar:
        print("PASSOU" if not falhas else f"{falhas} validação(ões) falharam")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(main())
