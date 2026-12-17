# Guia do projeto e de como replicá-lo

Passo a passo do que foi feito no `desafio_genie` e funcionou, o que há em `.claude/` e como repetir o processo em outro projeto, com dados de data lake ou de ambiente on-premise.

> Cenário fictício e dados 100% sintéticos. **Testado neste projeto** é o que está nas seções 1 a 4. A ingestão de data lake e on-premise (seção 5) vem da documentação do Databricks e **não foi testada aqui**. O mesmo vale para a seção 6, sobre produção.

## Começando do zero em outra máquina

Se você recebeu só este arquivo, comece aqui. O código, os comandos e os agentes estão no repositório público **https://github.com/Leonardobarony/desafio-genie-databricks**.

> Os comandos de fase e as partes de dados reais (seção 5) e de produção (seção 6) **ainda não foram executados** em um projeto novo. Quem usar primeiro está testando: confira cada plano antes de dar o "ok".

### 1. Instalar

| Ferramenta | Windows (PowerShell) | macOS ou Linux |
|---|---|---|
| Git | [git-scm.com](https://git-scm.com/downloads) | [git-scm.com](https://git-scm.com/downloads) |
| Python 3.10 ou mais novo | [python.org](https://www.python.org/downloads/) | [python.org](https://www.python.org/downloads/) |
| Node.js (para o Context7) | [nodejs.org](https://nodejs.org) | [nodejs.org](https://nodejs.org) |
| Claude Code | `irm https://claude.ai/install.ps1 \| iex` | `curl -fsSL https://claude.ai/install.sh \| bash` |
| Databricks CLI | `winget install Databricks.DatabricksCLI` | `brew tap databricks/tap`, `brew trust databricks/tap`, `brew install databricks` |
| pytest | `pip install pytest` | `pip install pytest` |

Depois, no terminal, os dois complementos do Claude Code:

```bash
claude plugin install superpowers@claude-plugins-official
npx ctx7 setup --claude
```

Referências: [Claude Code](https://code.claude.com/docs/en/overview), [Databricks CLI](https://docs.databricks.com/aws/en/dev-tools/cli/tutorial), [Context7](https://github.com/upstash/context7).

### 2. Ligar ao seu Databricks

1. Você precisa de um workspace com Unity Catalog e um SQL Warehouse. Para estudar, a Free Edition serve.
2. Faça o login e dê um nome ao perfil:

```bash
databricks auth login --host https://<seu-workspace>.cloud.databricks.com --profile <perfil>
databricks warehouses list --profile <perfil>
```

3. Guarde o id do warehouse e informe os dois ao código. No PowerShell:

```powershell
$env:DATABRICKS_PROFILE = "<perfil>"
$env:DATABRICKS_WAREHOUSE_ID = "<id-do-warehouse>"
```

No macOS ou Linux, use `export DATABRICKS_PROFILE=<perfil>` e `export DATABRICKS_WAREHOUSE_ID=<id-do-warehouse>`. Essas variáveis valem só no terminal aberto: abra o Claude Code a partir dele. No `databricks.yml`, troque `profile: DEFAULT` pelo seu perfil.

### 3. Baixar a referência e criar o seu projeto

Na pasta onde você guarda projetos, no PowerShell:

```powershell
git clone https://github.com/Leonardobarony/desafio-genie-databricks.git referencia
New-Item -ItemType Directory meu_projeto/docs
Copy-Item -Recurse referencia/.claude meu_projeto/
Copy-Item -Recurse referencia/docs/replicacao meu_projeto/docs/
cd meu_projeto
git init
claude
```

No macOS ou Linux, troque as três linhas do meio por:

```bash
mkdir -p meu_projeto/docs
cp -r referencia/.claude meu_projeto/
cp -r referencia/docs/replicacao meu_projeto/docs/
```

### 4. Iniciar

Dentro do Claude Code, digite `/fase0-iniciar` e, quando ele pedir o repositório de referência, informe o caminho da pasta `referencia`. Daí em diante, um comando por fase (seção 7).

Na cópia pública, o perfil e o warehouse vêm das variáveis acima (não estão fixos no código) e o `tools/publicar.py` não existe.

## 1. Visão geral

```
 origem ──► landing ──► bronze ──► silver ──► gold ──► gold_ai ──► Genie
            volume      cópia      limpa +    fatos e   views e     perguntas
                        fiel       quarentena dimensões metric views em português
```

| Item | O que foi usado |
|---|---|
| Plataforma | Databricks Free Edition, SQL Warehouse 2X-Small |
| Pipeline | Lakeflow Declarative Pipelines, um só para bronze, silver e gold |
| Publicação | Declarative Automation Bundle (`databricks.yml`, `resources/pipeline.yml`) |
| Máquina local | Windows 11, Python 3.14, pytest, Databricks CLI 1.29.0, Git |
| Assistente | Claude Code com agentes, skills e o plugin superpowers; Context7 para documentação |

**Resultado:** pipeline e gabarito aprovados; Genie de 6 de 13 (baseline) até 15 de 15 em uma execução, mas **go-live NO-GO**, porque o resultado não se repetiu em 3 execuções seguidas.

## 2. Passo a passo que funcionou

Os comandos usam `<perfil>` para o perfil do CLI.

### Fase 0. Pesquisa, planejamento e PRD

1. Pesquisar repositórios de referência e a documentação do Genie (`docs/pesquisa/`).
2. Escrever o planejamento (`docs/planejamento.md`) e aprovar.
3. Escrever o `prd.md` como fonte da verdade: dados, sujeira, métricas, as 15 perguntas, go-live, agentes e fases.
4. Testar o login no Databricks.
5. Escrever o plano de implementação (`docs/superpowers/plans/`), com critério de pronto por tarefa.
6. Confirmar com o usuário o que o PRD não fixava: canceladas fora de todas as métricas; região é a do cliente na data da venda; domínios de status.

### Fase 1. Time e repositório

1. Criar um teste que exige os 10 agentes e as 10 skills (`tests/test_fase1.py`).
2. Criar as skills, depois os agentes; cada agente carrega uma skill.
3. `git init` e commit inicial.

### Fase 2. Ambiente

1. `databricks current-user me -p <perfil>`. Se expirar: `databricks auth login --host <url> --profile <perfil>`.
2. Criar `tools/sql.py`, que roda arquivos `.sql` no warehouse pela API, troca `${catalogo}` e, com `--validar`, falha se alguma consulta trouxer linhas.
3. `python tools/sql.py src/00_setup/setup.sql`: catálogo, 6 schemas e o volume `landing.arquivos`.
4. Testar uma metric view sobre `samples.nyctaxi.trips` antes de depender dela.
5. `databricks bundle validate -p <perfil>`.

### Fase 3. Dados sintéticos

1. Testes primeiro: semente fixa, volumes, taxas de sujeira, histórias da demo.
2. `python src/01_geracao/gerador.py --saida data` (semente 42, 24 meses, dois lotes).
3. `databricks fs cp -r data/lote_1 dbfs:/Volumes/<catalogo>/landing/arquivos/ -p <perfil>`. O lote 2 só sobe na fase 4.

Sujeira que invalida cadastro entra em **linhas extras**: um erro não derruba dado bom em cascata e a contagem fica exata.

### Fase 4. Bronze e silver

1. Bronze com Auto Loader, tudo em texto, com `_arquivo_origem` e `_data_carga`.
2. Regras em `src/03_silver/regras.py`, sem Spark, testadas localmente.
3. Silver: padronizar, validar e **só então** deduplicar. Inválidos vão para `quarentena_<entidade>` com o motivo.
4. Histórico de clientes com `AUTO CDC` (SCD2).
5. `databricks bundle deploy -p <perfil>` e `databricks bundle run electrolux_medalhao -p <perfil>`.
6. `python tools/sql.py tests/validacao/silver.sql --validar`.
7. Idempotência: guardar `contagens.sql`, rodar o pipeline de novo e comparar.
8. Incremental: subir o `lote_2`, rodar e conferir que a bronze cresce exatamente o tamanho do lote.

Evidência: vendas com 100.415 linhas na bronze = 97.000 válidas + 1.475 em quarentena + 1.940 duplicatas; pipeline completo em 2 min 12 s.

### Fase 5. Gold, gold_ai e governança

1. Gold com 5 dimensões e 3 fatos, PK e FK declaradas no `schema` do pipeline.
2. Comentários centralizados em `src/05_governanca/dicionario.py`. Comentário via metadado do DataFrame é ignorado em materialized view.
3. `python tools/sql.py src/05_governanca/gold_ai.sql` e depois `tags.sql`.
4. Metric views unindo fatos de grãos diferentes, para calcular atingimento e taxa de garantia sem duplicar valores.
5. Toda medida com `display_name`, `format` (BRL) e `synonyms` (1 a 10, sem repetir).
6. Validar com `gold.sql` e `comentarios.sql`.

### Fase 6. Gabarito (antes do Genie)

1. 13 SQLs em `benchmark/gabarito/`, datas fixas; critérios escritos para as perguntas 14 e 15.
2. `python tools/gabarito.py`.
3. Outro agente recalcula a partir da silver, sem ver os SQLs: 13 de 13 iguais.
4. A pergunta 11 tinha três respostas defensáveis e foi reescrita, com aprovação.

### Fase 7. Genie e rodadas

1. `python tools/baseline.py`: cópia da gold **sem** comentários, PK, FK nem tags. O `create table as select` herda comentários, e o script os remove.
2. `python tools/genie.py criar-r0`, depois `rodar <space>` e `exportar <space> <run> R0`.
3. Uma mudança por rodada: `tabelas <space> gold` (R1), `gold-ai <space>` (R2 e R3), `expressoes <space>` (R3), `instrucoes <space>` (R4 e R5).
4. Na R2 as metric views foram aplicadas sem sinônimos (`python tools/gold_ai.py --sem-sinonimos`) e reaplicadas completas na R3.
5. Três execuções da versão final e decisão escrita.

| Rodada | O que entrou | Corretas |
|---|---|---|
| R0 | tabelas sem metadado | 6 de 13 |
| R1 | comentários, PK, FK, tags | 6 de 13 |
| R2 | `gold_ai` e metric views | 7 de 13 |
| R3 | sinônimos e SQL expressions | 7 de 13 |
| R4 | instruções e SQL de exemplo | 10 de 13 |
| R5 | esclarecimento, recusa, períodos | 13 de 15 |
| F1, F2, F3 | versão final, 3 execuções | 13, 13, 15 de 15 |
| G1, G2 | view de ano anterior | 13 de 15, 10 de 13 |

### Fase 8. Adoção

`docs/adocao/plano.md` e `guia_usuario.md`: piloto de 5 pessoas por 4 semanas, triagem semanal, regressão a cada mudança. O plano declara que o piloto só começa depois de um GO.

### Fase 9. Apresentação

Diagrama (`apresentacao/arquitetura.svg`), slides em HTML com linguagem simples e prints do Genie, roteiro e capturas de plano B (fora do Git, porque mostram URL e usuário). O ensaio cronometrado foi dispensado.

### Extra. Publicação anonimizada

`python tools/publicar.py` gera uma cópia sem histórico, troca identificadores por placeholders e falha se sobrar algum. Não publica nada sozinho.

### O que aprendemos

| Lição | Consequência para o próximo projeto |
|---|---|
| Só metadado não subiu a nota, mas fez o Genie filtrar canceladas | Continua valendo a pena |
| O ganho grande veio de instruções e SQL de exemplo | Invista neles depois das métricas |
| Um exemplo a mais piorou o resultado (R5b) | Uma mudança por vez, sempre com regressão |
| A mesma versão deu 13, 13 e 15 | Uma execução não mede um agente |
| Corrigir a Q7 quebrou a Q6 | Criar perguntas novas, não vistas nos ajustes |
| Valores certos reprovados por tipo de coluna (Q8) | Ler o motivo do erro antes de corrigir |
| Comparação entre anos é difícil para o Genie | Entregar os dois períodos prontos em uma view |
| Detalhe da rodada some em uma semana | Exportar no mesmo dia |
| Estourar a cota desliga a computação pelo dia | Testar local e ter plano B |

## 3. A pasta `.claude/`

```
.claude/
├── orquestracao.md      regras comuns das fases
├── agents/   (10)       quem faz
├── skills/   (11)       como fazer
└── commands/ (14)       quando fazer
```

Agentes e skills ajudam a **construir**; nada disso roda dentro do Databricks.

### Agentes e suas skills

| Agente | Skill | Faz | Pronto quando |
|---|---|---|---|
| `fde` | `conduzir-caso` | decide o próximo passo, registra decisões | o estado é claro para quem não viu a conversa |
| `requisitos-projeto` | `discovery-negocio` | personas, escopo, glossário | cada pergunta tem persona, decisão e dado |
| `arquiteto-dados` | `modelagem-medalhao` | grão, chaves, contratos, diagrama | nenhum join duplica valores |
| `engenheiro-dados` | `pipeline-lakeflow` | dados, pipeline, idempotência | aceites passam com saída mostrada |
| `governanca-qualidade` | `metadados-unity-catalog` | comentários, PK/FK, tags, baseline | zero coluna sem comentário |
| `analista-dataviz` | `metricas-e-gabarito` | métricas, metric views, gabarito | conferido por quem não escreveu |
| `ai-engineer` | `genie-agent` | configura o Genie | workspace igual ao repositório |
| `avaliador-benchmark` | `benchmark-genie` | mede e decide go-live | decisão se sustenta nos arquivos |
| `aiops-agentops` | `adocao-e-operacao` | piloto e operação | cada meta tem medida |
| `storyteller` | `apresentacao-executiva` | slides, roteiro, plano B | demo funciona com as capturas |

A 11ª skill é `commit` (Conventional Commits), de apoio. Três regras sustentam o time: **quem constrói não avalia**; **o gabarito existe antes do Genie**; **métrica, pergunta e go-live só mudam com aprovação do usuário**.

Cada agente é um `.md` com frontmatter (`name`, `description`, `skills`) e as seções Quando usar, Entradas, Passos, Entrega e Pronto quando. As skills têm as mesmas seções. A `description` não pode conter `: ` sem aspas, porque quebra o YAML.

### Comandos

| Comando | Para que |
|---|---|
| `/fases` | ver onde está e o próximo passo |
| `/fase0-iniciar` a `/fase10-producao` | iniciar cada fase |
| `/pausar` | gravar o ponto de parada em `docs/ponto_de_parada.md` |
| `/retomar` | voltar ao ponto gravado, só leitura |

`/pausar` e `/retomar` foram usados neste projeto. Os comandos de fase e o `orquestracao.md` foram escritos junto com este guia e **ainda não foram exercitados em um projeto novo**.

## 4. O resto do projeto

| Caminho | O que tem | Ao replicar |
|---|---|---|
| `CLAUDE.md` | regras, ambiente, decisões, "Onde paramos" | reescrever, mantendo a estrutura |
| `prd.md` | fonte da verdade | reescrever na fase 0 |
| `tools/sql.py` | SQL no warehouse com validação | copiar; trocar perfil e warehouse |
| `tools/gabarito.py` | respostas do gabarito | copiar; trocar o catálogo |
| `tools/genie.py` | cria, configura, roda e exporta o Genie | adaptar tabelas, título e catálogo |
| `tools/baseline.py`, `gold_ai.py` | baseline e aplicação sem sinônimos | copiar e adaptar |
| `tools/publicar.py` | cópia anonimizada | revisar a lista de padrões |
| `databricks.yml`, `resources/` | bundle e pipeline | trocar nomes, perfil e catálogo |
| `src/02_bronze` a `04_gold` | pipeline | o padrão se mantém, as entidades mudam |
| `src/05_governanca` | dicionário, `gold_ai`, tags, baseline | reescrever o conteúdo |
| `tests/` | pytest local e SQL que volta vazio quando passa | manter a convenção |
| `genie/` | instruções, exemplos, expressions | escrever do zero a partir dos erros |
| `benchmark/` | perguntas, gabarito, rodadas, decisão | manter a estrutura |

`data/`, `imagens/`, `apresentacao/marca/` e as capturas do plano B ficam fora do Git.

## 5. Replicar com dados reais

O desenho das camadas se mantém, mas a ingestão muda e o projeto ganha exigências que o estudo não tinha: ambientes, segurança, agendamento, monitoramento e um portão de produção (seção 6).

### Qual caminho usar

| Situação | Caminho | Exige |
|---|---|---|
| Arquivos já em S3, ADLS ou GCS | external location + Auto Loader | storage credential e `READ FILES` |
| Banco on-premise, carga incremental contínua | Lakeflow Connect com CDC (SQL Server, MySQL, PostgreSQL) | gateway em compute clássico com rota até o banco |
| Banco sem CDC, com coluna de data de alteração | Lakeflow Connect por consulta | conexão e coluna de cursor |
| Prova de conceito, sem copiar dados | Lakehouse Federation | rota de rede entre o compute e o banco |
| Sem rota de rede do Databricks até o ambiente | exportar arquivos on-premise e enviar ao volume | agendador local e credencial do CLI |

Referências: [conectores de banco](https://docs.databricks.com/aws/en/ingestion/lakeflow-connect/cdc-overview.md), [conectores por consulta](https://docs.databricks.com/aws/en/ingestion/lakeflow-connect/query-based-overview.md), [federação](https://docs.databricks.com/aws/en/query-federation/database-federation), [rede da federação](https://docs.databricks.com/aws/en/query-federation/networking), [Auto Loader](https://docs.databricks.com/aws/en/ingestion/cloud-object-storage/auto-loader/unity-catalog). Consultadas em 17/12/2026; confirme disponibilidade no seu workspace e nuvem.

### Data lake

O `bronze.py` atual lê `/Volumes/<catalogo>/landing/arquivos/<entidade>/`. Troque pelo caminho da external location (`s3://`, `abfss://` ou `gs://`) e ajuste `FORMATOS`. Peça acesso somente de leitura. Se o lake já tem tabelas Delta governadas, não recopie: comece da silver.

### On-premise

- O compute do Databricks fica na nuvem: precisa de VPN, conexão dedicada ou peering até o banco.
- O gateway de CDC roda continuamente e gera custo mesmo sem carga.
- Peça um usuário somente leitura e guarde a senha em secret scope ou na conexão do Unity Catalog.
- Sem rede liberada, o caminho de arquivos é o mais próximo do que foi testado aqui: `databricks fs cp` para o volume e Auto Loader.
- A Free Edition foi usada só com arquivos enviados ao volume. Para fonte real, conte com um workspace pago.

### O que muda por serem dados reais

| Tema | Sintético | Real |
|---|---|---|
| Dado pessoal (LGPD) | não existe | classificar antes de ingerir; mascarar ou não trazer; `gold_ai` sem dado pessoal |
| Sujeira | planejada | descoberta perfilando a bronze |
| Gabarito | dois caminhos próprios | além disso, bater com relatório oficial |
| Datas | período fechado | congelar uma data de corte para o benchmark não mudar de resposta |
| Métricas | definidas por nós | assinadas pelo dono de negócio |
| Ambiente | um target `dev` | `dev` e `prod` no bundle |

## 6. Do estudo para a produção

Para um workspace pago. Nada desta seção foi testado neste projeto.

### 6.1 Ambientes dev e prod (fases 0 e 2)

- Dois targets no bundle, com catálogos separados pela variável `catalogo`.
- Produção com `mode: production` e `run_as` de um **service principal**, para não depender do usuário de uma pessoa.

```yaml
targets:
  dev:
    mode: development
    default: true
    variables:
      catalogo: <catalogo_dev>
  prod:
    mode: production
    variables:
      catalogo: <catalogo_prod>
    run_as:
      service_principal_name: <application-id>
```

Perfil e warehouse, hoje fixos em `tools/sql.py` e `tools/genie.py`, viram variáveis de ambiente. CI/CD (testes e deploy automáticos) entra conforme a ferramenta da empresa.

Referências: [run_as](https://docs.databricks.com/aws/en/dev-tools/bundles/run-as), [modos de deploy](https://docs.databricks.com/aws/en/dev-tools/bundles/deployment-modes).

### 6.2 Segurança e LGPD (fases 0 e 5)

- Matriz de acesso: que grupo lê cada schema e quem usa o Genie. Conceder a grupos, não a pessoas.
- Filtro por linha e máscara de coluna no Unity Catalog: valem **por usuário** também no Genie, como quer que o space seja compartilhado.
- Segredos em secret scope; dado pessoal classificado antes da ingestão.
- Testar com um usuário de cada grupo, não só com o administrador.

Referências: [compartilhar o Genie](https://docs.databricks.com/aws/en/genie-agents/set-up), [filtros e máscaras](https://docs.databricks.com/aws/en/data-governance/unity-catalog/filters-and-masks/index.md).

### 6.3 Carga agendada (fase 4)

A orquestração da seção 7 é do **seu trabalho**. A dos **dados** é um Lakeflow Job que dispara o pipeline e avisa quando falha:

```yaml
resources:
  jobs:
    carga_diaria:
      name: carga_diaria
      trigger:
        periodic:
          interval: 1
          unit: DAYS
      email_notifications:
        on_failure:
          - <email-do-responsavel>
      tasks:
        - task_key: atualizar_pipeline
          pipeline_task:
            pipeline_id: ${resources.pipelines.<nome_do_pipeline>.id}
```

Rode as validações SQL depois da carga e defina o que fazer quando falhar. Em `development`, os agendamentos ficam pausados.

### 6.4 Monitoramento (fase 8)

- **Uso e feedback do Genie:** tabela `system.access.audit`. Exige acesso às system tables.
- **Custo:** tags e política de uso serverless, lidas em `system.billing.usage`.

```sql
SELECT user_identity.email, request_params.space_id, request_params.feedback_rating, event_time
FROM system.access.audit
WHERE service_name = 'aibiGenie'
  AND action_name = 'updateConversationMessageFeedback'
  AND event_date >= current_date() - INTERVAL 30 DAYS;
```

Referência: [monitorar o Genie](https://docs.databricks.com/aws/en/genie-agents/audits-alerts).

### 6.5 Benchmark com dado vivo (fases 6 e 7)

- Congelar um recorte com data de corte; sem isso a resposta certa muda a cada carga.
- Separar perguntas **reservadas**, não vistas durante os ajustes, e medir com elas antes do GO.
- O dono de negócio valida o gabarito contra um relatório oficial.
- Medir de novo no ambiente de produção: o GO em dev não vale para outro space, catálogo ou dado.

### 6.6 Portão de produção (fase 10)

| Item | Pronto quando |
|---|---|
| GO registrado | benchmark aprovado no ambiente de produção |
| Responsáveis | dono de negócio, agente e pipeline nomeados |
| Acesso | testado com um usuário de cada grupo |
| Carga | job agendado e aviso de falha testado |
| Volta atrás | versão anterior do bundle e do space identificada, com o passo a passo |
| Falha de carga | usuários sabem quem avisar e até quando o dado está atualizado |
| Custo | tags aplicadas e limite acompanhado |

## 7. Orquestração

```
fase0 ─► fase1 ─► fase2 ─► fase3 ─► fase4 ─► fase5 ─► fase6 ─► fase7 ─► fase8 ─► fase9     fase10
  PRD     time    ambiente  dados    limpeza  modelo   gabarito  Genie    adoção   slides    produção
   ▲ cada seta é uma aprovação sua                        ▲ erro volta para a fase que causou
```

Cada comando faz o mesmo ciclo: confere a fase anterior, mostra o plano e **espera seu ok**, executa, prova com a saída dos testes e **para**. O detalhe está em [`.claude/orquestracao.md`](../../.claude/orquestracao.md).

A fase 10 vale para projeto real: exige a fase 8 aprovada e um GO, e não depende da apresentação.

Voltas permitidas na fase 7: erro por falta de comentário ou medida volta à fase 5; dado errado volta à 4; pergunta ambígua volta à 6, com sua aprovação.

## 8. Começar um projeto novo

Em uma máquina que ainda não tem nada instalado, siga antes "Começando do zero em outra máquina", no topo deste guia.

1. Crie a pasta e copie `.claude/` e `docs/replicacao/`. O código (`tools/`, `src/`, `tests/`, `resources/`) fica neste repositório, que serve de referência: cada fase copia o que precisa.
2. Abra o Claude Code nela, digite `/fase0-iniciar` e informe o caminho deste repositório quando ele perguntar.
3. Aprove o PRD e o plano; depois `/fase1-time`, que troca o que é específico da Electrolux.
4. Siga um comando por vez. Use `/fases` para se localizar, `/pausar` ao sair e `/retomar` ao voltar.

Os comandos esperam o plugin superpowers (brainstorming e writing-plans) e o Context7. Sem eles, peça os mesmos passos em texto.
