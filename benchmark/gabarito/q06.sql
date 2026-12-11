-- P6. Receita líquida de setembro e outubro de 2026 e a variação em %
with meses as (
  select
    sum(receita_liquida) filter (where data_venda between date'2026-09-01' and date'2026-09-30') as setembro_2026,
    sum(receita_liquida) filter (where data_venda between date'2026-10-01' and date'2026-10-31') as outubro_2026
  from ${catalogo}.gold.fato_vendas
  where status = 'concluida'
)
select setembro_2026, outubro_2026, (outubro_2026 / setembro_2026 - 1) * 100 as variacao_pct
from meses
