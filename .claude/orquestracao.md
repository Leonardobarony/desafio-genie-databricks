# Orquestração por fases

Regras comuns a todos os comandos `/faseN-*`. O usuário controla o processo: **nenhuma fase começa sozinha e nenhuma é dada como aprovada sem o usuário dizer**.

## Fases

| Comando | Fase | Agentes | Portão (só passa com) |
|---|---|---|---|
| `/fase0-iniciar` | Descoberta, PRD e plano | `fde`, `requisitos-projeto` | PRD e plano aprovados |
| `/fase1-time` | Agentes, skills, repositório | `fde` | teste de estrutura passando |
| `/fase2-ambiente` | Workspace, catálogo, bundle | `engenheiro-dados` | bundle válido e metric view testada |
| `/fase3-ingestao` | Origem dos dados até a `landing` ou `bronze` | `arquiteto-dados`, `engenheiro-dados` | contagens conferem com a origem |
| `/fase4-bronze-silver` | Limpeza, quarentena, histórico | `engenheiro-dados`, `governanca-qualidade` | reconciliação, idempotência e incremental |
| `/fase5-gold` | Modelo, métricas, metadados | `arquiteto-dados`, `governanca-qualidade`, `analista-dataviz` | zero coluna sem comentário e métricas conferidas |
| `/fase6-gabarito` | Perguntas e respostas certas | `analista-dataviz` escreve, `avaliador-benchmark` confere | os dois caminhos dão o mesmo número |
| `/fase7-genie` | Genie, rodadas, go-live | `ai-engineer` configura, `avaliador-benchmark` mede | decisão GO ou NO-GO escrita |
| `/fase8-adocao` | Piloto e operação | `aiops-agentops` | cada meta tem medida e cada risco tem dono |
| `/fase9-apresentacao` | Slides, roteiro, plano B | `storyteller` | demo funciona só com as capturas |
| `/fase10-producao` | Entrada em produção (projeto real) | `fde`, `aiops-agentops`, `engenheiro-dados`; `avaliador-benchmark` mede | checklist completo e GO no ambiente de produção |

A fase 10 exige a fase 8 aprovada e um GO; não depende da 9. A seção 6 de `docs/replicacao/guia.md` detalha as exigências de produção.

`/fases` mostra onde o projeto está, sem alterar nada.

Os arquivos de código citados nos comandos (`tools/`, `src/`, `resources/`, `tests/`, `databricks.yml`) vêm do repositório de referência anotado em `docs/projeto.md`. Ele é só leitura: copie para o projeto novo e adapte.

## Ciclo de toda fase

1. **Conferir a entrada.** Ler `docs/projeto.md` e `docs/fases.md`. Se a fase anterior não está `aprovada`, parar e dizer o que falta. O usuário pode mandar seguir mesmo assim; registrar isso em `docs/decisoes.md`.
2. **Planejar.** Mostrar em poucas linhas: o que será criado ou alterado, o que será executado no workspace e o custo ou cota envolvido. **Esperar o "ok".**
3. **Executar** com os agentes da fase. Quem constrói não avalia.
4. **Provar.** Rodar os testes e validações e mostrar a saída. Sem saída, não está pronto.
5. **Parar.** Gravar a fase como `aguardando aprovação` em `docs/fases.md`, resumir o que foi feito, o que ficou de fora e pedir a aprovação. Só depois do "aprovo": marcar `aprovada`, atualizar o `CLAUDE.md` e oferecer o commit (skill `commit`).

Nunca iniciar a fase seguinte na mesma resposta.

## Sempre pedir aprovação antes de

- mudar definição de métrica, pergunta do benchmark ou critério de go-live;
- conectar ou alterar um sistema de origem (banco, data lake, VPN, permissão);
- copiar dados com informação pessoal;
- apagar ou sobrescrever tabela, volume ou space;
- rodar algo que gaste cota ou gere custo relevante;
- push ou publicação;
- deploy em produção ou mudança de permissão.

Segredos vão em secret scope ou no login do CLI, nunca em arquivo do repositório.

## `docs/fases.md`

Se o arquivo não existir, o estado vem da seção "Onde paramos" do `CLAUDE.md`. Fase já concluída lá **não é refeita** sem pedido explícito.

```markdown
# Fases

| Fase | Estado | Data | Evidência |
|---|---|---|---|
| 0 | aprovada | AAAA-MM-DD | prd.md |
| 1 | aguardando aprovação | AAAA-MM-DD | pytest: N passando |
| 2 | pendente | | |
```

Estados: `pendente`, `em andamento`, `aguardando aprovação`, `aprovada`, `bloqueada` (com o motivo na evidência).
