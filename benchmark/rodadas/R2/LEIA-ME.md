# R2: camada gold_ai e metric views (sem sinônimos)

- Data: 11/12/2026. Mesmo Genie (`<id>`), modo Chat, rodada `<id>`.
- Mudança: o Genie passou a ler `gold_ai` (views `vendas`, `metas_realizado`, `assistencia_tecnica`, `produtos` e as metric views `mv_comercial` e `mv_pos_venda`). As metric views foram aplicadas **sem** `synonyms` (`python tools/gold_ai.py --sem-sinonimos`, depois `tags.sql`); `display_name` e `format` ficaram.
- Resultado: **7 de 13** (R1: 6). Ganhos: Q7 e Q9. Perda: Q4.
- Achado: o Genie usou metric view só na Q9. Nas demais usou as views `vendas` e `metas_realizado`. O ganho vem sobretudo das views com filtro de vendas concluídas e definições nos comentários.
- Q4 regrediu sem causa clara no SQL; reavaliar nas próximas rodadas para separar variação de execução de erro real.
