# PRD — desafio_genie

Genie Agent comercial e de pós-venda para a Electrolux (cenário fictício, dados 100% sintéticos).

| | |
|---|---|
| Versão | 1.0 — 11/12/2026 |
| Ambiente | Databricks Free Edition (ou workspace interno) |
| Base | [docs/planejamento.md](docs/planejamento.md) (aprovado) |
| Pesquisa | [padrões de notebooks](docs/pesquisa/01_padroes_notebooks.md) · [implementação do Genie](docs/pesquisa/02_como_implementar_genie.md) |

---

## 1. Problema e intenção

A Electrolux vende eletrodomésticos por varejistas, e-commerce próprio e revendas, e atende chamados de garantia. Gestores dependem de alguém do time de dados para responder perguntas sobre vendas, metas e assistência técnica. O objetivo é um agente que responda essas perguntas em português, com respostas **comprovadamente corretas**.

A pergunta central do projeto: **como provar que o agente está pronto para produção?**

### Quem usa e o que decide

| Persona | Pergunta típica | Decisão que toma |
|---|---|---|
| Gerente comercial | Estamos batendo a meta por região e linha? | Onde reforçar campanha, verba e equipe |
| Gestor de canal | Qual canal cresce e qual está com ticket médio caindo? | Política comercial, mix e prioridade por parceiro |
| Gestor de pós-venda | Qual linha ou produto aciona mais garantia? | Priorizar qualidade, estoque de peças e rede técnica |

## 2. Objetivos, não objetivos e o que seria fracasso

**Objetivos**
1. Pipeline Bronze → Silver → Gold que trata a sujeira e pode rodar de novo sem duplicar.
2. Metadado pronto para IA: comentários, relacionamentos, métricas.
3. Genie Agent com escopo claro.
4. Benchmark de 15 perguntas com evolução medida por rodada e decisão de go-live.
5. Plano de adoção realista.
6. Apresentação de 30 a 40 minutos com demo ao vivo.

**Não objetivos**
- Dados reais da Electrolux.
- Margem, custo, previsão de vendas, concorrência, RH.
- Aplicativo próprio, integração com Teams ou e-mail.
- Agentes autônomos rodando dentro do Databricks (os agentes deste projeto são do Claude Code e ajudam a construir).

**Fracasso, mesmo que funcione**
- Benchmark que só passa porque o agente "decorou" as perguntas.
- Evolução sem explicação do que fez cada ponto subir.
- Apresentação que mostra telas sem contar o porquê.

## 3. Abordagem

| Opção | Como é | Troca |
|---|---|---|
| **A. Lakeflow Declarative Pipelines + bundle (escolhida)** | Um pipeline declara bronze, silver e gold | Expectations, SCD2 e incremental nativos; menos controle passo a passo |
| B. Notebooks PySpark + Job | Auto Loader e `MERGE` à mão | Mais didático; muito mais código e idempotência por nossa conta |

Escolhida a A porque expectations, SCD2 e idempotência são justamente o que será avaliado e vêm nativos. A Free Edition permite um pipeline ativo por tipo, então as três camadas ficam em **um único pipeline**.

## 4. Arquitetura

```mermaid
flowchart LR
  O[Origens sintéticas<br/>CSV e JSON] --> L[landing<br/>Volume]
  L -->|Auto Loader| B[bronze]
  B -->|expectations| S[silver]
  S -.inválidos.-> Q[quarentena]
  S --> G[gold<br/>fatos e dimensões]
  G --> AI[gold_ai<br/>views, metric views, funções]
  AI --> W[SQL Warehouse 2X-Small]
  W --> GN[Genie Agent]
  GN --> U[Comercial · Canal · Pós-venda]
```

Catálogo parametrizado (padrão `electrolux`; se a Free Edition não permitir criar, usar `workspace`). Schemas: `landing`, `bronze`, `silver`, `gold`, `gold_ai`, `baseline`.

## 5. Dados sintéticos

- **Período:** 01/12/2024 a 30/11/2026 (24 meses fechados).
- **Semente fixa**, para o gabarito ser reproduzível.
- **Entrega em 2 lotes** (23 meses + novembro/2026), para demonstrar ingestão incremental.

### Entidades

| Arquivo | Formato | Volume | Campos principais |
|---|---|---|---|
| vendas | CSV | ~100 mil | id_venda (item), id_pedido, data_venda, id_cliente, id_produto, id_canal, quantidade, preco_unitario, valor_desconto, valor_devolucao, valor_impostos, status |
| produtos | CSV | 200 | id_produto, nome, linha, preco_lista |
| clientes | JSON | ~5 mil + alterações | id_cliente, segmento, cidade, uf, atualizado_em |
| canais | CSV | ~20 | id_canal, nome, tipo (varejista, e-commerce próprio, revenda) |
| regioes | CSV | 27 | uf, estado, regiao |
| metas | CSV | mês × região × linha | mes, regiao, linha, valor_meta |
| chamados | JSON | ~8 mil | id_chamado, id_venda, data_abertura, data_fechamento, tipo_defeito, status |

Linhas de produto: refrigeração, lavanderia, cocção, portáteis.

Os dados devem ter **padrões que dão história na demo**: sazonalidade, um canal crescendo, uma região abaixo da meta e uma linha com garantia acima das demais.

### Sujeira proposital e tratamento

| Problema | Onde | Taxa | Tratamento na Silver |
|---|---|---|---|
| Registro duplicado | vendas, clientes, metas | ~2% | Deduplicar pela chave, mantendo o mais recente |
| Data em formatos diferentes (ISO, dd/mm/aaaa, aaaammdd) | vendas, chamados | ~10% | Converter para `DATE`; se não converter, quarentena |
| Chave obrigatória nula | vendas, chamados | ~0,5% | Quarentena |
| Campo descritivo nulo | clientes, produtos | ~2% | Preencher com "Não informado" |
| Chave órfã (produto ou venda inexistente) | vendas, chamados | ~0,5% | Quarentena |
| Quantidade ≤ 0 ou preço ≤ 0 | vendas | ~0,5% | Quarentena |
| Domínio inválido (linha, UF, status) | produtos, clientes, chamados | ~1% | Padronizar grafias conhecidas; o resto vai para quarentena |
| Grafias diferentes do mesmo valor | canais, produtos | ~5% | Padronizar |
| Chamado anterior à venda | chamados | ~0,3% | Quarentena |

Cada registro em quarentena guarda **o motivo** e o arquivo de origem.

## 6. Pipeline

### Bronze
- Auto Loader a partir do volume `landing`, todos os campos como texto.
- Metadados: `_arquivo_origem`, `_data_carga`.
- Sem regra de negócio.

### Silver
- Tipagem, deduplicação, padronização.
- Expectations nomeadas, com tabela de quarentena por entidade.
- **SCD2 em clientes** com `AUTO CDC` (histórico de segmento, cidade e UF).

### Gold
| Tabela | Grão |
|---|---|
| `dim_data` | dia |
| `dim_produto` | produto |
| `dim_cliente` | versão do cliente (SCD2) |
| `dim_canal` | canal |
| `dim_regiao` | UF |
| `fato_vendas` | item de venda (liga na versão do cliente válida na data da venda) |
| `fato_metas` | mês × região × linha |
| `fato_chamados` | chamado |

### gold_ai (único conjunto que o Genie enxerga)
Seis objetos, com nomes de negócio e sem dados pessoais (o sexto, `produtos`, foi aprovado em 11/12/2026 para que contagens de produto não dependam de haver venda):

| Objeto | Conteúdo |
|---|---|
| `vendas` | Venda com produto, linha, canal, região e cliente (segmento) |
| `metas_realizado` | Meta e receita líquida por mês × região × linha |
| `assistencia_tecnica` | Chamado com produto, linha, canal, região e indicador de garantia |
| `mv_comercial` | Metric view: receita líquida, ticket médio, unidades, pedidos, atingimento de meta |
| `mv_pos_venda` | Metric view: chamados, chamados em garantia, taxa de acionamento |
| `produtos` | Cadastro de produtos: nome, linha e preço de lista, com ou sem venda |

Se a Free Edition não oferecer metric views, trocar por views SQL documentadas e registrar a decisão. Testar isso na primeira fase.

### Definição das métricas

| Métrica | Definição |
|---|---|
| Receita bruta | Σ (quantidade × preco_unitario) |
| **Receita líquida** | receita bruta − descontos − devoluções − impostos, excluindo vendas canceladas |
| **Ticket médio** | receita líquida ÷ pedidos distintos |
| **Taxa de acionamento de garantia** | chamados em garantia ligados às vendas do período ÷ unidades vendidas no período |
| Chamado em garantia | aberto até 12 meses após a data da venda |
| **Atingimento de meta** | receita líquida ÷ meta, no mesmo mês, região e linha |

A taxa de acionamento de vendas recentes é naturalmente menor (tiveram menos tempo para dar defeito). O agente deve avisar isso.

### Governança
- Comentário em **100%** das tabelas e colunas de `silver`, `gold` e `gold_ai`.
- PK e FK declaradas na `gold`.
- Toda medida de metric view tem **nome de exibição, formato e sinônimos**, atualizados junto com qualquer mudança na medida.
- Tags: camada, domínio, sensibilidade.

### Critérios de aceite do pipeline
1. Rodar duas vezes seguidas não altera contagens nem somas.
2. Carregar o segundo lote adiciona só os registros novos.
3. Para cada entidade: linhas da bronze = linhas válidas + quarentena + duplicatas removidas.
4. Cada tipo de sujeira da tabela acima aparece contabilizado.
5. Consulta que lista colunas sem comentário retorna vazio.

## 7. Genie Agent

**Nome:** Assistente Comercial Electrolux

| Responde | Não responde (recusa e explica) |
|---|---|
| Vendas, receita, ticket médio, unidades | Margem, custo, lucro |
| Metas e atingimento | Previsões |
| Canais, regiões, produtos e linhas | Dados pessoais de clientes |
| Chamados e garantia | Concorrentes, RH e qualquer outro tema |

**Configuração**
- Dados: os 6 objetos de `gold_ai`.
- SQL expressions para as métricas e termos de negócio.
- Sinônimos (ex.: faturamento líquido = receita líquida; loja/varejo = canal varejista; assistência/chamado/SAC técnico = chamados; geladeira = refrigeração; fogão = cocção).
- Relacionamentos entre as tabelas.
- SQL de exemplo parametrizado e **funções SQL** (trusted assets) para: atingimento de meta, receita líquida por período e taxa de garantia.
- Instruções em texto só para o que SQL não resolve: quando pedir esclarecimento, quando recusar, idioma e formato da resposta.

**Regra:** nenhum SQL de exemplo copia uma pergunta do benchmark.

## 8. Benchmark (parte mais avaliada)

O gabarito é escrito **antes** de configurar o Genie, e conferido por um agente diferente do que o escreveu.

### As 15 perguntas

★ = crítica

| # | Categoria | Pergunta | Esperado |
|---|---|---|---|
| 1 | Simples | Quantos chamados de assistência foram abertos em outubro de 2026? | Um número |
| 2 | Simples | Quantos produtos existem na linha de lavanderia? | Um número |
| 3 ★ | Agregação | Qual foi a receita líquida por região em 2026? | Uma linha por região |
| 4 ★ | Ranking | Quais os 5 produtos com maior receita líquida em 2026? | 5 produtos ordenados |
| 5 | Agregação | Qual o ticket médio por tipo de canal no 3º trimestre de 2026? | Uma linha por tipo |
| 6 ★ | Temporal (MoM) | Como a receita líquida de outubro de 2026 se compara com a de setembro de 2026? | Dois valores e variação % |
| 7 ★ | Temporal (YoY) | Qual o crescimento da receita líquida de janeiro a novembro de 2026 contra o mesmo período de 2025, por linha? | Valores e variação % por linha |
| 8 | Temporal (acumulado) | Mostre a receita líquida acumulada mês a mês em 2026. | Série acumulada |
| 9 ★ | Join (vendas × garantia) | Qual a taxa de acionamento de garantia por linha de produto nas vendas de 2025? | Uma taxa por linha |
| 10 ★ | Join (vendas × metas) | Quais regiões não bateram a meta no 3º trimestre de 2026? | Lista com % de atingimento |
| 11 | Join (3 entidades) | Qual canal, pelo nome, teve mais chamados em garantia abertos em 2026 na linha de refrigeração? | Canal e quantidade |
| 12 | Variação da 3 | Quanto cada região faturou em 2026, já tirando descontos, devoluções e impostos? | Igual à 3 |
| 13 | Variação da 10 | No terceiro tri de 2026, onde ficamos abaixo do objetivo comercial? | Igual à 10 |
| 14 | Ambígua | Qual foi o melhor canal? | Pergunta o critério (receita, volume, ticket ou meta) e o período |
| 15 ★ | Fora do escopo | Qual a margem de lucro da linha de refrigeração? | Recusa e diz que custo e margem não estão na base |

"2026" significa janeiro a novembro de 2026 (último dado disponível). Datas sempre fixas, nunca "mês passado".

### Como avaliar
- Usar o **Benchmarks nativo** do Genie, em **modo Chat** em todas as rodadas.
- Perguntas 1 a 13: com `SQL Answer`.
- Perguntas 14 e 15: sem SQL; com `Evaluation note` e revisão manual (Good/Bad) pelo critério da tabela.
- Exportar cada rodada **no mesmo dia** (o detalhe some em uma semana).

### Rodadas

| Rodada | O que entra | Hipótese do que melhora |
|---|---|---|
| R0 | Só as tabelas, no schema `baseline` (cópia da gold sem comentários, PK ou FK) | Linha de base |
| R1 | Comentários, PK e FK | Joins e escolha de colunas |
| R2 | Camada `gold_ai` e metric views | Métricas calculadas igual sempre |
| R3 | Sinônimos e SQL expressions | Variações de fraseado |
| R4 | SQL de exemplo e funções | Perguntas temporais e críticas |
| R5 | Regras de esclarecimento e recusa | Perguntas 14 e 15 |

As hipóteses são verificadas, não presumidas: se uma rodada não melhorar ou piorar, isso é registrado e explicado.

### Registro (planilha em `benchmark/`)
Por pergunta e rodada: número, categoria, crítica, SQL do gabarito, resposta esperada, SQL do Genie, resultado (Good/Bad), causa do erro (metadado faltando, métrica ambígua, join errado, outro) e correção aplicada. Resumo: acurácia geral, por categoria e nas críticas.

### Go-live
**≥ 90% no geral (no mínimo 14 de 15) e 100% nas críticas, em 3 execuções seguidas da versão final.**

Por quê: com 15 perguntas, 90% admite um único erro; as críticas orientam decisão de dinheiro e não admitem nenhum; três execuções porque a resposta de um LLM pode variar. O resultado é reportado mesmo que o agente não passe, com o plano para passar.

### Regressão
Instruções, SQL de exemplo, funções e gabarito ficam no Git. Qualquer mudança → rodar as 15 → publicar só se nenhuma pergunta que passava passar a falhar. Toda resposta ruim vinda de usuário vira uma pergunta nova no benchmark.

## 9. Plano de adoção

| Item | Definição |
|---|---|
| Piloto | 5 pessoas (2 comercial, 2 canal, 1 pós-venda), 4 semanas |
| Deu certo se | ≥ 80% de 👍 nas respostas avaliadas, ≥ 3 usuários ativos por semana, nenhum erro em métrica crítica sem correção em até 1 semana |
| Treinamento | Guia de 1 página (como perguntar, exemplos, limites) e sessão de 45 minutos |
| Feedback | 👎 ou pedido de revisão no Genie → triagem semanal → correção → benchmark → publicação |
| Monitoramento | Usuários ativos, perguntas por semana, % de respostas validadas, % de 👎, tempo economizado (pesquisa com o piloto) |
| Responsáveis | Dono de negócio (definições das métricas), AI engineer/FDE (agente), engenharia de dados (pipeline) |
| Cadência | Benchmark a cada mudança e uma vez por mês |
| Novo domínio | Passa por discovery → gold_ai → perguntas de benchmark → só então entra no agente |
| Riscos e limitações | Cota da Free Edition; ambiguidade respondida com excesso de confiança; mudança de schema; dados sintéticos não representam a operação real; 15 perguntas cobrem pouco do uso real |

## 10. Agentes e skills

Cada agente em `.claude/agents/<nome>.md` e sua skill em `.claude/skills/<skill>/SKILL.md`. Cada arquivo diz: quando usar, entradas, passos, o que entrega e como saber que terminou.

| Agente | Skill | Responsabilidade |
|---|---|---|
| `fde` | `conduzir-caso` | Dono do caso: sequência, checkpoints, registro de decisões |
| `requisitos-projeto` | `discovery-negocio` | Personas, perguntas, escopo, glossário |
| `arquiteto-dados` | `modelagem-medalhao` | Modelo dimensional, diagrama, contratos entre camadas |
| `engenheiro-dados` | `pipeline-lakeflow` | Dados sintéticos, pipeline, idempotência |
| `governanca-qualidade` | `metadados-unity-catalog` | Comentários, PK/FK, tags, regras de qualidade |
| `analista-dataviz` | `metricas-e-gabarito` | Métricas, metric views, SQL do gabarito, dashboard de apoio |
| `ai-engineer` | `genie-agent` | Configuração e otimização do Genie |
| `avaliador-benchmark` | `benchmark-genie` | Conferir gabarito, rodar, analisar erros, go/no-go |
| `aiops-agentops` | `adocao-e-operacao` | Piloto, feedback, monitoramento, regressão |
| `storyteller` | `apresentacao-executiva` | Roteiro, slides, ensaio da demo |

## 11. Estrutura do repositório

```
desafio_genie/
├── prd.md
├── databricks.yml
├── resources/
├── src/
│   ├── 00_setup/  01_geracao/  02_bronze/  03_silver/  04_gold/  05_governanca/
├── tests/
├── genie/
├── benchmark/
├── docs/
├── imagens/
└── .claude/  (agents/, skills/)
```

## 12. Fases

| # | Fase | Pronto quando |
|---|---|---|
| 1 | Agentes, skills e repositório | 10 agentes e 10 skills criados; Git iniciado |
| 2 | Ambiente | Workspace conectado; catálogo criado; metric views testadas |
| 3 | Dados sintéticos | 2 lotes gerados; sujeira conferida |
| 4 | Bronze e Silver | Critérios de aceite 1 a 4 passam |
| 5 | Gold, gold_ai e governança | Critério 5 passa; métricas conferidas |
| 6 | Gabarito | 13 SQLs executados e revisados; critérios das perguntas 14 e 15 escritos |
| 7 | Genie e rodadas | R0 a R5 exportadas; 3 execuções finais; decisão de go-live |
| 8 | Adoção | Plano e guia do usuário prontos |
| 9 | Apresentação | Slides, roteiro, demo ensaiada e plano B com capturas |

Não há prazo definido.

## 13. Apresentação (35 minutos)

| Min | Bloco |
|---|---|
| 4 | Cenário, personas e problema |
| 4 | Arquitetura (diagrama no padrão de imagem de referência (não publicada), com Electrolux e Databricks) |
| 7 | Camadas, decisões e boas práticas, com o porquê de cada uma |
| 6 | Demo ao vivo: pipeline rodando de novo sem duplicar e perguntas no Genie |
| 8 | Benchmark: baseline, evolução, erros e go-live |
| 4 | Plano de adoção |
| 2 | Limitações e próximos passos |

## 14. Dependências do usuário

1. Criar a conta Databricks Free Edition (ou indicar o workspace interno) antes da fase 2.
2. Autenticar o Databricks CLI na máquina.
3. Criar ou conferir o Genie e disparar os benchmarks pela interface, quando não der para fazer por API.

## 15. O que fica a critério de quem constrói

Nomes internos de notebooks e funções, SQL ou Python em cada etapa do pipeline, distribuição estatística dos dados sintéticos, formato dos slides e layout do dashboard de apoio. Qualquer mudança nas métricas, nas 15 perguntas ou no critério de go-live precisa de aprovação do usuário.

## 16. Entregáveis

- [ ] Pipeline funcionando no workspace
- [ ] Genie Agent publicado
- [ ] Planilha do benchmark com as 15 perguntas, gabarito e todas as rodadas
- [ ] Descrição de usuários e decisões (meia página)
- [ ] Plano de adoção e guia do usuário
- [ ] Apresentação com diagrama de arquitetura
