---
description: Fase 6 - gabarito do benchmark, antes de configurar o Genie
---

Siga `.claude/orquestracao.md` (ciclo de toda fase) para a **fase 6: gabarito**. Responda em português. Leia `docs/projeto.md` e `docs/fases.md` antes de tudo.

## Entrada
Fase 5 aprovada e nenhum Genie configurado sobre estes dados.

## Passos
1. Um SQL por pergunta em `benchmark/gabarito/`, com datas fixas; critério Good/Bad para a ambígua e a fora do escopo.
2. `python tools/gabarito.py`.
3. O `avaliador-benchmark` recalcula tudo a partir da silver **sem ler** os SQLs do analista.
4. Divergência: corrigir a causa. Se a pergunta admite mais de uma resposta, levar a reescrita ao usuário.
5. Com dado real, peça ao dono de negócio que valide os números contra um relatório oficial.

6. Projeto real: congele o recorte com data de corte e separe perguntas reservadas, que o `ai-engineer` não vê (guia, 6.5).

## Pronto quando
Os dois caminhos batem e o usuário aprovou as perguntas.

Ao terminar, pare no passo 5 do ciclo. Não inicie a próxima fase.

Pedido extra do usuário: $ARGUMENTS
