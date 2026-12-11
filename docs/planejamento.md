# Planejamento — desafio_genie

**Status:** aguardando aprovação. Depois de aprovado, vira o `prd.md`.

## 1. Objetivo

Montar, como em um projeto real de cliente, um cenário de ponta a ponta para a **Electrolux** (dados 100% sintéticos): pipeline Bronze → Silver → Gold no Databricks Free Edition, um Genie Agent em cima, um benchmark que prova com números que ele está pronto, e um plano de adoção. Entrega final: apresentação de 30 a 40 minutos com demo ao vivo.

**O que o avaliador olha:** pipeline sólido, metadado pronto para IA, rigor do benchmark (o que mais pesa), explicação do porquê, adoção realista e clareza da história.

## 2. Usuários e decisões

| Persona | Pergunta que faz | Decisão que toma |
|---|---|---|
| Gerente comercial | Estamos batendo a meta por região e linha? | Onde reforçar campanha e verba |
| Gestor de canal | Qual canal cresce, qual tem ticket caindo? | Política comercial e mix por varejista |
| Gestor de pós-venda | Qual produto aciona mais garantia? | Priorizar qualidade, estoque de peças e rede técnica |

## 3. Time de agentes

Agentes do Claude Code (`.claude/agents/`), cada um com a sua skill (`.claude/skills/`). Baseados na imagem de papéis; os marcados com ➕ são sugestões novas.

| Agente | Papel | Skill | Entrega |
|---|---|---|---|
| `fde` | Dono do caso: chama cada perfil quando o caso pede | `conduzir-caso` | Sequência, checkpoints, decisões registradas |
| `requisitos-projeto` | Requisitos e projeto (o "Discovery" / AI Value 360) | `discovery-negocio` | Personas, perguntas de negócio, escopo, glossário |
| `arquiteto-dados` | Desenha o modelo e a arquitetura | `modelagem-medalhao` | Modelo dimensional, diagrama, contratos entre camadas |
| `engenheiro-dados` | Constrói o pipeline | `pipeline-lakeflow` | Dados sintéticos, bronze, silver, gold, idempotência |
| ➕ `governanca-qualidade` | Metadado pronto para IA | `metadados-unity-catalog` | Comentários, PK/FK, tags, regras de qualidade |
| `analista-dataviz` | Define métricas e gabarito | `metricas-e-gabarito` | Metric views, SQL esperado, dashboard de apoio |
| `ai-engineer` | Monta e otimiza o Genie | `genie-agent` | Instruções, sinônimos, SQL de exemplo, funções |
| ➕ `avaliador-benchmark` | Testa de forma independente de quem construiu | `benchmark-genie` | Rodadas, análise de erros, go/no-go, regressão |
| `aiops-agentops` | Mantém o agente no ar | `adocao-e-operacao` | Piloto, feedback, monitoramento, responsáveis |
| ➕ `storyteller` | Conta a história | `apresentacao-executiva` | Roteiro, slides, ensaio da demo |

O "cinturão de ferramentas" da imagem vira etapas: **AI Value 360** → discovery; **Backstage** (do dado ao agente) → pipeline + bundle; **Agent Hub** → Genie publicado para os usuários; **AI Ops / Agent Ops** → monitoramento e regressão.

## 4. Arquitetura

Adaptada da imagem de referência (imagem de referência (não publicada)), com Electrolux no lugar da empresa da referência e só o que a Free Edition suporta.

```mermaid
flowchart LR
  subgraph O[Origens sintéticas]
    V[Vendas / ERP - CSV]
    P[Produtos - CSV]
    C[Clientes e canais - JSON]
    M[Metas comerciais - CSV]
    A[Chamados de assistência - JSON]
  end
  subgraph D[Electrolux · Databricks + Unity Catalog]
    L[landing<br/>Volume] -->|Auto Loader| B[bronze<br/>cópia fiel + metadados]
    B -->|expectations| S[silver<br/>limpo + SCD2]
    S -.inválidos.-> Q[quarentena]
    S --> G[gold<br/>fatos e dimensões]
    G --> AI[gold_ai<br/>views + metric views + funções]
  end
  O --> L
  AI --> W[SQL Warehouse]
  W --> GN[Genie Agent]
  GN --> U1[Gerente comercial]
  GN --> U2[Gestor de canal]
  GN --> U3[Gestor de pós-venda]
```

### Abordagem de construção

| Opção | Como é | Prós | Contras |
|---|---|---|---|
| **A. Lakeflow Declarative Pipelines + bundle** (recomendada) | Um pipeline declara bronze, silver e gold | Expectations, SCD2 e incremental nativos; idempotência fácil de provar; bonito na demo (grafo) | Menos controle passo a passo; Free Edition permite 1 pipeline ativo por tipo |
| B. Notebooks PySpark + Job | Auto Loader e `MERGE` escritos à mão | Mais didático, depuração célula a célula | Muito mais código; idempotência e SCD2 por nossa conta |

## 5. Dados

**Período:** 24 meses (o mínimo pedido é 12; com 24 dá para comparar ano contra ano).

| Fonte | Volume aproximado | Sujeira proposital |
|---|---|---|
| vendas | 100 mil linhas | duplicados, datas em 3 formatos, quantidade negativa, produto órfão |
| produtos | 200 | linha fora do domínio, preço nulo |
| clientes | 5 mil (com mudanças ao longo do tempo) | duplicados, nulos, UF inválida |
| canais e regiões | poucas dezenas | grafias diferentes |
| metas | mês × região × linha | nulos, duplicados |
| chamados | 8 mil | venda órfã, data anterior à compra, status inválido |

**Gold:** `dim_data`, `dim_produto`, `dim_cliente` (SCD2), `dim_canal`, `dim_regiao`, `fato_vendas`, `fato_metas`, `fato_chamados`.

**gold_ai (o que o Genie enxerga, no máximo 5 objetos):** vendas, atingimento de meta, garantia/assistência e as metric views.

**Métricas (a confirmar no PRD):**

| Métrica | Definição proposta |
|---|---|
| Receita líquida | receita bruta − descontos − devoluções − impostos |
| Ticket médio | receita líquida ÷ nº de pedidos |
| Taxa de acionamento de garantia | unidades vendidas com chamado em garantia ÷ unidades vendidas no período |
| Atingimento de meta | receita líquida ÷ meta |

## 6. Genie Agent

- **Responde:** vendas, metas, canais, regiões, produtos e chamados de garantia.
- **Não responde:** margem e custo, dados pessoais de clientes, previsões, concorrentes, RH.
- Instruções, sinônimos, relacionamentos, SQL expressions, SQL de exemplo e funções para as perguntas críticas.

## 7. Benchmark

### As 15 perguntas

| Categoria | Qtde | Exemplo | Críticas |
|---|---|---|---|
| Simples (contagem, filtro) | 2 | Quantos chamados de garantia foram abertos em 2026? | 0 |
| Agregação e ranking | 3 | Top 5 produtos por receita líquida em 2026 | 2 |
| Temporal (MoM, YoY, acumulado) | 3 | Receita acumulada de 2026 contra 2025 | 2 |
| Joins entre entidades | 3 | Quais linhas têm maior taxa de acionamento de garantia por canal? | 2 |
| Variação de fraseado | 2 | "Faturamento líquido por região" e "quanto cada região vendeu, já descontado?" | 0 |
| Ambígua | 1 | Qual foi o melhor canal? (deve perguntar: por receita, volume ou meta?) | 0 |
| Fora do escopo | 1 | Qual a margem de lucro da linha de refrigeração? (deve recusar) | 1 |

### Rodadas

| Rodada | O que muda |
|---|---|
| R0 baseline | Só as tabelas, **sem comentários nem PK/FK** (schema separado) |
| R1 | + comentários, PK e FK |
| R2 | + camada gold_ai e metric views |
| R3 | + sinônimos, vocabulário e SQL expressions |
| R4 | + SQL de exemplo e funções (trusted assets) |
| R5 | + regras de esclarecimento e recusa |

Cada rodada registra acurácia geral, por categoria, o que mudou e quais perguntas viraram.

### Go-live (proposta)

**≥ 90% no geral (14 de 15) e 100% nas críticas, em 3 execuções seguidas.** Três execuções porque a resposta de um LLM pode variar entre uma vez e outra.

### Regressão

Toda mudança em instrução ou tabela é feita no Git → roda o benchmark completo → só publica se nenhuma pergunta que passava passou a falhar.

## 8. Plano de adoção (resumo)

| Item | Proposta |
|---|---|
| Piloto | 5 pessoas (2 comercial, 2 canal, 1 pós-venda), 4 semanas |
| Sucesso | ≥ 80% das respostas com 👍, ≥ 3 usuários ativos por semana, tempo economizado relatado |
| Treinamento | Guia de 1 página (como perguntar, limites) + sessão de 45 min |
| Feedback | 👎 no Genie → revisão semanal → correção → benchmark → publica |
| Monitoramento | Usuários ativos, perguntas/semana, % validadas, tempo economizado |
| Responsáveis | Dono de negócio (métricas), FDE/AI engineer (agente), engenharia (pipeline) |
| Cadência | Benchmark a cada mudança e uma vez por mês |
| Riscos | Cota da Free Edition, pergunta ambígua respondida com confiança, mudança de schema, dado sintético não representa o real |

## 9. Fases

| # | Fase | Agentes | Pronto quando |
|---|---|---|---|
| 0 | PRD | fde, requisitos | `prd.md` aprovado |
| 1 | Agentes e skills + repositório | fde | Arquivos em `.claude/` |
| 2 | Ambiente | engenheiro | Workspace conectado; metric views testadas |
| 3 | Dados sintéticos | arquiteto, engenheiro | Arquivos no volume, sujeira conferida |
| 4 | Bronze e Silver | engenheiro, governança | Rodar 2x dá a mesma contagem; quarentena preenchida |
| 5 | Gold + governança | arquiteto, governança, analista | 100% das colunas comentadas, PK/FK, metric views |
| 6 | Gabarito | analista, avaliador | 15 perguntas com SQL conferido |
| 7 | Genie + rodadas | ai-engineer, avaliador | R0 a R5 registradas; decisão de go-live |
| 8 | Adoção | aiops | Documento pronto |
| 9 | Apresentação | storyteller | Slides, roteiro de demo ensaiado, plano B com capturas |

O gabarito (fase 6) é escrito **antes** de configurar o Genie, para a prova não ser moldada pelo que o agente consegue fazer.

## 10. O que você precisa fazer

1. Criar a conta no Databricks Free Edition (ou liberar um workspace interno).
2. Autenticar o Databricks CLI na sua máquina quando chegarmos na fase 2.
3. Criar ou conferir o Genie na interface quando eu passar o material pronto.

## 11. Entregáveis

- Pipeline e Genie funcionando no workspace
- Planilha do benchmark (15 perguntas, gabarito, resultado por rodada)
- Documento de usuários e decisões (meia página)
- Plano de adoção
- Apresentação com diagrama de arquitetura (versão visual no padrão da imagem de referência)
