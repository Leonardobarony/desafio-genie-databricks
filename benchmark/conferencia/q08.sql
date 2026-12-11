-- Q8: receita liquida acumulada mes a mes, jan-nov/2026
with m as (
  select month(v.data_venda) as mes, sum(v.quantidade * v.preco_unitario - v.valor_desconto - v.valor_devolucao - v.valor_impostos) as receita
  from ${catalogo}.silver.vendas v
  where v.status <> 'cancelada' and v.data_venda between date'2026-01-01' and date'2026-11-30'
  group by month(v.data_venda)
)
select mes, round(receita, 2) as receita_liquida,
       round(sum(receita) over (order by mes), 2) as receita_acumulada
from m
order by mes
