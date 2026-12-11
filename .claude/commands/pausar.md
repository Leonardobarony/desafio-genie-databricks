---
description: Grava o ponto exato em que o projeto parou (docs/ponto_de_parada.md) para o /retomar continuar dali
---

Vamos pausar o trabalho no desafio_genie. Responda em português. Grave o ponto de parada para que uma sessão nova continue exatamente daqui, sem depender desta conversa.

## 1. Coletar o estado real (só leitura)

- `git status --short`, `git log --oneline -5` e `git rev-list --left-right --count origin/main...HEAD` (quanto falta empurrar).
- O que estava em andamento nesta sessão, a última decisão tomada e qualquer pergunta que o usuário ainda não respondeu.
- Tarefas em segundo plano ainda rodando (não pare nenhuma; só registre).

## 2. Escrever `docs/ponto_de_parada.md` (sobrescreve o anterior)

Formato fixo e curto, com estas seções, nesta ordem:

```markdown
# Ponto de parada

**Data:** AAAA-MM-DD · **Fase:** <fase atual e situação, ex.: fase 7 concluída, go-live NO-GO>

## Em andamento
<o que estava sendo feito e em que passo; "nada" se estiver tudo fechado>

## Decisão aberta
<a pergunta que o usuário ainda não respondeu e as opções; "nenhuma" se não houver>

## Próximo passo
<a primeira ação ao voltar, em uma frase>

## Estado fora do git
<workspace do Databricks: configuração do Genie aplicada, rodada vigente, ids de space e run, tarefas em segundo plano, cota da Free Edition>

## Git
<arquivos não commitados, commits locais sem push, e se a cópia pública anonimizada está desatualizada>

## Regras que valem na volta
<aprovações pendentes: mudança nas métricas, nas 15 perguntas ou no go-live precisa do usuário; qualquer outra regra relevante para o passo seguinte>
```

Regras: não grave segredos, tokens, e-mail nem dados pessoais. Ids de space e de run podem entrar (a cópia pública não leva este arquivo).

## 3. CLAUDE.md

Atualize o checklist "Onde paramos" **só** se alguma fase mudou de estado desde a última gravação.

## 4. Fechar

- **Não faça commit nem push sozinho.**
- Mostre ao usuário um resumo de 3 a 5 linhas do que foi gravado.
- Termine com a pergunta, em um parágrafo próprio: se quer commitar `docs/ponto_de_parada.md` (e o que mais estiver pendente) pela skill `commit`.

$ARGUMENTS
