-- Q7: receita liquida jan-nov/2026 contra jan-nov/2025, por linha
with m as (
  select p.linha,
         sum(case when year(v.data_venda) = 2025 then v.quantidade * v.preco_unitario - v.valor_desconto - v.valor_devolucao - v.valor_impostos end) as r2025,
         sum(case when year(v.data_venda) = 2026 then v.quantidade * v.preco_unitario - v.valor_desconto - v.valor_devolucao - v.valor_impostos end) as r2026
  from ${catalogo}.silver.vendas v
  join ${catalogo}.silver.produtos p on p.id_produto = v.id_produto
  where v.status <> 'cancelada'
    and (v.data_venda between date'2025-01-01' and date'2025-11-30'
      or v.data_venda between date'2026-01-01' and date'2026-11-30')
  group by p.linha
)
select linha, round(r2025, 2) as receita_2025, round(r2026, 2) as receita_2026,
       round((r2026 / r2025 - 1) * 100, 2) as variacao_pct
from m
order by linha
