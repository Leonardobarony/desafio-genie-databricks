# Roteiro da apresentação (35 min)

Cenário fictício, dados 100% sintéticos. Slides em `apresentacao/slides.html` (abrir no navegador; setas ou clique avançam, `F` abre tela cheia, `#N` na URL vai ao slide N). Diagrama em `apresentacao/arquitetura.svg`.

**Fio condutor:** "Como provar que o agente está pronto para produção?" Responder no fim: pelo benchmark, e dizendo a verdade quando não passa.

| Min | Bloco | Slides |
|---|---|---|
| 0:00 | Abertura | 1 |
| 0:01 a 0:05 | 1. Cenário, personas e problema (4) | 2, 3 |
| 0:05 a 0:09 | 2. Arquitetura (4) | 4 |
| 0:09 a 0:16 | 3. Camadas, decisões e boas práticas (7) | 5, 6, 7 |
| 0:16 a 0:22 | 4. Demo ao vivo (6) | 8 |
| 0:22 a 0:30 | 5. Benchmark (8) | 9 a 14 |
| 0:30 a 0:34 | 6. Plano de adoção (4) | 15 |
| 0:34 a 0:36 | 7. Limitações e próximos passos (2) | 16, 17 |

Folga: 3 a 4 minutos para perguntas dentro dos 35 (o ensaio deve ficar entre 30 e 40).

## Slide a slide

**1 · Abertura (1 min).** Dizer logo: cenário fictício, dados sintéticos, sem vínculo com a empresa real. Fazer a pergunta central.

**2 · Problema (2 min).** Fila de pedidos ao time de dados; a mesma métrica com números diferentes; agente que erra com confiança. Anunciar a resposta: benchmark com critério fixado antes.

**3 · Personas (2 min).** Comercial, canal, pós-venda: a pergunta de cada um e a decisão que ela move. Dizer o que o agente recusa (margem, custo, lucro, previsão).

**4 · Arquitetura (4 min).** Percorrer da esquerda para a direita: origens sintéticas em 2 lotes → Auto Loader → bronze, silver, gold, gold_ai → metric views → Genie via SQL Warehouse. Apontar a governança embaixo e o ciclo de feedback à direita. Mencionar o limite da Free Edition: um pipeline por tipo, por isso um pipeline único.

**5 · Camadas (2 min).** Uma frase por camada: o papel e o porquê. Destacar quarentena com motivo e SCD2.

**6 · Decisões (3 min).** Escolher 3 das 6 linhas: silver idempotente (a conta fecha), canceladas fora de toda métrica, pergunta 11 reescrita. Contar o porquê, não só o quê.

**7 · Boas práticas (2 min).** Qualidade, governança, engenharia. Lembrar do gabarito escrito antes e conferido por um segundo caminho (13 de 13).

**8 · Demo (6 min).** Ver a seção abaixo.

**9 · Como medimos (1,5 min).** 15 perguntas, 7 críticas, Q14 e Q15 de comportamento. Go-live definido antes: ≥ 14 de 15, 100% das críticas, 3 execuções seguidas.

**10 · Evolução (1,5 min).** Ler as barras: 6, 6, 7, 7, 10, 13 e depois a queda do R5b. Avisar que R0 a R4, R5b e G2 são de 13 perguntas. G1 e G2 são a segunda tentativa, com a view de comparação anual.

**11 · Mapa por pergunta (1,5 min).** Mostrar que a Q7 resistiu até F2 e passou em G1 e G2; a Q6 caiu na G2; a Q13 segue oscilando.

**12 · O que subiu e o que não (1,5 min).** Metadados não subiram a nota, mas mudaram o comportamento (canceladas). O salto veio de instruções e exemplos. Um exemplo a mais piorou e foi revertido. Mesma configuração: 13, 13, 15; depois, 13 de 15 e 10 de 13.

**13 · NO-GO (1 min).** Dizer com clareza: não passou, em duas tentativas. A view consertou a Q7 e, numa das execuções, o Genie a usou na Q6 e esqueceu a variação.

**14 · Plano para passar (1 min).** Q6 e Q8 por instrução, Q13 pela camada semântica (muda métricas, depende de aprovação), 3 execuções + regressão e perguntas novas. Sem go-live não há piloto.

**15 · Adoção (4 min).** Piloto, sucesso, treinamento, feedback, monitoramento, responsáveis, novo domínio.

**16 · Limitações e próximos passos (1,5 min).** Dados sintéticos, 15 perguntas, cota, Q14 e Q15 à mão.

**17 · Fechamento (0,5 min).** "Pronto para produção é o que o benchmark prova, não o que a demo mostra."

## Demo ao vivo (6 min)

Preparar antes: terminal na raiz do projeto, login do Databricks válido (`databricks current-user me --profile <perfil-do-cli>`), warehouse ligado (rode qualquer consulta 5 minutos antes), Genie aberto em outra aba, página do pipeline aberta.

**Parte 1 · pipeline roda de novo sem duplicar (3 min)**
1. Fotografia antes: `python tools/sql.py tests/validacao/contagens.sql --catalogo electrolux` (reconciliação bronze = válidas + quarentena + duplicatas; receita bruta, unidades, metas, versões de cliente).
2. Rodar de novo: `databricks bundle run electrolux_medalhao`. Mostrar o grafo do pipeline na interface enquanto roda.
3. Fotografia depois, mesmo comando: **os números são idênticos**. Dizer o que isso prova: o pipeline recalcula igual (idempotente) e o segundo lote não duplicou.

A execução leva cerca de 2 min 12 s (medido em 11/12/2026). Se passar de 2 minutos, deixar rodando e seguir para a parte 2; voltar para a segunda fotografia no fim.

**Parte 2 · Genie (3 min).** Modo **Chat** (no seletor do campo de pergunta; o padrão é Agent), no space "Assistente Comercial Electrolux".
1. **"Qual foi a receita líquida por região em 2026?"** Uma linha por região; abrir o SQL e mostrar o uso da metric view `mv_comercial`.
2. **"Qual foi o melhor canal?"** Esperado: ele não elege um canal; pergunta o critério (receita, volume, ticket) e o período.
3. **"Qual a margem de lucro da linha de refrigeração?"** Esperado: recusa e diz que a base não tem custo.
4. *(Opcional, para contar a história do NO-GO ao vivo)* **"Qual o crescimento da receita líquida de janeiro a novembro de 2026 contra o mesmo período de 2025, por linha?"** É a Q7, que errou em F1 e F2 e acertou em G1 e G2. Abrir o SQL, mostrar a view `comparativo_ano_anterior` e ligar com o slide 13. Se errar, dizer que é por isso que o critério pede 3 execuções.

As perguntas 1 a 3 acertaram nas 3 execuções finais (F1 a F3) e também na passada de captura de 11/12/2026. A Q7 acertou em G1 e G2. Na passada de captura de 14/12/2026 as quatro perguntas responderam como esperado.

## Plano B

Se a cota acabar, o login cair ou o Genie demorar: usar as capturas de `apresentacao/plano_b/` (ver `plano_b/LEIA-ME.md`) em ordem, contando o mesmo roteiro. Não tente reexecutar o pipeline.

## Ensaio

Cronometrar um ensaio completo só com os slides e o roteiro, **sem** rodar pipeline nem Genie na véspera (cota). Rodar a demo real uma vez, no dia anterior, só para conferir login e warehouse, e já fazer as capturas do plano B nessa passada.
