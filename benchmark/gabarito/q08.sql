-- P8. Receita líquida acumulada mês a mês, jan a nov de 2026
with mensal as (
  select cast(date_trunc('MONTH', v.data_venda) as date) as mes, sum(v.receita_liquida) as receita_liquida
  from ${catalogo}.gold.fato_vendas v
  where v.status = 'concluida' and v.data_venda between date'2026-01-01' and date'2026-11-30'
  group by 1
)
select mes, sum(receita_liquida) over (order by mes) as receita_acumulada
from mensal
order by mes
