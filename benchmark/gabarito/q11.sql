-- P11. Canal com mais chamados em garantia, linha refrigeração, chamados ABERTOS em 2026
select c.nome as canal, count(*) as chamados_em_garantia
from ${catalogo}.gold.fato_chamados ch
join ${catalogo}.gold.fato_vendas v on v.id_venda = ch.id_venda
join ${catalogo}.gold.dim_produto p on p.id_produto = v.id_produto
join ${catalogo}.gold.dim_canal c on c.id_canal = v.id_canal
where ch.em_garantia and v.status = 'concluida' and p.linha = 'refrigeração'
  and ch.data_abertura between date'2026-01-01' and date'2026-11-30'
group by c.nome
order by chamados_em_garantia desc
limit 1
