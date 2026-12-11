-- Q6: receita liquida de out/2026 contra set/2026
with m as (
  select sum(case when month(v.data_venda) = 9 then v.quantidade * v.preco_unitario - v.valor_desconto - v.valor_devolucao - v.valor_impostos end) as setembro,
         sum(case when month(v.data_venda) = 10 then v.quantidade * v.preco_unitario - v.valor_desconto - v.valor_devolucao - v.valor_impostos end) as outubro
  from ${catalogo}.silver.vendas v
  where v.status <> 'cancelada' and v.data_venda between date'2026-09-01' and date'2026-10-31'
)
select round(setembro, 2) as receita_set_2026,
       round(outubro, 2) as receita_out_2026,
       round((outubro / setembro - 1) * 100, 2) as variacao_pct
from m
