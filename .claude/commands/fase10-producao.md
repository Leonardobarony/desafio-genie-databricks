---
description: Fase 10 - checklist e entrada em produção de um projeto real
---

Siga `.claude/orquestracao.md` (ciclo de toda fase) para a **fase 10: entrada em produção**. Responda em português. Leia `docs/projeto.md` e `docs/fases.md` antes de tudo.

## Entrada
Fase 8 aprovada e GO registrado. Com NO-GO, pare. Vale só para projeto real; a fase 9 não é exigida.

## Passos
1. Monte `docs/producao.md` com o checklist da seção 6.6 de `docs/replicacao/guia.md`: item, estado, evidência e responsável.
2. Escreva o plano de volta atrás e o que fazer quando a carga falhar.
3. Mostre o que será implantado e onde. **Peça aprovação explícita antes de qualquer deploy em `prod`.**
4. `databricks bundle validate -t prod` e, aprovado, `databricks bundle deploy -t prod`.
5. Valide os dados em produção, teste o acesso de um usuário de cada grupo e o aviso de falha.
6. O `avaliador-benchmark` mede o space de produção, 3 execuções. Sem GO ali, não libere para os usuários.
7. Liberar o acesso aos usuários é o último passo e tem aprovação própria.

## Pronto quando
Todos os itens do checklist têm evidência e o usuário aprovou a liberação.

Ao terminar, pare no passo 5 do ciclo.

Pedido extra do usuário: $ARGUMENTS
