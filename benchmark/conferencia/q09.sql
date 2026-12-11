-- Q9: taxa de acionamento por linha, vendas de 2025
-- chamados abertos ate 12 meses apos a venda (inclusive) / unidades vendidas, sem canceladas
with vd as (
  select v.id_venda, v.data_venda, v.quantidade, p.linha
  from ${catalogo}.silver.vendas v
  join ${catalogo}.silver.produtos p on p.id_produto = v.id_produto
  where v.status <> 'cancelada' and year(v.data_venda) = 2025
),
u as (select linha, sum(quantidade) as unidades from vd group by linha),
c as (
  select vd.linha, count(*) as chamados_garantia
  from ${catalogo}.silver.chamados ch
  join vd on vd.id_venda = ch.id_venda
  where ch.data_abertura <= add_months(vd.data_venda, 12)
  group by vd.linha
)
select u.linha, coalesce(c.chamados_garantia, 0) as chamados_garantia, u.unidades,
       round(coalesce(c.chamados_garantia, 0) / u.unidades * 100, 2) as taxa_pct
from u left join c on c.linha = u.linha
order by taxa_pct desc
