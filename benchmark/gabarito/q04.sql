-- P4. 5 produtos com maior receita líquida, jan a nov de 2026
select p.nome as produto, sum(v.receita_liquida) as receita_liquida
from ${catalogo}.gold.fato_vendas v
join ${catalogo}.gold.dim_produto p on p.id_produto = v.id_produto
where v.status = 'concluida' and v.data_venda between date'2026-01-01' and date'2026-11-30'
group by p.id_produto, p.nome
order by receita_liquida desc
limit 5
