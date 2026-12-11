"""Executa os SQLs do gabarito e grava as respostas em benchmark/respostas/respostas.json.

Uso: python tools/gabarito.py [--catalogo electrolux]
"""

import argparse
import json
import sys
from pathlib import Path

from sql import executar, preparar

BENCHMARK = Path(__file__).resolve().parents[1] / "benchmark"


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalogo", default="electrolux")
    args = parser.parse_args()

    respostas = {}
    for arquivo in sorted((BENCHMARK / "gabarito").glob("q*.sql")):
        (comando,) = preparar(arquivo.read_text(encoding="utf-8"), args.catalogo)
        numero = str(int(arquivo.stem[1:]))
        respostas[numero] = executar(comando)
        print(f"P{numero}: {respostas[numero]}")
    destino = BENCHMARK / "respostas" / "respostas.json"
    destino.parent.mkdir(exist_ok=True)
    destino.write_text(json.dumps(respostas, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
