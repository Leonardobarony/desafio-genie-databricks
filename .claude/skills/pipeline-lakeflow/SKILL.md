---
name: pipeline-lakeflow
description: Use quando for preciso gerar os dados sintéticos, escrever ou rodar o pipeline Lakeflow, publicar o bundle ou provar idempotência.
---

# Pipeline Lakeflow

## Quando usar
Nas fases 2 a 5 e sempre que código em `src/`, `resources/` ou `databricks.yml` mudar.

## Entradas
- `prd.md`, seções 5 e 6
- Plano, tarefas 4 a 8 (interfaces e testes)
- `docs/pesquisa/01_padroes_notebooks.md` (padrões de quarentena e AUTO CDC)

## Passos
1. Consultar a documentação atual (Context7) antes de usar API do Databricks.
2. Escrever o teste primeiro. O que dá para testar localmente (gerador, regras) não gasta cota.
3. Gerar dados com semente `42`, período 01/12/2024 a 30/11/2026, em `lote_1` e `lote_2` (novembro/2026).
4. Bronze com Auto Loader; silver com expectations nomeadas e quarentena; SCD2 de clientes com `AUTO CDC`.
5. Publicar e rodar com `databricks bundle deploy -p <perfil-do-cli>` e `bundle run`.
6. Validar com `python tools/sql.py tests/validacao/<arquivo>.sql --validar` (zero linhas = passou).
7. Cada notebook ou módulo diz objetivo, entradas e saídas no topo; nada de catálogo fixo.

## Entrega
Pipeline rodando no workspace, testes passando e código no Git.

## Pronto quando
Os 5 critérios de aceite do PRD passam com saída registrada. Rodar duas vezes não muda contagens nem somas, o lote 2 só adiciona o que é novo, bronze = válidas + quarentena + duplicatas, cada sujeira aparece contada e não há coluna sem comentário.
