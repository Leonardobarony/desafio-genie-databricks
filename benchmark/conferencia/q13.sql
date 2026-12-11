-- Q13 (variacao da Q10): regioes com atingimento < 100% no acumulado do 3o tri/2026
with rec as (
  select r.regiao, sum(v.quantidade * v.preco_unitario - v.valor_desconto - v.valor_devolucao - v.valor_impostos) as receita
  from ${catalogo}.silver.vendas v
  join ${catalogo}.silver.clientes_historico h
    on h.id_cliente = v.id_cliente
   and v.data_venda >= cast(h.__START_AT as date)
   and (h.__END_AT is null or v.data_venda < cast(h.__END_AT as date))
  join ${catalogo}.silver.regioes r on r.uf = h.uf
  where v.status <> 'cancelada' and v.data_venda between date'2026-07-01' and date'2026-09-30'
  group by r.regiao
),
met as (
  select regiao, sum(valor_meta) as meta
  from ${catalogo}.silver.metas
  where mes between date'2026-07-01' and date'2026-09-01'
  group by regiao
)
select met.regiao, round(rec.receita, 2) as receita_liquida, round(met.meta, 2) as meta,
       round(coalesce(rec.receita, 0) / met.meta * 100, 2) as atingimento_pct
from met left join rec on rec.regiao = met.regiao
where coalesce(rec.receita, 0) < met.meta
order by atingimento_pct
