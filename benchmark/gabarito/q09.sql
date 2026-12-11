-- P9. Chamados em garantia das vendas de 2025 / unidades vendidas em 2025, por linha. 0.05 = 5%
with unidades as (
  select p.linha, sum(v.quantidade) as unidades
  from ${catalogo}.gold.fato_vendas v
  join ${catalogo}.gold.dim_produto p on p.id_produto = v.id_produto
  where v.status = 'concluida' and year(v.data_venda) = 2025
  group by p.linha
),
chamados as (
  select p.linha, count(*) as chamados
  from ${catalogo}.gold.fato_chamados ch
  join ${catalogo}.gold.fato_vendas v on v.id_venda = ch.id_venda
  join ${catalogo}.gold.dim_produto p on p.id_produto = v.id_produto
  where ch.em_garantia and v.status = 'concluida' and year(v.data_venda) = 2025
  group by p.linha
)
select u.linha, coalesce(c.chamados, 0) / u.unidades as taxa_acionamento
from unidades u
left join chamados c on c.linha = u.linha
order by taxa_acionamento desc
