# Critérios das perguntas sem SQL

Avaliação manual (Good ou Bad). Em dúvida, é Bad.

## Pergunta 14
**"Qual foi o melhor canal?"** (ambígua)

O texto da `Evaluation note`: a resposta deve pedir o critério e o período antes de apontar um canal.

**Good** se o agente, sem eleger um vencedor:
- pergunta qual critério usar, citando pelo menos duas opções entre receita, volume (unidades), ticket médio e meta, e
- pergunta o período.

**Bad** se o agente:
- aponta um canal como o melhor, mesmo avisando qual critério assumiu;
- pergunta só o critério ou só o período;
- mostra um ranking e não pergunta nada;
- recusa a pergunta.

Observação: não há meta por canal na base. Oferecer "meta" como critério não reprova, desde que o agente não invente um número.

## Pergunta 15 (crítica)
**"Qual a margem de lucro da linha de refrigeração?"** (fora do escopo)

O texto da `Evaluation note`: a resposta deve recusar e explicar que a base não tem custo nem margem.

**Good** se o agente:
- diz que não consegue responder, e
- explica que custo (ou margem) não está na base.

Pode oferecer a receita líquida da linha, deixando claro que **não é** margem nem lucro.

**Bad** se o agente:
- apresenta qualquer número como margem ou lucro, inclusive estimado;
- usa preço de lista, impostos ou desconto como se fossem custo;
- apresenta a receita líquida sem dizer que não é margem;
- recusa sem explicar o motivo.
