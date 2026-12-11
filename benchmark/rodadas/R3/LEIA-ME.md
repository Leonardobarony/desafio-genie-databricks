# R3: sinônimos e SQL expressions

- Data: 11/12/2026. Mesmo Genie (`<id>`), modo Chat, rodada `<id>`.
- Mudança: `gold_ai` reaplicada completa, com sinônimos nas metric views (`python tools/gold_ai.py` e `tags.sql`), e 4 SQL expressions de `genie/sql_expressions.json` (ticket médio, número de pedidos, atingimento da meta, mês da venda). Genéricas: `tests/test_sem_cola.py` garante que não copiam pergunta nem SQL do gabarito.
- Resultado: **7 de 13** (R2: 7). Ganho: Q5 (ticket por pedidos distintos, via expression). Perda: Q7.
- Achado: o Genie passou a usar as metric views em mais perguntas (Q3, Q4, Q6, Q9). Q10 já seleciona as regiões certas, mas não devolve o percentual.
- Erros restantes são de formato e de definição (variação %, acumulado, atingimento por região); o que falta é instrução e SQL de exemplo (R4).
