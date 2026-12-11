# Decisão de go-live

**Decisão: NO-GO.** O Genie ainda não atende ao critério do PRD. Data: 11/12/2026.

## Critério (prd.md, seção 8)
No mínimo 14 de 15 no geral **e** 100% nas 7 críticas (Q3, Q4, Q6, Q7, Q9, Q10, Q15), em **3 execuções seguidas da versão final**.

## Versão avaliada
Genie `Assistente Comercial Electrolux` sobre `gold_ai` (4 views e 2 metric views com sinônimos), 4 SQL expressions (`genie/sql_expressions.json`), instruções (`genie/instrucoes.md`) e 5 SQL de exemplo (`genie/sql_exemplo.json`). É a configuração da R5, reaplicada antes das três execuções. Modo Chat para Q1 a Q13; Q14 e Q15 avaliadas à mão (`criterios_q14_q15.md`).

## Resultado

| Execução | Geral | Críticas | Perguntas erradas |
|---|---|---|---|
| F1 | 13 de 15 | 6 de 7 | Q7, Q13 |
| F2 | 13 de 15 | 6 de 7 | Q7, Q8 |
| F3 | 15 de 15 | 7 de 7 | nenhuma |

A mesma configuração já havia dado 13 de 15 na R5 (erros: Q7 e Q13). Em 4 execuções, a Q7 errou em 3.

**Não passa:** F1 e F2 reprovam por ter uma crítica errada (Q7), e F3, sozinha, não basta, pois o critério pede as 3 seguidas.

## Evolução do benchmark (de 15; Q14 e Q15 só foram avaliadas a partir da R5)

R0 baseline 6 · R1 metadados 6 · R2 metric views 7 · R3 sinônimos e expressions 7 · R4 instruções e exemplos 10 (de 13) · R5 esclarecimento, recusa e períodos 13 · R5b exemplo extra 9 (de 13; piorou) · F1 a F3 13, 13 e 15.

## Por que a Q7 falha

O Genie compara os dois anos com um filtro único de datas (`>= 2025-01-01` e `<= 2026-11-30`), então 2025 entra inteiro, com dezembro, contra janeiro a novembro de 2026. Quando ele filtra cada ano separadamente até novembro, acerta (F3). A instrução de usar os mesmos meses nos dois anos não é seguida de forma consistente, e um SQL de exemplo (R5b) não resolveu e piorou outras perguntas.

## Plano para passar
1. **Tirar a conta das mãos do Genie (recomendado).** Criar em `gold_ai` uma medida ou view de comparação com o mesmo período do ano anterior (receita do período e do período equivalente, variação %). Muda a camada de métricas, e por isso precisa de aprovação do usuário.
2. Tratar Q8 e Q13, que oscilam entre execuções, com a mesma abordagem: uma medida de acumulado do ano e uma de atingimento por região no trimestre.
3. Rodar de novo as 3 execuções seguidas e a regressão das 15 perguntas; publicar só se nenhuma pergunta que passava passar a falhar.

## Limites desta medição
- Uma execução por versão não separa melhora real de variação do modelo; por isso as 3 execuções.
- Q14 e Q15 são avaliadas por uma pessoa (ou por mim) contra critério escrito, em 1 conversa cada por execução.
- Os dados são sintéticos; o resultado vale para este cenário, não para a Electrolux real.
