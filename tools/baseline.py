"""Cria o schema baseline (cópia da gold sem metadados) e remove comentários herdados.

O `create table as select` copia os comentários de coluna da origem; a baseline
precisa nascer sem eles. Uso: python tools/baseline.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from sql import executar, preparar  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
CATALOGO = "electrolux"


def main() -> int:
    sql = (RAIZ / "src/05_governanca/baseline.sql").read_text(encoding="utf-8")
    for comando in preparar(sql, CATALOGO):
        executar(comando)
    colunas = executar(
        f"select table_name, column_name from {CATALOGO}.information_schema.columns "
        "where table_schema = 'baseline' and coalesce(trim(comment), '') <> ''"
    )
    for c in colunas:
        executar(
            f"alter table {CATALOGO}.baseline.{c['table_name']} "
            f"alter column `{c['column_name']}` comment ''"
        )
    print(f"baseline criada; {len(colunas)} comentários herdados removidos")
    return 0


if __name__ == "__main__":
    sys.exit(main())
