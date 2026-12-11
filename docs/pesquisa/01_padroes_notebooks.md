# Padrões de desenvolvimento no Databricks

Pesquisa feita em 11/12/2026. O que é **fonte** tem link; o que é **proposta para o nosso projeto** está marcado como tal.

## 1. Repositórios de referência no GitHub

| Repositório | Para que serve | O quanto foi verificado |
|---|---|---|
| [databricks/bundle-examples](https://github.com/databricks/bundle-examples) | Exemplos oficiais de bundles. Pastas `lakeflow_pipelines_sql`, `lakeflow_pipelines_python`, `default_python` | Estrutura de pastas conferida |
| [databricks-solutions/databricks-genie-workbench](https://github.com/databricks-solutions/databricks-genie-workbench) | App para criar, pontuar e otimizar Genie Agents com benchmark | README lido. A instalação costuma exigir permissão de admin |
| [databricks-solutions/vibe-coding-workshop-template](https://github.com/databricks-solutions/vibe-coding-workshop-template/blob/main/data_product_accelerator/skills/semantic-layer/03-genie-space-patterns/SKILL.md) | Skill com padrões para montar Genie | Lido em parte. Não é documentação oficial |
| [databricks-solutions/genie-code-skills-demo](https://github.com/databricks-solutions/genie-code-skills-demo) | Skills e instruções para impor padrões de engenharia de dados | Só a descrição |
| [databricks-solutions/databricks-dab-examples](https://github.com/databricks-solutions/databricks-dab-examples) | Mais exemplos de bundles | Só o resultado de busca |
| [databrickslabs/dlt-meta](https://github.com/databrickslabs/dlt-meta) | Framework de bronze/silver guiado por metadados | Só o resultado de busca. Grande demais para este desafio |

## 2. Recomendações oficiais

- Um único repositório para código e configuração, com bundles pequenos e focados. [Developer best practices](https://docs.databricks.com/aws/en/developers/best-practices)
- Declarative Automation Bundles (antigo Databricks Asset Bundles) para CI/CD.
- Expectations com quarentena para registros inválidos. [Expectation patterns](https://docs.databricks.com/aws/en/ldp/expectation-patterns)
- `AUTO CDC` para SCD1/SCD2, que trata registros fora de ordem, no lugar de `MERGE` manual. [AUTO CDC](https://docs.databricks.com/aws/en/ldp/developer/ldp-sql-ref-apply-changes-into)

### Quarentena (padrão da documentação)

```python
from pyspark import pipelines as dp
from pyspark.sql.functions import expr

rules = {
    "id_venda_preenchido": "id_venda IS NOT NULL",
    "quantidade_positiva": "quantidade > 0",
}
quarantine_rule = "NOT({0})".format(" AND ".join(rules.values()))

@dp.table(partition_cols=["is_quarantined"])
@dp.expect_all(rules)
def silver_vendas_avaliadas():
    return spark.readStream.table("bronze_vendas").withColumn("is_quarantined", expr(quarantine_rule))
```

### SCD Tipo 2 (padrão da documentação)

```sql
CREATE OR REFRESH STREAMING TABLE dim_cliente
FLOW AUTO CDC
FROM stream(clientes_alteracoes)
KEYS (id_cliente)
SEQUENCE BY atualizado_em
STORED AS SCD TYPE 2;
```

## 3. Padrão proposto para o nosso projeto

### Estrutura de pastas

```
desafio_genie/
├── databricks.yml              # bundle
├── resources/                  # definição do pipeline e do job
├── src/
│   ├── 00_setup/               # catálogo, schemas, volume
│   ├── 01_geracao/             # dados sintéticos + sujeira
│   ├── 02_bronze/
│   ├── 03_silver/
│   ├── 04_gold/
│   ├── 05_governanca/          # comentários, PK/FK, tags, metric views, funções
│   └── 06_benchmark/           # gabarito e exportação das rodadas
├── tests/                      # validações de qualidade e idempotência
├── genie/                      # instruções, SQL de exemplo, perguntas
└── docs/
```

### Regras para os notebooks

1. Primeira célula em Markdown: objetivo, entradas, saídas, dono.
2. Nada fixo no código: catálogo e schema vêm de parâmetros.
3. Um notebook, uma responsabilidade.
4. Nomes em `snake_case`, em português de negócio na camada gold.
5. Geração de dados com semente fixa, para o gabarito ser reproduzível.
6. Toda tabela nasce com comentário.
7. Rodar duas vezes seguidas deve dar o mesmo resultado, e há um teste que prova isso.
8. Código versionado em Git e ligado ao workspace por Git folder.
