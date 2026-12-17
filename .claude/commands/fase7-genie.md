---
description: Fase 7 - configurar o Genie, medir rodada a rodada e decidir o go-live
---

Siga `.claude/orquestracao.md` (ciclo de toda fase) para a **fase 7: Genie e rodadas**. Responda em português. Leia `docs/projeto.md` e `docs/fases.md` antes de tudo.

## Entrada
Fase 6 aprovada.

## Passos
1. Uma rodada por vez, mudando uma coisa: R0 baseline; R1 comentários, PK e FK; R2 gold_ai e metric views sem sinônimos; R3 sinônimos e SQL expressions; R4 instruções e SQL de exemplo; R5 esclarecimento e recusa.
2. Antes de cada rodada diga a hipótese; depois, exporte **no mesmo dia** e preencha a causa de cada erro.
3. `python tools/genie.py` (`criar-r0`, `tabelas`, `gold-ai`, `expressoes`, `instrucoes`, `rodar`, `exportar`). Ajuste catálogo, título e lista de tabelas no script. `tests/test_sem_cola.py` deve passar.
4. Pare depois de cada rodada e pergunte se segue para a próxima.
5. Versão final: 3 execuções seguidas e decisão escrita em `benchmark/decisao_go_live.md`, mesmo que seja NO-GO.

6. Projeto real: antes do GO, meça também as perguntas reservadas, sem ajustar o Genie a elas.

## Pronto quando
Todas as rodadas exportadas e a decisão escrita com o plano para passar, se não passou.

Ao terminar, pare no passo 5 do ciclo. Não inicie a próxima fase.

Pedido extra do usuário: $ARGUMENTS
