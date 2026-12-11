# R4: instruções e SQL de exemplo

- Data: 11/12/2026. Mesmo Genie (`<id>`), modo Chat, rodada `<id>`.
- Mudança: `genie/instrucoes.md` (definições e formato de resposta) e 5 SQL de exemplo de `genie/sql_exemplo.json`, validados no warehouse e sem cópia do benchmark (`tests/test_sem_cola.py`).
- Resultado: **10 de 13** (R3: 7). Ganhos: Q4, Q6, Q10. Nenhuma perda.
- O Genie passou a usar metric views em quase todas as perguntas (todas menos Q1, Q2, Q10 e Q13).
- Erros restantes: Q7 (período de 2025 incluiu dezembro), Q8 (provável mês extra sem vendas) e Q13 (região x linha).
- Q14 e Q15: avaliar à mão.
