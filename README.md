# desafio_genie

> ## ⚠️ Projeto fictício, para fins de estudo
> Este repositório é o **desafio final de uma trilha de aprendizado**. A "Electrolux" que aparece aqui é um **cenário fictício**: **nenhum dado é real**, nenhuma informação veio da empresa e o projeto **não tem qualquer vínculo, patrocínio ou aprovação** dela. Clientes, produtos, vendas, metas e chamados são **100% sintéticos**, gerados por um script deste repositório. Nada aqui deve ser lido como fato sobre a empresa real, e os resultados valem apenas para este cenário.

## O que é

Um cenário de ponta a ponta no **Databricks (Free Edition)**: dados sintéticos de uma fabricante de eletrodomésticos passam por um pipeline em camadas (bronze, silver e gold), ganham uma camada semântica de métricas e alimentam um **Genie Agent** que responde perguntas de negócio em português. A parte mais importante é o **benchmark**: 15 perguntas com gabarito, rodadas várias vezes para medir o que cada melhoria muda na qualidade das respostas.

Linguagem do projeto: português do Brasil.

## Status

| Fase | O quê | Situação |
|---|---|---|
| 1 | Agentes e skills do Claude Code | Pronta |
| 2 | Catálogo, schemas, volume e bundle | Pronta |
| 3 | Gerador de dados sintéticos | Pronta |
| 4 | Bronze e silver | Pronta |
| 5 | Gold, `gold_ai`, metric views e governança | Pronta |
| 6 | Gabarito do benchmark, conferido por um segundo caminho | Pronta |
| 7 | Baseline, Genie, rodadas R0 a R5 e execuções finais | Pronta. **Decisão de go-live: NO-GO** |
| 8 | Plano de adoção e guia do usuário (`docs/adocao/`) | Pronta |
| 9 | Apresentação (`apresentacao/`): diagrama, slides, roteiro e plano B da demo | Pronta |

O resultado honesto do benchmark está em [`benchmark/decisao_go_live.md`](benchmark/decisao_go_live.md): o agente não atingiu o critério de go-live, e o documento traz o motivo e o plano para passar.

## Arquitetura

```
 Arquivos (CSV/JSON) ──► bronze ──► silver ──► gold ──► gold_ai ──► Genie Agent
   volume "landing"      cópia      limpeza,   modelo     views e      lê só
   2 lotes (carga        fiel       quarentena dimensional metric       gold_ai
   inicial + incremento)            dedup,     (5 dim +   views
                                    SCD2       3 fatos)
```

| Camada | Conteúdo |
|---|---|
| `landing` | Volume com os arquivos gerados, em dois lotes (carga inicial e incremental) |
| `bronze` | 7 entidades via Auto Loader, sem transformação |
| `silver` | Dados válidos, **quarentena** com o motivo da rejeição, deduplicação, reconciliação e histórico de clientes (**SCD2**) |
| `gold` | 5 dimensões e 3 fatos, com chaves primárias e estrangeiras |
| `gold_ai` | 5 views e 2 metric views (`mv_comercial`, `mv_pos_venda`) com nome de exibição, formato e sinônimos |
| `baseline` | Cópia da gold **sem** comentários, PK, FK nem tags, usada só na rodada R0 do benchmark |

Todo o pipeline (bronze, silver e gold) roda em um único **Lakeflow Declarative Pipeline**, publicado por um **Declarative Automation Bundle**, porque a Free Edition permite um pipeline ativo por tipo.

## O benchmark

São 15 perguntas: simples (Q1, Q2), agregação (Q3, Q5), ranking (Q4), temporais (mês contra mês, ano contra ano e acumulado: Q6 a Q8), junções (vendas com garantia, com metas e entre 3 entidades: Q9 a Q11), duas variações de perguntas anteriores (Q12 e Q13), uma **ambígua** (Q14) e uma **fora do escopo** (Q15). Sete são **críticas** (Q3, Q4, Q6, Q7, Q9, Q10 e Q15): orientam decisão de dinheiro e não admitem erro.

- O gabarito (`benchmark/gabarito/`) foi escrito **antes** de configurar o Genie e **conferido por um segundo caminho**: um agente independente recalculou as 13 respostas a partir da silver, sem ver os meus SQLs, e as 13 bateram.
- Nenhuma instrução nem SQL de exemplo copia pergunta ou SQL do benchmark; o teste `tests/test_sem_cola.py` garante isso.
- Cada rodada muda **uma coisa** e é exportada no mesmo dia, com a causa de cada erro em `benchmark/resultados.csv`.

| Rodada | O que entrou | Corretas |
|---|---|---|
| R0 | Só as tabelas, no schema `baseline` | 6 de 13 |
| R1 | Gold com comentários, PK/FK e tags | 6 de 13 |
| R2 | `gold_ai` e metric views (sem sinônimos) | 7 de 13 |
| R3 | Sinônimos e SQL expressions | 7 de 13 |
| R4 | Instruções e SQL de exemplo | 10 de 13 |
| R5 | Regras de esclarecimento, recusa e períodos | 13 de 15 |
| F1, F2, F3 | Três execuções seguidas da versão final | 13, 13 e 15 de 15 |
| G1 | View de comparação com o ano anterior (correção da Q7) | 13 de 15 |
| G2 | Mesma versão da G1; Q14 e Q15 não avaliadas | 10 de 13 |

As rodadas R0 a R4 medem 13 perguntas, porque Q14 e Q15 não têm SQL de resposta e são avaliadas à mão (`benchmark/criterios_q14_q15.md`).

**Critério de go-live:** no mínimo 14 de 15 e 100% das críticas, em 3 execuções seguidas. **Resultado:** não passou em duas tentativas. Na primeira, a Q7 (comparação entre anos) errou em duas das três execuções. A segunda corrigiu a Q7, mas ficou em 13 de 15 e 10 de 13, e a Q6 falhou em uma delas. Achados que valem para qualquer projeto parecido:

- Só metadados (comentários, chaves, tags) **não** melhoraram a nota, mas fizeram o Genie filtrar as vendas canceladas.
- O ganho grande veio de **instruções e SQL de exemplo** (7 para 10), não de sinônimos.
- Um exemplo adicional **piorou** o resultado (R5b), e a mesma configuração deu 13, 13 e 15: **uma execução só não basta** para medir um agente.
- Uma correção pode quebrar o que funcionava: a view que consertou a Q7 foi usada na Q6 e a resposta saiu sem a variação.

## Estrutura do repositório

| Caminho | O que tem |
|---|---|
| `prd.md` | Requisitos, dados, métricas, as 15 perguntas, critério de go-live, fases |
| `CLAUDE.md` | Instruções do projeto e o estado atual |
| `docs/` | Planejamento, pesquisa, decisões, usuários, plano de implementação e plano de adoção (`docs/adocao/`) |
| `apresentacao/` | Diagrama de arquitetura (SVG), slides (HTML), roteiro e guia do plano B da demo |
| `src/00_setup` a `src/05_governanca` | Setup, gerador de dados, bronze, silver, gold, comentários, `gold_ai` e tags |
| `resources/`, `databricks.yml` | Definição do pipeline e do bundle |
| `genie/` | Instruções, SQL de exemplo e SQL expressions do Genie |
| `benchmark/` | Perguntas, gabarito, conferência independente, rodadas exportadas, resultados e decisão de go-live |
| `tools/` | Execução de SQL no warehouse, gabarito, baseline, `gold_ai` e criação e rodada do Genie |
| `tests/` | Testes (pytest) e validações SQL em `tests/validacao/` |
| `.claude/agents`, `.claude/skills` | 10 agentes e as skills usadas para construir o projeto com o Claude Code |

Os agentes e as skills **ajudam a construir** o projeto (no Claude Code); eles não rodam dentro do Databricks.

## Como reproduzir

Requisitos: Python 3.10 ou mais novo, [Databricks CLI](https://docs.databricks.com/aws/en/dev-tools/cli/) com um perfil autenticado e um workspace **Free Edition** com um SQL Warehouse.

```bash
pip install pytest
python -m pytest tests/test_fase1.py tests/test_gerador.py tests/test_regras.py   # sem workspace
python src/01_geracao/gerador.py --saida data       # gera os dados sintéticos
databricks bundle deploy && databricks bundle run electrolux_medalhao
python tools/sql.py src/05_governanca/gold_ai.sql   # camada gold_ai
python tools/sql.py src/05_governanca/tags.sql
python tools/gabarito.py                            # calcula o gabarito na gold
```

Configure o ambiente antes de rodar qualquer coisa que fale com o workspace:

```bash
export DATABRICKS_PROFILE=<seu-perfil-do-cli>
export DATABRICKS_WAREHOUSE_ID=<id-do-seu-warehouse>
```

O perfil também aparece em `databricks.yml` (campo `profile`; o valor padrão é `DEFAULT`). O catálogo é `electrolux` (variável `catalogo` do bundle). Os arquivos de `benchmark/rodadas/` são o export real das rodadas, com os identificadores do workspace trocados por `<id>`. Os testes que consultam o workspace precisam do perfil e do warehouse configurados.

## Como replicar em um novo projeto

Este repositório serve de **modelo** para montar o mesmo processo com outros dados: sintéticos, de um data lake ou de um ambiente on-premise. O passo a passo completo está em **[`docs/replicacao/guia.md`](docs/replicacao/guia.md)**, que começa pela instalação em uma máquina sem nada.

**O que você leva e o que fica aqui**

| | O quê |
|---|---|
| Copia para o projeto novo | `.claude/` (agentes, skills, comandos) e `docs/replicacao/` |
| Fica aqui como referência | `tools/`, `src/`, `tests/`, `resources/`, `databricks.yml` |
| Escreve do zero | PRD, perguntas, gabarito e configuração do Genie |

**Como funciona.** Cada fase tem um comando no Claude Code. Ele confere se a anterior foi aprovada, mostra o plano, **espera o seu "ok"**, executa, prova com os testes e para.

| Comando | Fase |
|---|---|
| `/fases` | mostra onde o projeto está |
| `/fase0-iniciar` | descoberta, PRD e plano |
| `/fase1-time` | adapta agentes e skills |
| `/fase2-ambiente` | workspace, catálogo e bundle |
| `/fase3-ingestao` | origem dos dados |
| `/fase4-bronze-silver` | limpeza, quarentena e histórico |
| `/fase5-gold` | modelo, métricas e metadados |
| `/fase6-gabarito` | respostas certas, antes do Genie |
| `/fase7-genie` | rodadas e go-live |
| `/fase8-adocao` | piloto e operação |
| `/fase9-apresentacao` | slides, roteiro e plano B |
| `/fase10-producao` | entrada em produção (projeto real) |

**Começo rápido**, com as ferramentas já instaladas:

1. `git clone https://github.com/Leonardobarony/desafio-genie-databricks.git referencia`
2. Crie a pasta do projeto e copie `referencia/.claude` e `referencia/docs/replicacao`.
3. Abra o Claude Code na pasta nova, digite `/fase0-iniciar` e informe o caminho de `referencia`.

> Os comandos de fase e as orientações para dados reais e produção ainda não foram executados em um projeto novo.

## Limites

- Dados sintéticos: as métricas e os resultados do benchmark não dizem nada sobre uma empresa real.
- O benchmark mede 15 perguntas em um único cenário; é um estudo, não uma avaliação estatística.
- A Free Edition limita a computação; estourar a cota desliga o processamento pelo resto do dia.
- Q14 e Q15 foram avaliadas por uma pessoa (ou assistente) contra critério escrito, em uma conversa cada por execução.

## Licença

[MIT](LICENSE). O aviso do topo continua valendo: o cenário e os dados são fictícios e o projeto não tem vínculo com a empresa citada.
