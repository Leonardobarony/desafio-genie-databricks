-- Q4: 5 produtos (por id) com maior receita liquida em jan-nov/2026
select p.id_produto, p.nome, p.linha, round(sum(v.quantidade * v.preco_unitario - v.valor_desconto - v.valor_devolucao - v.valor_impostos), 2) as receita_liquida
from ${catalogo}.silver.vendas v
join ${catalogo}.silver.produtos p on p.id_produto = v.id_produto
where v.status <> 'cancelada' and v.data_venda between date'2026-01-01' and date'2026-11-30'
group by p.id_produto, p.nome, p.linha
order by receita_liquida desc
limit 5
