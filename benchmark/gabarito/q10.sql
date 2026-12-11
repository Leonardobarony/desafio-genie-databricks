-- P10. Regiões abaixo de 100% da meta no 3º tri de 2026. 0.9 = 90%
with realizado as (
  select r.regiao, sum(v.receita_liquida) as receita_liquida
  from ${catalogo}.gold.fato_vendas v
  join ${catalogo}.gold.dim_cliente c on c.sk_cliente = v.sk_cliente
  join ${catalogo}.gold.dim_regiao r on r.uf = c.uf
  where v.status = 'concluida' and v.data_venda between date'2026-07-01' and date'2026-09-30'
  group by r.regiao
),
meta as (
  select regiao, sum(valor_meta) as meta
  from ${catalogo}.gold.fato_metas
  where mes between date'2026-07-01' and date'2026-09-01'
  group by regiao
)
select m.regiao, coalesce(r.receita_liquida, 0) / m.meta as atingimento
from meta m
left join realizado r on r.regiao = m.regiao
where coalesce(r.receita_liquida, 0) < m.meta
order by atingimento
