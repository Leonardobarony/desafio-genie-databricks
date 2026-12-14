# desafio_genie

Desafio final de uma trilha: cenário de ponta a ponta no Databricks para a Electrolux (fictício, dados 100% sintéticos) com pipeline em camadas, Genie Agent, benchmark, plano de adoção e apresentação de 30 a 40 minutos com demo ao vivo. O benchmark é a parte mais avaliada.

Responder sempre em português.

## Leia antes de produzir

| Arquivo | O que tem |
|---|---|
| `prd.md` | **Fonte da verdade**: requisitos, dados, métricas, as 15 perguntas, go-live, agentes, fases |
| `docs/planejamento.md` | Planejamento aprovado pelo usuário |
| `docs/pesquisa/01_padroes_notebooks.md` | Repositórios de referência, padrões e exemplos de código |
| `docs/pesquisa/02_como_implementar_genie.md` | Como montar o Genie, benchmarks, limites da Free Edition |
| `docs/ponto_de_parada.md` | Ponto exato onde paramos (gravado por `/pausar`, lido por `/retomar`) |
| imagem de referência (não publicada) | Papéis que o usuário quer como agentes |
| imagem de referência (não publicada) | Modelo visual do diagrama (trocar a empresa da referência por Electrolux) |

## Onde paramos (11/12/2026)

- [x] Pesquisa
- [x] Planejamento (aprovado)
- [x] `prd.md` escrito e aprovado (11/12/2026)
- [x] Login no Databricks testado
- [x] Plano de implementação: `docs/superpowers/plans/2026-12-11-desafio-genie.md`
- [x] Fase 1: 10 agentes, 10 skills, `git init` (`python -m pytest tests/test_fase1.py`: 22 passando). Commit inicial feito
- [x] Fase 2: catálogo, schemas, volume, metric views testadas, bundle validado
- [x] Fase 3: gerador (`python src/01_geracao/gerador.py --saida data`)
- [x] Fase 4: bronze e silver rodando (`databricks bundle deploy` e `bundle run electrolux_medalhao`). Lotes 1 e 2 carregados; aceites 1 a 4 passam (`tests/validacao/silver.sql`)
- [x] Fase 5: gold (pipeline), `gold_ai` (`python tools/sql.py src/05_governanca/gold_ai.sql`) e tags (`tags.sql`). Validações `gold.sql`, `comentarios.sql` e `silver.sql` passam
- [x] Fase 6: gabarito em `benchmark/gabarito/` (`python tools/gabarito.py`), conferido pelo `avaliador-benchmark` a partir da silver: 13 de 13 iguais. Pergunta 11 reescrita com aprovação do usuário
- [x] Fase 7: baseline e Genie. R0 a R5 e 3 execuções finais exportadas em `benchmark/rodadas/` (F1 13, F2 13, F3 15 de 15). **Go-live: NO-GO** (Q7, crítica, errou em 2 de 3). Segunda tentativa (view `comparativo_ano_anterior`): G1 13 de 15, G2 10 de 13, G3 não rodada; **segue NO-GO** (14/12/2026). Decisão e plano para passar em `benchmark/decisao_go_live.md`
- [x] Fase 8: plano de adoção e guia em `docs/adocao/` (Task 12)
- [x] Fase 9 (Task 13): diagrama, slides (`apresentacao/slides.html`, com prints do Genie em `apresentacao/prints/`), roteiro e capturas do plano B (fora do Git) prontos. Ensaio cronometrado dispensado pelo usuário (14/12/2026). O logo local fica em `apresentacao/marca/`, fora do Git

As "Interpretações assumidas" do plano foram confirmadas pelo usuário. Atualize esta lista ao concluir cada etapa.

## Ambiente

- Rotina de sessão: `/pausar` grava o ponto de parada em `docs/ponto_de_parada.md` (não commita sozinho); `/retomar` lê esse ponto, confere git e login do Databricks e espera a decisão do usuário. Comandos em `.claude/commands/`

- Databricks Free Edition, perfil do CLI: `<perfil-do-cli>` (CLI v1.29.0). Se o login expirar:
  `databricks auth login --host https://<workspace>.cloud.databricks.com --profile <perfil-do-cli>`
- SQL Warehouse: `<id-do-warehouse>` (Serverless Starter, 2X-Small)
- Catálogo: `electrolux` (criado). Metric views funcionam. SQL pela máquina: `python tools/sql.py arquivo.sql [--validar]`
- Windows 11, PowerShell; Git e Python 3.14 instalados
- `databricks aitools install` (skills oficiais) foi sugerido pelo CLI e **não** foi instalado

## Decisões já tomadas

- Lakeflow Declarative Pipelines + bundle, com bronze, silver e gold em um único pipeline (a Free Edition permite 1 ativo por tipo).
- Os agentes são do Claude Code (ajudam a construir), não agentes dentro do Databricks.
- 24 meses de dados: 01/12/2024 a 30/11/2026.
- Mudança nas métricas, nas 15 perguntas ou no critério de go-live precisa de aprovação do usuário.

## Regra para métricas

Toda medida de metric view precisa de `display_name`, `format` (moeda em BRL) e `synonyms` (1 a 10, sem repetir entre medidas). Criou ou mudou uma medida em `src/05_governanca/gold_ai.sql`: atualize os três junto, rode `python -m pytest tests/test_metricas.py`, aplique com `python tools/sql.py src/05_governanca/gold_ai.sql` e depois `tags.sql`.

## Cuidados

- As metric views já têm sinônimos, que no PRD só entram na R3. Rodar a R2 com as metric views **sem** `synonyms` e reaplicar na R3, senão não dá para separar o ganho de cada rodada.
- Baseline do benchmark em schema separado, **sem** comentários nem PK/FK, senão a primeira rodada sai inflada.
- Gabarito escrito antes de configurar o Genie; SQL de exemplo não copia perguntas do benchmark.
- Exportar cada rodada no mesmo dia: o detalhe dos resultados some em uma semana.
- Estourar a cota da Free Edition desliga a computação pelo resto do dia. A demo precisa de plano B com capturas.
