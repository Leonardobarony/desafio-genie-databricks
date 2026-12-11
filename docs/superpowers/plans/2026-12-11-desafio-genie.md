# desafio_genie — Plano de Implementação

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Entregar pipeline medalhão, Genie Agent comercial/pós-venda da Electrolux, benchmark com decisão de go-live, plano de adoção e apresentação.

**Architecture:** Gerador Python local (só biblioteca padrão) grava CSV/JSON em um Volume; um único pipeline Lakeflow Declarative, publicado por bundle, constrói bronze, silver e gold; `gold_ai` expõe 6 objetos ao Genie. Validações são consultas SQL executadas pela máquina local contra o SQL Warehouse.

**Tech Stack:** Databricks Free Edition, Lakeflow Declarative Pipelines (`pyspark.pipelines`), Declarative Automation Bundles, Unity Catalog, Genie Agents, Python 3.14, pytest, Databricks CLI 1.29.0.

**Spec:** `prd.md` (aprovado em 11/12/2026)

## Global Constraints

- Idioma de documentos, comentários de tabela e nomes de negócio: português. Identificadores em `snake_case`.
- Perfil do CLI: `<perfil-do-cli>`. Warehouse: `<id-do-warehouse>`.
- Catálogo parametrizado: padrão `electrolux`, alternativa `workspace`. Nunca fixo no código.
- Schemas: `landing`, `bronze`, `silver`, `gold`, `gold_ai`, `baseline`.
- Um único pipeline para bronze, silver e gold.
- Período dos dados: 01/12/2024 a 30/11/2026. Semente fixa: `42`.
- "2026" = janeiro a novembro de 2026.
- Receita líquida = bruta − descontos − devoluções − impostos, excluindo canceladas. Ticket médio = receita líquida ÷ pedidos distintos. Garantia = chamado aberto até 12 meses após a venda. Taxa de acionamento = chamados em garantia das vendas do período ÷ unidades vendidas no período. Atingimento = receita líquida ÷ meta (mesmo mês, região, linha).
- Go-live: ≥ 14 de 15 e 100% nas críticas (3, 4, 6, 7, 9, 10, 15), em 3 execuções seguidas.
- Mudança em métricas, nas 15 perguntas ou no go-live exige aprovação do usuário.
- Estourar a cota desliga a computação pelo resto do dia: testar localmente antes de rodar no workspace.

## Interpretações confirmadas pelo usuário (11/12/2026)

O PRD não fixa estes pontos.

1. Vendas canceladas também ficam fora de unidades, pedidos e do denominador da taxa de garantia.
2. A região de uma venda é a da UF do cliente **na data da venda** (versão SCD2).
3. Status válidos: venda `concluida`, `cancelada`; chamado `aberto`, `em_andamento`, `fechado`.

## Review Focus

1. Produto sem nenhuma venda continua existindo: `gold_ai.produtos` tem as mesmas linhas de `dim_produto` (pergunta 2). Teste na Task 8.
2. Cadastro em quarentena não pode arrastar vendas boas para a quarentena: sujeira que invalida cliente ou produto só entra em linhas extras (alteração de cliente, produto que ninguém comprou). Teste na Task 5.
3. Mês, região e linha com meta e sem venda deve aparecer com realizado 0, não sumir. Teste na Task 8.
4. Venda com mais de um chamado não pode duplicar receita nem unidades no join. Teste na Task 8.
5. Data ambígua ou impossível (`31/02/2026`, texto vazio) vai para a quarentena, sem derrubar o pipeline. Teste na Task 7.

## Estrutura de arquivos

| Caminho | Responsabilidade |
|---|---|
| `.claude/agents/*.md`, `.claude/skills/*/SKILL.md` | Time de agentes (PRD §10) |
| `databricks.yml`, `resources/pipeline.yml` | Bundle e pipeline |
| `src/00_setup/setup.sql` | Catálogo, schemas, volume |
| `src/01_geracao/gerador.py` | Dados sintéticos e sujeira |
| `src/02_bronze/bronze.py` | Auto Loader |
| `src/03_silver/{regras,silver,clientes_scd2}.py` | Regras, limpeza, quarentena, SCD2 |
| `src/04_gold/{dimensoes,fatos}.py` | Modelo dimensional |
| `src/05_governanca/{dicionario.py,gold_ai.sql,tags.sql,baseline.sql}` | Comentários, camada de IA, tags, baseline |
| `tools/sql.py` | Executa SQL no warehouse a partir da máquina local |
| `tests/` | pytest local (`test_*.py`) e validações remotas (`validacao/*.sql`) |
| `genie/`, `benchmark/`, `docs/adocao/`, `apresentacao/` | Entregáveis das fases 6 a 9 |

Convenção das validações remotas: cada consulta em `tests/validacao/*.sql` **retorna zero linhas quando passa**.

---

## Fase 1 — Agentes, skills e repositório

### Task 1: Repositório e teste de estrutura

**Files:** Create: `.gitignore`, `tests/test_fase1.py`

**Interfaces:** Produces: o mapa agente → skill do PRD §10 (constante `TIME` no teste).

- [x] **Step 1:** `git init -b main`; `.gitignore` com `data/`, `__pycache__/`, `.pytest_cache/`, `.databricks/`, `.env`, `.claude/settings.local.json`.
- [x] **Step 2:** Escrever `tests/test_fase1.py`: exatamente 10 agentes e 10 skills; frontmatter com `name` igual ao arquivo/pasta e `description` preenchida; cada agente lista a sua skill em `skills`; cada arquivo tem as seções `Quando usar`, `Entradas`, `Passos`, `Entrega`, `Pronto quando`.
- [x] **Step 3:** `python -m pytest tests/test_fase1.py -q` → FAIL (nenhum agente existe).

### Task 2: As 10 skills

**Files:** Create: `.claude/skills/<skill>/SKILL.md` para `conduzir-caso`, `discovery-negocio`, `modelagem-medalhao`, `pipeline-lakeflow`, `metadados-unity-catalog`, `metricas-e-gabarito`, `genie-agent`, `benchmark-genie`, `adocao-e-operacao`, `apresentacao-executiva`

**Interfaces:** Produces: o procedimento de cada papel, com caminhos de arquivo iguais aos da tabela "Estrutura de arquivos".

- [x] **Step 1:** Escrever as 10 skills com as 5 seções, citando os valores do PRD que o papel precisa.
- [x] **Step 2:** `python -m pytest tests/test_fase1.py -q -k skill` → PASS.

### Task 3: Os 10 agentes

**Files:** Create: `.claude/agents/<agente>.md` (10). Modify: `CLAUDE.md` (seção "Onde paramos").

**Interfaces:** Consumes: nomes das skills da Task 2, no campo `skills` do frontmatter.

- [x] **Step 1:** Escrever os 10 agentes com as 5 seções; a skill carrega o detalhe, o agente carrega papel, limites e passagem de bastão.
- [x] **Step 2:** `python -m pytest tests/test_fase1.py -q` → todos PASS.
- [x] **Step 3:** Atualizar `CLAUDE.md`.
- [x] **Step 4:** Commit `chore: agentes, skills e estrutura inicial`.

## Fase 2 — Ambiente

### Task 4: Conexão, bundle, catálogo e teste de metric view

**Files:** Create: `tools/sql.py`, `databricks.yml`, `resources/pipeline.yml`, `src/00_setup/setup.sql`, `docs/decisoes.md`

**Interfaces:** Produces:
- `tools/sql.py`: `executar(sql: str) -> list[dict]` (API `/api/2.0/sql/statements` via `databricks api post`, espera estado final, levanta `RuntimeError` com a mensagem do servidor). CLI: `python tools/sql.py arquivo.sql --catalogo X`, troca `${catalogo}` e separa comandos por `;`. Com `--validar`, sai com código 1 se alguma consulta retornar linhas.
- Bundle com variável `catalogo` e target `dev`.

- [x] **Step 1:** `databricks current-user me -p <perfil-do-cli>` → retorna o usuário.
- [x] **Step 2:** Implementar `tools/sql.py`; verificar com `select 1`.
- [x] **Step 3:** Rodar `setup.sql` (`CREATE ... IF NOT EXISTS` para catálogo, 6 schemas e volume `landing.arquivos`). Se `CREATE CATALOG` falhar, usar `workspace`.
- [x] **Step 4:** Criar uma metric view descartável sobre `samples.nyctaxi.trips`, consultar com `MEASURE()`, apagar. Consultar a documentação atual (Context7) antes de escrever o YAML.
- [x] **Step 5:** Registrar em `docs/decisoes.md` o catálogo usado e se metric views funcionam (se não, views SQL documentadas, PRD §6).
- [x] **Step 6:** `databricks bundle validate -p <perfil-do-cli>` → OK. Commit.

## Fase 3 — Dados sintéticos

### Task 5: Gerador

**Files:** Create: `src/01_geracao/gerador.py`, `tests/test_gerador.py`

**Interfaces:** Produces:
- `gerar(semente: int = 42) -> Dados`; `Dados.lotes: dict[str, dict[str, list[dict]]]` com chaves `lote_1` (até 31/10/2026) e `lote_2` (novembro/2026); `Dados.sujeira: dict[tuple[str, str], int]` = (entidade, problema) → quantidade injetada.
- `gravar(dados: Dados, pasta: Path) -> None`: `<pasta>/<lote>/<entidade>/<entidade>_<lote>.{csv,json}` (JSON Lines) e `<pasta>/sujeira.json`.
- Entidades e colunas exatamente como no PRD §5.

- [x] **Step 1:** Testes: mesma semente → saída idêntica; volumes (vendas 95–105 mil, 200 produtos válidos, ~5 mil clientes, ~20 canais, 27 UFs, ~8 mil chamados); datas dentro do período; `lote_2` só tem novembro/2026 em vendas; cada linha da tabela de sujeira do PRD tem contagem > 0 e taxa dentro de ±50% da nominal.
- [x] **Step 2:** Testes do Review Focus 2: todo cliente tem uma versão válida com `atualizado_em <= 2024-11-30`; nenhuma venda limpa referencia produto ou cliente sem versão válida.
- [x] **Step 3:** Testes das histórias da demo (calculadas sobre linhas limpas): novembro acima da média mensal (sazonalidade); e-commerce próprio com o maior crescimento 2026 × 2025; exatamente uma região abaixo de 100% da meta no 3º tri de 2026 por margem clara (< 90%) enquanto ao menos três ficam acima; uma linha com taxa de garantia ≥ 1,5× a segunda.
- [x] **Step 4:** `python -m pytest tests/test_gerador.py -q` → FAIL.
- [x] **Step 5:** Implementar com `random.Random(semente)`, sem dependências externas.
- [x] **Step 6:** pytest → PASS. Commit.

### Task 6: Carga do lote 1 no Volume

- [x] **Step 1:** `python src/01_geracao/gerador.py --saida data`.
- [x] **Step 2:** `databricks fs cp -r data/lote_1 dbfs:/Volumes/<catalogo>/landing/arquivos/ -p <perfil-do-cli>`, mantendo uma subpasta por entidade. O lote 2 só sobe na Task 7.
- [x] **Step 3:** `databricks fs ls` mostra as 7 entidades.

## Fase 4 — Bronze e Silver

### Task 7: Pipeline bronze e silver

**Files:** Create: `src/02_bronze/bronze.py`, `src/03_silver/regras.py`, `src/03_silver/silver.py`, `src/03_silver/clientes_scd2.py`, `tests/test_regras.py`, `tests/validacao/silver.sql`

**Interfaces:** Produces:
- `bronze.<entidade>`: streaming tables, tudo string, mais `_arquivo_origem`, `_data_carga`.
- `regras.REGRAS: dict[str, dict[str, str]]` = entidade → {nome_da_expectation: expressão SQL}.
- `silver.<entidade>`, `silver.quarentena_<entidade>` (colunas originais + `motivo_quarentena`, `_arquivo_origem`), `silver.clientes_historico` (AUTO CDC SCD2, chave `id_cliente`, sequência `atualizado_em`).
- `silver.reconciliacao(entidade, linhas_bronze, linhas_validas, linhas_quarentena, duplicatas_removidas)`.
- Ordem: padronizar → validar (inválidas vão para quarentena) → deduplicar as válidas. Chave de duplicata de clientes: (`id_cliente`, `atualizado_em`).

- [x] **Step 1:** Consultar a documentação atual de `pyspark.pipelines` (Context7).
- [x] **Step 2:** `tests/test_regras.py`: toda linha da tabela de sujeira do PRD que leva à quarentena tem uma regra nomeada em `REGRAS`.
- [x] **Step 3:** `silver.sql`: (a) reconciliação que não fecha; (b) entidade/motivo esperado sem registro em quarentena; (c) chave duplicada em silver; (d) quarentena sem motivo ou arquivo; (e) Review Focus 5: data nula em tabela válida.
- [x] **Step 4:** Implementar. Datas com `try_to_date` nos formatos ISO, `dd/MM/yyyy`, `yyyyMMdd`.
- [x] **Step 5:** `databricks bundle deploy` e `bundle run`; `python tools/sql.py tests/validacao/silver.sql --validar` → PASS.
- [x] **Step 6:** Idempotência (aceite 1): salvar contagens e somas, rodar de novo, comparar → iguais.
- [x] **Step 7:** Incremental (aceite 2): subir `lote_2`, rodar, bronze cresce exatamente o número de linhas do lote 2.
- [x] **Step 8:** Commit.

## Fase 5 — Gold, gold_ai e governança

### Task 8: Gold, gold_ai, comentários, PK/FK e tags

**Files:** Create: `src/04_gold/dimensoes.py`, `src/04_gold/fatos.py`, `src/05_governanca/{dicionario.py,gold_ai.sql,tags.sql}`, `tests/validacao/{gold.sql,comentarios.sql}`

**Interfaces:** Produces:
- 8 tabelas gold do PRD §6, PK e FK declaradas no `schema` da definição do pipeline. `dim_cliente` com chave substituta `sk_cliente`.
- `dicionario.COMENTARIOS: dict[str, dict[str, str]]` = tabela → {coluna: comentário}; usado nas definições de silver e gold (comentário aplicado por `ALTER` em tabela de pipeline pode ser sobrescrito).
- `gold_ai.vendas`, `gold_ai.metas_realizado`, `gold_ai.assistencia_tecnica`, `gold_ai.mv_comercial`, `gold_ai.mv_pos_venda`, `gold_ai.produtos`.

- [x] **Step 1:** `gold.sql`: PK repetida; FK sem correspondência; venda sem versão de cliente; receita total de `gold_ai.vendas` ≠ `fato_vendas` (Review Focus 4); linhas de `metas_realizado` ≠ linhas de `fato_metas`, ou realizado nulo (Review Focus 3); linhas de `gold_ai.produtos` ≠ linhas de `dim_produto` (Review Focus 1); medida da metric view ≠ cálculo direto na gold.
- [x] **Step 2:** `comentarios.sql`: tabelas e colunas de `silver`, `gold`, `gold_ai` sem comentário em `information_schema` (aceite 5).
- [x] **Step 3:** Implementar, rodar o pipeline, aplicar `gold_ai.sql` e `tags.sql` (camada, domínio, sensibilidade).
- [x] **Step 4:** As duas validações → PASS. Commit.

## Fase 6 — Gabarito

### Task 9: 13 SQLs e 2 critérios

**Files:** Create: `benchmark/gabarito/q01.sql` … `q13.sql`, `benchmark/criterios_q14_q15.md`, `benchmark/perguntas.csv`, `docs/usuarios_e_decisoes.md`

**Interfaces:** Produces: `perguntas.csv` com `numero,categoria,critica,pergunta,esperado`, texto idêntico ao PRD §8.

- [x] **Step 1:** Confirmar com o usuário as "Interpretações assumidas".
- [x] **Step 2:** Escrever os SQLs sobre `gold`; executar os 13; cada um retorna o formato da coluna "Esperado". Q12 = Q3 e Q13 = Q10 no resultado.
- [x] **Step 3:** Revisão independente: agente `avaliador-benchmark`, sem ler os SQLs, recalcula as 13 respostas por outro caminho (`silver`) e compara.
- [x] **Step 4:** Escrever critérios Good/Bad de Q14 e Q15 e a meia página de usuários e decisões. Commit.

## Fase 7 — Genie e rodadas

### Task 10: Baseline e R0

**Files:** Create: `src/05_governanca/baseline.sql`, `tests/validacao/baseline.sql`, `benchmark/resultados.csv`

**Interfaces:** Produces: `resultados.csv` com `rodada,execucao,numero,sql_genie,resultado,causa_erro,correcao` (junta com `perguntas.csv` e `gabarito/` pelo número).

- [x] **Step 1:** `baseline.sql` copia a gold para `baseline`. Validação: zero comentários e zero constraints nesse schema.
- [x] **Step 2:** Criar o Genie "Assistente Comercial Electrolux" só com as tabelas de `baseline` (por API se disponível; senão, o usuário cria com o passo a passo). Cadastrar as 15 perguntas.
- [x] **Step 3:** Rodar R0 em modo Chat, revisar Q14/Q15 à mão, exportar **no mesmo dia** para `benchmark/rodadas/R0/`.

### Task 11: R1 a R5 e go-live

**Files:** Create: `genie/{instrucoes.md,sinonimos.md,sql_expressions.sql,sql_exemplo.sql,funcoes.sql}`, `tests/test_sem_cola.py`, `benchmark/decisao_go_live.md`

- [x] **Step 1:** `test_sem_cola.py`: nenhum SQL ou pergunta de exemplo em `genie/` coincide com pergunta do benchmark ou SQL do gabarito (comparação sem caixa, espaços e pontuação).
- [x] **Step 2:** Na R2, aplicar as metric views sem `synonyms` e reaplicar `gold_ai.sql` completo (e `tags.sql`) na R3. Uma rodada por vez, só com o que o PRD §8 prevê para ela; exportar, classificar a causa de cada erro e anotar o que virou.
- [x] **Step 3:** 3 execuções seguidas da versão final; escrever a decisão. Se não passar, reportar com o plano para passar.

## Fase 8 — Adoção

### Task 12: Plano e guia

**Files:** Create: `docs/adocao/plano.md`, `docs/adocao/guia_usuario.md`

- [x] **Step 1:** Plano com todas as linhas da tabela do PRD §9 e o fluxo de regressão do §8.
- [x] **Step 2:** Guia de 1 página: como perguntar, 5 exemplos (fora do benchmark), limites. Commit.

## Fase 9 — Apresentação

### Task 13: Slides, roteiro e plano B

**Files:** Create: `apresentacao/slides.*`, `apresentacao/roteiro.md`, `apresentacao/arquitetura.*`, `apresentacao/plano_b/`

- [x] **Step 1:** Diagrama no padrão de imagem de referência (não publicada), com Electrolux e Databricks.
- [x] **Step 2:** Slides e roteiro seguindo os 7 blocos e os minutos do PRD §13.
- [x] **Step 3:** Capturas de cada passo da demo em `plano_b/`.
- [ ] **Step 4:** Ensaio cronometrado (30 a 40 min), sem gastar a cota na véspera. Commit.
