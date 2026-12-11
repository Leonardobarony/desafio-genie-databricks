-- Q5: ticket medio (receita liquida / pedidos distintos) por tipo de canal, 3o tri/2026
select c.tipo as tipo_canal,
       round(sum(v.quantidade * v.preco_unitario - v.valor_desconto - v.valor_devolucao - v.valor_impostos), 2) as receita_liquida,
       count(distinct v.id_pedido) as pedidos,
       round(sum(v.quantidade * v.preco_unitario - v.valor_desconto - v.valor_devolucao - v.valor_impostos) / count(distinct v.id_pedido), 2) as ticket_medio
from ${catalogo}.silver.vendas v
join ${catalogo}.silver.canais c on c.id_canal = v.id_canal
where v.status <> 'cancelada' and v.data_venda between date'2026-07-01' and date'2026-09-30'
group by c.tipo
order by ticket_medio desc
