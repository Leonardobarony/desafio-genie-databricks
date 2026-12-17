---
description: Fase 0 - descoberta, PRD e plano de um projeto novo
---

Siga `.claude/orquestracao.md` (ciclo de toda fase) para a **fase 0: descoberta, PRD e plano**. Responda em português. Leia `docs/projeto.md` e `docs/fases.md` antes de tudo.

## Entrada
Nenhuma fase anterior. Se já existir `prd.md` aprovado, apenas mostre o estado e pare.

## Passos
1. Use `superpowers:brainstorming`. Pergunte uma coisa por vez: problema, quem usa e que decisão toma, o que está fora do escopo, o que seria fracasso.
2. Descubra a **origem dos dados**: sintéticos, data lake ou on-premise (ver `docs/replicacao/guia.md`, seção 5). Registre volume, frequência, quem é o dono e se há dado pessoal.
3. Se for projeto real, pergunte sobre ambientes (dev e prod), quem pode ver o quê, dado pessoal, frequência da carga e quem responde pela produção (guia, seção 6).
4. Grave `docs/projeto.md` com: nome do projeto e da empresa, perfil do CLI, id do warehouse, catálogo, tipo de origem, período dos dados e o **caminho do repositório de referência** (o `desafio_genie`).
5. Escreva `prd.md`: métricas com fórmula, cerca de 15 perguntas de benchmark com as críticas marcadas, critério de go-live, fases.
6. Depois do PRD aprovado, escreva o plano com `superpowers:writing-plans`.
7. Crie `docs/fases.md` e `docs/decisoes.md`.

## Pronto quando
O usuário aprovou o PRD e o plano, e cada métrica tem fórmula sem ambiguidade.

Ao terminar, pare no passo 5 do ciclo. Não inicie a próxima fase.

Pedido extra do usuário: $ARGUMENTS
