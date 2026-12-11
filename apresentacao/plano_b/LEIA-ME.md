# Plano B da demo: capturas

As capturas desta pasta **não vão para o Git** (`.gitignore`): mostram a URL do workspace e o usuário logado. Só este guia é versionado. Feitas em 11/12/2026, numa passada real no workspace, com o Genie em modo Chat.

| # | Arquivo | O que mostra |
|---|---|---|
| 01 | `01_contagens_antes.txt` | Saída de `contagens.sql` antes da execução |
| 02 | `02_pipeline_grafo.jpg` | Grafo do pipeline `electrolux_medalhao`, execução concluída (39 tabelas) |
| 03 | `03_contagens_depois.txt` | Mesma saída depois: **idêntica** à de antes |
| 04 | `04_genie_receita_regiao.jpg` | "Qual foi a receita líquida por região em 2026?": 5 regiões e gráfico |
| 05 | `05_genie_sql_metric_view.jpg` | O SQL gerado, usando `MEASURE()` sobre `mv_comercial` |
| 06 | `06_genie_ambigua.jpg` | "Qual foi o melhor canal?": ele pede critério e período |
| 07 | `07_genie_fora_escopo.jpg` | Margem de lucro: recusa, "a base não possui dados de custo" |
| 08 | `08_genie_q7_opcional.jpg` | A Q7 (ano contra ano): nesta passada comparou janeiro a novembro dos dois anos |
| 09 | `09_benchmark_resultados.jpg` | Aba Benchmark: rodadas de 6 de 13 até 13 de 13 |

Se for projetar as imagens, conferir antes que nenhuma mostra dado pessoal além do nome do usuário do workspace.

Como refazer: abrir o Genie, escolher **Chat** no seletor do campo de pergunta (o padrão é Agent, que não é o modo medido no benchmark), e perguntar nesta ordem as 3 ou 4 perguntas do roteiro.

**Números desta passada (para citar na demo):** pipeline completo em 2 min 12 s; contagens e somas idênticas antes e depois (vendas: 100.415 na bronze, 97.000 válidas, 1.475 em quarentena, 1.940 duplicatas removidas; receita bruta 265.886.366,93).
