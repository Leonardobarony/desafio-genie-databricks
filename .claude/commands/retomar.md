---
description: Volta ao ponto exato em que o projeto parou, lendo docs/ponto_de_parada.md e conferindo o estado real
---

Vamos retomar o desafio_genie de onde paramos. Responda em português. Esta etapa é **só leitura**: não altere arquivos, não rode SQL de escrita, não execute o benchmark e não faça commit.

## 1. Ler o ponto gravado

- `docs/ponto_de_parada.md` (gravado pelo `/pausar`). Se não existir, avise que não há ponto gravado e use o `CLAUDE.md` ("Onde paramos") e o `git log` no lugar.
- `CLAUDE.md` para as regras e o status das fases. Abra o `prd.md` ou o plano (`docs/superpowers/plans/`) só se precisar de detalhe do passo seguinte.

## 2. Conferir o estado real

- `git status --short`, `git log --oneline -5` e `git rev-list --left-right --count origin/main...HEAD`.
- Login do Databricks: `databricks current-user me --profile <perfil-do-cli>`. Se expirou, mostre o comando de login do CLAUDE.md para o usuário rodar com `! <comando>`.
- Compare com o que o ponto de parada diz. Se divergir (commits novos, arquivos alterados, login caído), diga qual lado está certo antes de seguir.

## 3. Responder

Um resumo curto, em português:

1. **Onde paramos** (fase e situação).
2. **O que está aberto** (a decisão pendente, com as opções).
3. **Próximo passo** sugerido, com a sua recomendação.
4. **Alertas**: divergências, itens não commitados, cópia pública desatualizada, login.

Termine reapresentando a decisão aberta em um parágrafo próprio e **espere a resposta do usuário** antes de executar qualquer coisa.

$ARGUMENTS
