---
description: Fase 2 - workspace, catálogo, schemas e bundle
---

Siga `.claude/orquestracao.md` (ciclo de toda fase) para a **fase 2: ambiente**. Responda em português. Leia `docs/projeto.md` e `docs/fases.md` antes de tudo.

## Entrada
Fase 1 aprovada.

## Passos
1. `databricks current-user me -p <perfil>`. Se falhar, peça ao usuário `! databricks auth login --host <url> --profile <perfil>`.
2. Consulte a documentação atual (Context7) antes de usar API do Databricks.
3. Leve `tools/sql.py` (ajuste `PERFIL` e `WAREHOUSE`), `databricks.yml`, `resources/pipeline.yml` e `src/00_setup/setup.sql`.
4. Crie catálogo, schemas (`landing`, `bronze`, `silver`, `gold`, `gold_ai`, `baseline` sem comentário) e o volume.
5. Teste uma metric view descartável, consulte com `MEASURE()` e apague. Registre o resultado em `docs/decisoes.md`.
6. `databricks bundle validate -p <perfil>`.

7. Projeto real: targets `dev` e `prod` com catálogos separados, `prod` em `mode: production` com `run_as` de service principal; perfil e warehouse em variáveis de ambiente (guia, 6.1). Não faça deploy em `prod` nesta fase.

## Pronto quando
Bundle válido, schemas criados e a decisão sobre metric views registrada.

Ao terminar, pare no passo 5 do ciclo. Não inicie a próxima fase.

Pedido extra do usuário: $ARGUMENTS
