---
name: conduzir-caso
description: Use quando for preciso decidir o próximo passo do desafio_genie, fechar uma fase, registrar uma decisão ou escolher qual agente chamar.
---

# Conduzir o caso

## Quando usar
Ao começar uma sessão, ao terminar uma fase, quando algo bloquear ou quando uma decisão atravessar mais de um papel.

## Entradas
- `prd.md` (fonte da verdade), seções 12 (fases) e 16 (entregáveis)
- `docs/superpowers/plans/2026-12-11-desafio-genie.md` (tarefas)
- `CLAUDE.md`, seção "Onde paramos"
- `docs/decisoes.md`, se existir

## Passos
1. Identificar a primeira tarefa do plano ainda não concluída.
2. Conferir o "Pronto quando" da fase anterior com evidência (comando e saída), não com memória.
3. Escolher o agente:

| Fase | Agentes |
|---|---|
| 2 Ambiente | engenheiro-dados |
| 3 Dados sintéticos | arquiteto-dados, engenheiro-dados |
| 4 Bronze e Silver | engenheiro-dados, governanca-qualidade |
| 5 Gold e governança | arquiteto-dados, governanca-qualidade, analista-dataviz |
| 6 Gabarito | analista-dataviz escreve, avaliador-benchmark confere |
| 7 Genie e rodadas | ai-engineer configura, avaliador-benchmark mede |
| 8 Adoção | aiops-agentops |
| 9 Apresentação | storyteller |

4. Manter a separação: quem constrói não avalia. O gabarito existe antes de o Genie ser configurado.
5. Parar e perguntar ao usuário se algo mudar métricas, as 15 perguntas ou o critério de go-live.
6. Registrar em `docs/decisoes.md`: data, decisão, motivo, alternativa descartada.
7. Atualizar "Onde paramos" no `CLAUDE.md`.

## Entrega
Próxima tarefa definida, decisão registrada e `CLAUDE.md` atualizado.

## Pronto quando
Alguém sem o histórico da conversa lê o `CLAUDE.md` e sabe o que está feito, o que falta e o que está bloqueado.
