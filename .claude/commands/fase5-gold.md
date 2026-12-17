---
description: Fase 5 - modelo dimensional, métricas e metadados
---

Siga `.claude/orquestracao.md` (ciclo de toda fase) para a **fase 5: gold, gold_ai e governança**. Responda em português. Leia `docs/projeto.md` e `docs/fases.md` antes de tudo.

## Entrada
Fase 4 aprovada.

## Passos
1. Declare o grão de cada tabela e confira joins que multiplicam linhas antes de codificar.
2. Gold com PK e FK; `gold_ai` como único conjunto que o Genie enxerga, com nomes de negócio e sem dado pessoal.
3. Metric views com `display_name`, `format` e `synonyms` em toda medida.
4. Comente 100% de silver, gold e gold_ai; aplique tags.
5. Gere a `baseline` (cópia sem comentário, PK, FK nem tag).
6. Rode `gold.sql`, `comentarios.sql`, `baseline.sql` e `tests/test_metricas.py`.

7. Projeto real: matriz de acesso por grupo, filtros por linha e máscaras onde houver restrição, testados com um usuário de cada grupo (guia, 6.2). Peça aprovação antes de mudar permissão.

## Pronto quando
As validações voltam sem linhas e toda pergunta do PRD tem caminho no modelo.

Ao terminar, pare no passo 5 do ciclo. Não inicie a próxima fase.

Pedido extra do usuário: $ARGUMENTS
