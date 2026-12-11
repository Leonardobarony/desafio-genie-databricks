# R0: baseline, sem metadados

- Data: 11/12/2026. Genie `Assistente Comercial Electrolux`, space_id `<id>`, modo Chat.
- Dados: só as 8 tabelas de `electrolux.baseline` (sem comentários, PK, FK, tags, instruções ou sinônimos).
- Rodada `<id>`: **6 de 13 corretas** (Q1, Q2, Q3, Q4, Q11, Q12).
- Q14 e Q15 não entram: a API só aceita benchmark com SQL de resposta. Avaliar à mão com `benchmark/criterios_q14_q15.md`.
- Arquivos: `resultados_lista.json`, `detalhes.json` (exportação bruta); `../../resultados.csv` (uma linha por pergunta, com causa do erro).
- Padrão dos erros: 4 de 7 vêm do filtro de status (vendas canceladas entram na conta).
