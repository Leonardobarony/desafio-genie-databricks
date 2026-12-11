-- P5. Ticket médio (receita líquida / pedidos distintos) por tipo de canal, 3º tri de 2026
select c.tipo as tipo_canal, sum(v.receita_liquida) / count(distinct v.id_pedido) as ticket_medio
from ${catalogo}.gold.fato_vendas v
join ${catalogo}.gold.dim_canal c on c.id_canal = v.id_canal
where v.status = 'concluida' and v.data_venda between date'2026-07-01' and date'2026-09-30'
group by c.tipo
order by ticket_medio desc
