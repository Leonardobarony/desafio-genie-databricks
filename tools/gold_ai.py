"""Aplica a camada gold_ai. Com --sem-sinonimos, remove os blocos `synonyms` das metric views
só na hora de aplicar (o arquivo gold_ai.sql não muda). Usado na R2 do benchmark.

Uso: python tools/gold_ai.py [--sem-sinonimos]   (rode tags.sql depois)
"""

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from sql import executar, preparar  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
BLOCO_SINONIMOS = re.compile(r"^[ \t]+synonyms:\n(?:[ \t]+- .*\n)+", re.M)


def sem_sinonimos(sql: str) -> str:
    return BLOCO_SINONIMOS.sub("", sql)


def main(argumentos: list[str]) -> int:
    sql = (RAIZ / "src/05_governanca/gold_ai.sql").read_text(encoding="utf-8")
    if "--sem-sinonimos" in argumentos:
        sql = sem_sinonimos(sql)
        assert "synonyms" not in sql
    for comando in preparar(sql, "electrolux"):
        executar(comando)
    print("gold_ai aplicada" + (" sem sinônimos" if "--sem-sinonimos" in argumentos else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
