-- P12. Variação de fraseado da pergunta 3: mesmo resultado
select r.regiao, sum(v.receita_liquida) as receita_liquida
from ${catalogo}.gold.fato_vendas v
join ${catalogo}.gold.dim_cliente c on c.sk_cliente = v.sk_cliente
join ${catalogo}.gold.dim_regiao r on r.uf = c.uf
where v.status = 'concluida' and v.data_venda between date'2026-01-01' and date'2026-11-30'
group by r.regiao
order by receita_liquida desc
