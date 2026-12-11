---
name: benchmark-genie
description: Use quando for preciso conferir o gabarito, rodar o benchmark do Genie, analisar erros, testar regressão ou decidir go-live.
---

# Benchmark do Genie

## Quando usar
Na fase 6 (conferência do gabarito), na fase 7 (rodadas) e a cada mudança no agente.

## Entradas
- `prd.md`, seção 8
- `benchmark/perguntas.csv`, `benchmark/gabarito/`, `benchmark/criterios_q14_q15.md`

## Passos
1. Conferir o gabarito de forma independente, calculando cada resposta a partir de `silver` **antes** de abrir o SQL do analista.
2. Usar o Benchmarks nativo, sempre em modo Chat. Q1 a Q13 com `SQL Answer`; Q14 e Q15 com `Evaluation note` e revisão manual.
3. Exportar a rodada **no mesmo dia** para `benchmark/rodadas/R<n>/`, porque o detalhe some em uma semana.
4. Registrar em `benchmark/resultados.csv` o SQL do Genie, Good ou Bad, a causa (metadado faltando, métrica ambígua, join errado, outro) e a correção.
5. Calcular acurácia geral, por categoria e nas críticas (3, 4, 6, 7, 9, 10, 15).
6. Comparar com a hipótese da rodada. Se não melhorou ou piorou, registrar e explicar.
7. Go-live exige ≥ 14 de 15 e 100% nas críticas em 3 execuções seguidas da versão final.
8. Regressão. Publicar só se nenhuma pergunta que passava passar a falhar. Resposta ruim de usuário vira pergunta nova.
9. Cuidar da cota. Não rodar na véspera da apresentação sem folga.

## Entrega
Resultados por rodada, análise de erros e `benchmark/decisao_go_live.md`.

## Pronto quando
R0 a R5 e as 3 execuções finais estão exportadas e a decisão está escrita, mesmo que seja "não passou", com o plano para passar.
