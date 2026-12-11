# Como implementar o Genie Agent

Pesquisa feita em 11/12/2026. O nome atual do produto é **Genie Agents** (antes Genie Spaces).

## 1. Ordem recomendada pela Databricks

Fonte: [Curate an effective Genie Agent](https://docs.databricks.com/aws/en/genie-agents/best-practices)

1. Dados bem documentados: descrições de tabelas e colunas no Unity Catalog; joins já resolvidos em views ou metric views.
2. Começar pequeno: poucas instruções, poucas perguntas.
3. Um especialista do negócio ajuda a definir o agente.
4. Metadados e sinônimos no próprio agente.
5. Para ensinar regra de negócio, nesta ordem de preferência: **SQL expressions** → **SQL de exemplo** → texto livre só como último recurso.
6. Instruções sobre quando pedir esclarecimento, no fim das instruções gerais.
7. Testar com benchmarks e ajustar.
8. Versionar o deploy com bundles e fazer teste com usuários.

## 2. Limites

| Item | Limite |
|---|---|
| Tabelas/views/metric views por agente | até 50 (recomendado: 5 ou menos) |
| Instruções por agente | 100 (cada SQL de exemplo, cada função e o bloco de texto geral contam 1) |
| Trechos na knowledge store | 200 |
| Perguntas de benchmark | 500 |

## 3. Trusted Assets

Fonte: [Tune Genie Agent quality](https://docs.databricks.com/aws/en/genie-agents/tune-quality)

- São SQL de exemplo parametrizados e funções SQL do Unity Catalog que dão respostas verificadas.
- Adicionados em **Configure → Examples**.
- Quem usa o agente precisa de `EXECUTE` nas funções.

## 4. Benchmarks

Fonte: [Test and monitor a Genie Agent](https://docs.databricks.com/aws/en/genie-agents/monitor)

- **Benchmarks → Add benchmark**: pergunta, `SQL Answer` (gabarito) e/ou `Evaluation note` (critério em texto).
- Há dois modos, **Chat** e **Agent**, escolhidos a cada execução. No modo Chat o resultado do SQL é comparado com o do gabarito. No modo Agent um juiz LLM dá a nota.
- Duas páginas da documentação divergem sobre qual é o modo padrão. Por isso, escolher o modo explicitamente e usar o mesmo em todas as rodadas.
- Cada pergunta roda como conversa nova, sem contexto anterior.
- Variações de fraseado são cadastradas como perguntas separadas.
- ⚠️ **Os resultados detalhados ficam visíveis por apenas uma semana.** Exportar ou fotografar cada rodada no mesmo dia.
- As perguntas de benchmark não são usadas para ensinar o agente.

## 5. Limites da Free Edition

Fonte: [Free Edition limitations](https://docs.databricks.com/aws/en/getting-started/free-edition-limitations)

| Recurso | Limite |
|---|---|
| SQL warehouse | 1, tamanho 2X-Small |
| Pipelines Lakeflow | 1 ativo por tipo |
| Jobs | 5 tarefas simultâneas |
| Apps | 3 |
| Cota estourada | computação desligada pelo resto do dia (em casos extremos, do mês) |

A página não lista cota específica do Genie. Metric views precisam ser testadas no workspace logo no início.

## 6. Cuidados para o nosso caso

1. **Baseline limpa.** Comentários e PK/FK do Unity Catalog são lidos pelo Genie automaticamente. Se a gold já estiver documentada, a baseline sai inflada e não dá para mostrar a evolução. Criar a baseline em um schema com cópia das tabelas sem metadados.
2. **Datas fixas.** Perguntas de benchmark com períodos explícitos, não "mês passado", para o gabarito não mudar com o tempo. (Prática sugerida na skill do workshop.)
3. **Não ensinar a prova.** SQL de exemplo não deve copiar as perguntas do benchmark.
4. **Cota.** Não rodar benchmark na véspera ou no dia da apresentação sem folga.
