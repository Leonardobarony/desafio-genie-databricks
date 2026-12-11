-- Q11: canal com mais chamados em garantia, linha refrigeracao, chamados ABERTOS em 2026
select c.id_canal, c.nome as canal, c.tipo as tipo_canal, count(*) as chamados_garantia
from ${catalogo}.silver.chamados ch
join ${catalogo}.silver.vendas v on v.id_venda = ch.id_venda
join ${catalogo}.silver.produtos p on p.id_produto = v.id_produto
join ${catalogo}.silver.canais c on c.id_canal = v.id_canal
where v.status <> 'cancelada'
  and p.linha = 'refrigeração'
  and ch.data_abertura <= add_months(v.data_venda, 12)
  and ch.data_abertura between date'2026-01-01' and date'2026-11-30'
group by c.id_canal, c.nome, c.tipo
order by chamados_garantia desc
limit 1
