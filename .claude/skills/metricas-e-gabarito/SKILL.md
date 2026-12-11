---
name: metricas-e-gabarito
description: Use quando for preciso definir métricas, criar metric views, escrever o SQL do gabarito ou montar o dashboard de apoio.
---

# Métricas e gabarito

## Quando usar
Na fase 5 (gold_ai) e na fase 6 (gabarito), sempre antes de o Genie ser configurado.

## Entradas
- `prd.md`, seções 6 (métricas) e 8 (as 15 perguntas)
- "Interpretações assumidas" no plano

## Passos
1. Usar exatamente estas definições.

| Métrica | Definição |
|---|---|
| Receita bruta | Σ (quantidade × preco_unitario) |
| Receita líquida | bruta − descontos − devoluções − impostos, excluindo canceladas |
| Ticket médio | receita líquida ÷ pedidos distintos |
| Taxa de acionamento de garantia | chamados em garantia das vendas do período ÷ unidades vendidas no período |
| Chamado em garantia | aberto até 12 meses após a venda |
| Atingimento de meta | receita líquida ÷ meta, no mesmo mês, região e linha |

2. Em `src/05_governanca/gold_ai.sql`, manter em **toda** medida os três campos abaixo, atualizados sempre que a medida for criada ou mudar:

| Campo | Regra |
|---|---|
| `display_name` | Nome de negócio em português |
| `format` | `currency` com `currency_code: BRL`, `percentage` ou `number` |
| `synonyms` | De 1 a 10 termos que o negócio usa, sem repetir entre medidas e sem copiar frases das perguntas do benchmark |

   Depois, rodar `python -m pytest tests/test_metricas.py`, aplicar `gold_ai.sql` e reaplicar `tags.sql`.
3. Escrever `benchmark/gabarito/q01.sql` a `q13.sql`, com datas fixas. "2026" é janeiro a novembro.
4. Executar cada SQL e conferir o formato com a coluna "Esperado". Q12 repete o resultado da Q3 e Q13 o da Q10.
5. Para Q14 (ambígua) e Q15 (fora do escopo), escrever critério Good/Bad sem SQL.
6. Entregar ao `avaliador-benchmark` para conferência independente.
7. Nunca alterar pergunta, métrica ou gabarito para o agente passar.

## Entrega
Camada `gold_ai`, 13 SQLs, 2 critérios e `benchmark/perguntas.csv`.

## Pronto quando
Os 13 SQLs rodam sem erro e o avaliador chegou aos mesmos números por outro caminho.
