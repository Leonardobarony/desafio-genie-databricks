-- Q12 (variacao da Q3): receita liquida por regiao, jan-nov/2026; regiao = UF do cliente na data da venda
select r.regiao, round(sum(v.quantidade * v.preco_unitario - v.valor_desconto - v.valor_devolucao - v.valor_impostos), 2) as receita_liquida
from ${catalogo}.silver.vendas v
join ${catalogo}.silver.clientes_historico h
  on h.id_cliente = v.id_cliente
 and v.data_venda >= cast(h.__START_AT as date)
 and (h.__END_AT is null or v.data_venda < cast(h.__END_AT as date))
join ${catalogo}.silver.regioes r on r.uf = h.uf
where v.status <> 'cancelada' and v.data_venda between date'2026-01-01' and date'2026-11-30'
group by r.regiao
order by receita_liquida desc
