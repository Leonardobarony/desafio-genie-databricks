---
description: Fase 1 - adaptar agentes, skills e repositório ao projeto
---

Siga `.claude/orquestracao.md` (ciclo de toda fase) para a **fase 1: agentes, skills e repositório**. Responda em português. Leia `docs/projeto.md` e `docs/fases.md` antes de tudo.

## Entrada
`prd.md` aprovado.

## Passos
1. Os agentes e skills copiados falam do caso Electrolux. Troque nome do cenário, perfil do CLI, seções do PRD, personas, métricas, grãos e nomes de objetos pelos deste projeto. Inclua `pausar.md` e `retomar.md`.
2. Na skill `pipeline-lakeflow`, troque a parte de dados sintéticos pelo tipo de origem de `docs/projeto.md`.
3. Crie `.gitignore` (`data/`, `.env`, `.databricks/`, capturas, imagens sensíveis) e um `tests/test_fase1.py` que confira os agentes e skills.
4. `git init` se preciso.
5. Busque em `.claude/` pelo nome do cenário anterior ("Electrolux"), pelo perfil do CLI anotado no `CLAUDE.md` do repositório de referência e por "desafio_genie": não pode sobrar nada (fora este comando).

## Pronto quando
`python -m pytest tests/test_fase1.py` passa e a busca volta vazia.

Ao terminar, pare no passo 5 do ciclo. Não inicie a próxima fase.

Pedido extra do usuário: $ARGUMENTS
