# Decisão de go-live

**Decisão: NO-GO.** O Genie ainda não atende ao critério do PRD. Data: 11/12/2026; segunda tentativa encerrada em 14/12/2026.

## Critério (prd.md, seção 8)
No mínimo 14 de 15 no geral **e** 100% nas 7 críticas (Q3, Q4, Q6, Q7, Q9, Q10, Q15), em **3 execuções seguidas da versão final**.

## Versões avaliadas
Genie `Assistente Comercial Electrolux` sobre `gold_ai`, com 4 SQL expressions (`genie/sql_expressions.json`), instruções (`genie/instrucoes.md`) e 5 SQL de exemplo (`genie/sql_exemplo.json`). Modo Chat para Q1 a Q13; Q14 e Q15 avaliadas à mão (`criterios_q14_q15.md`).

- **Primeira tentativa (F1 a F3):** 4 views e 2 metric views; é a configuração da R5.
- **Segunda tentativa (G1 e G2):** a mesma, mais a view `comparativo_ano_anterior` e a instrução para usá-la (correção da Q7, aprovada pelo usuário).

## Resultado

| Execução | Geral | Críticas | Perguntas erradas |
|---|---|---|---|
| F1 | 13 de 15 | 6 de 7 | Q7, Q13 |
| F2 | 13 de 15 | 6 de 7 | Q7, Q8 |
| F3 | 15 de 15 | 7 de 7 | nenhuma |
| G1 | 13 de 15 | 7 de 7 | Q8, Q13 |
| G2 | 10 de 13; Q14 e Q15 não avaliadas | 5 de 6 avaliadas | Q6, Q8, Q13 |

**Não passa:** F1 e F2 reprovam pela Q7. G1 fica abaixo do mínimo geral e G2 reprova nas duas regras (no máximo 12 de 15, e uma crítica errada). A G3 não foi rodada, porque o trio G já não podia passar.

## Evolução do benchmark (de 15; Q14 e Q15 só foram avaliadas a partir da R5)

R0 baseline 6 · R1 metadados 6 · R2 metric views 7 · R3 sinônimos e expressions 7 · R4 instruções e exemplos 10 (de 13) · R5 esclarecimento, recusa e períodos 13 · R5b exemplo extra 9 (de 13; piorou) · F1 a F3 13, 13 e 15 · G1 13 · G2 10 (de 13).

## O que a segunda tentativa mostrou

- **Q7 corrigida nas duas execuções.** Com os dois anos lado a lado na view, o Genie parou de comparar 2025 inteiro com janeiro a novembro de 2026.
- **Q6 quebrou na G2 (crítica).** O Genie usou a view nova e devolveu as receitas de setembro e outubro sem a variação. A Q6 tinha passado em F1 a F3 e na G1: é uma regressão intermitente ligada à correção da Q7.
- **Q13 errou nas duas.** O Genie calcula o atingimento por região **e linha**, e não o acumulado do trimestre por região.
- **Q8 reprovada nas duas, com valores certos.** Os 11 valores acumulados são idênticos aos do gabarito (conferido em 14/12/2026); a coluna `mes` saiu como TIMESTAMP, porque o SQL usou `DATE_TRUNC` sobre `data`, e o juiz marcou coluna ausente. O veredito oficial foi mantido. Mesmo contando a Q8 como certa, a G2 continuaria reprovada pela Q6.

## Plano para passar
1. **Q6:** instrução para que toda comparação entre dois períodos traga os dois valores e a variação %.
2. **Q8:** orientar o Genie a usar a coluna `mes` (DATE) da `mv_comercial`, sem `DATE_TRUNC` sobre `data`.
3. **Q13:** medida ou view de atingimento por região no trimestre. Muda a camada de métricas e por isso precisa de aprovação do usuário.
4. Rodar 3 execuções seguidas e a regressão das 15 perguntas; publicar só se nenhuma pergunta que passava passar a falhar.

Risco a vigiar: cada ajuste feito para uma pergunta pode ajustar o Genie ao benchmark e quebrar outra, como na Q6. Antes de um GO, vale acrescentar perguntas novas, não vistas durante os ajustes.

## Limites desta medição
- Uma execução por versão não separa melhora real de variação do modelo; por isso as 3 execuções.
- Q14 e Q15 são avaliadas por uma pessoa (ou por mim) contra critério escrito, em 1 conversa cada por execução.
- Os dados são sintéticos; o resultado vale para este cenário, não para a Electrolux real.
