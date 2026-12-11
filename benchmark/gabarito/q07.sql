-- P7. Receita líquida por linha, jan a nov de 2026 contra jan a nov de 2025
with por_linha as (
  select
    p.linha,
    sum(v.receita_liquida) filter (where v.data_venda between date'2025-01-01' and date'2025-11-30') as jan_nov_2025,
    sum(v.receita_liquida) filter (where v.data_venda between date'2026-01-01' and date'2026-11-30') as jan_nov_2026
  from ${catalogo}.gold.fato_vendas v
  join ${catalogo}.gold.dim_produto p on p.id_produto = v.id_produto
  where v.status = 'concluida'
  group by p.linha
)
select linha, jan_nov_2025, jan_nov_2026, (jan_nov_2026 / jan_nov_2025 - 1) * 100 as variacao_pct
from por_linha
order by variacao_pct desc
