-- Validações da gold e gold_ai. Cada consulta volta SEM linhas quando passa.

-- PK repetida
select 'dim_cliente' as tabela, sk_cliente from ${catalogo}.gold.dim_cliente group by sk_cliente having count(*) > 1;
select 'fato_vendas' as tabela, id_venda from ${catalogo}.gold.fato_vendas group by id_venda having count(*) > 1;
select 'fato_chamados' as tabela, id_chamado from ${catalogo}.gold.fato_chamados group by id_chamado having count(*) > 1;
select 'fato_metas' as tabela, regiao from ${catalogo}.gold.fato_metas group by mes, regiao, linha having count(*) > 1;

-- PK e FK declaradas (8 e 8)
select constraint_type, count(*) as total from ${catalogo}.information_schema.table_constraints
where table_schema = 'gold' group by constraint_type
having count(*) <> 8;
select 'sem constraints' as problema
where (select count(*) from ${catalogo}.information_schema.table_constraints where table_schema = 'gold') <> 16;

-- nada se perdeu da silver para a gold (venda sem versão de cliente faria o pipeline falhar ou sumir)
select 'vendas' as problema where (select count(*) from ${catalogo}.gold.fato_vendas) <> (select count(*) from ${catalogo}.silver.vendas);
select 'chamados' as problema where (select count(*) from ${catalogo}.gold.fato_chamados) <> (select count(*) from ${catalogo}.silver.chamados);
select 'metas' as problema where (select count(*) from ${catalogo}.gold.fato_metas) <> (select count(*) from ${catalogo}.silver.metas);
select 'clientes' as problema where (select count(*) from ${catalogo}.gold.dim_cliente) <> (select count(*) from ${catalogo}.silver.clientes_historico);

-- FK sem correspondência
select 'venda sem cliente' as problema, f.id_venda from ${catalogo}.gold.fato_vendas f
left anti join ${catalogo}.gold.dim_cliente c on c.sk_cliente = f.sk_cliente limit 5;
select 'chamado sem venda' as problema, c.id_chamado from ${catalogo}.gold.fato_chamados c
left anti join ${catalogo}.gold.fato_vendas f on f.id_venda = c.id_venda limit 5;

-- gold_ai.vendas não perde nem duplica venda concluída (Review Focus 4)
select * from (
  select (select count(*) from ${catalogo}.gold_ai.vendas) as linhas_ai,
         (select count(*) from ${catalogo}.gold.fato_vendas where status = 'concluida') as linhas_gold,
         (select sum(receita_liquida) from ${catalogo}.gold_ai.vendas) as receita_ai,
         (select sum(receita_liquida) from ${catalogo}.gold.fato_vendas) as receita_gold
) where linhas_ai <> linhas_gold or receita_ai <> receita_gold;
select 'chamados duplicados no join' as problema
where (select count(*) from ${catalogo}.gold_ai.assistencia_tecnica) <> (select count(*) from ${catalogo}.gold.fato_chamados);

-- meta sem venda continua aparecendo, com realizado zero (Review Focus 3)
select 'metas_realizado' as problema
where (select count(*) from ${catalogo}.gold_ai.metas_realizado) <> (select count(*) from ${catalogo}.gold.fato_metas)
   or (select count(*) from ${catalogo}.gold_ai.metas_realizado where receita_liquida is null or atingimento is null) > 0;
-- e a soma do realizado fecha com as vendas
select 'realizado diferente das vendas' as problema
where abs((select sum(receita_liquida) from ${catalogo}.gold_ai.metas_realizado)
        - (select sum(receita_liquida) from ${catalogo}.gold_ai.vendas)) > 0.01;

-- produto sem venda continua existindo (Review Focus 1)
select 'produtos' as problema
where (select count(*) from ${catalogo}.gold_ai.produtos) <> (select count(*) from ${catalogo}.gold.dim_produto);

-- metric view comercial = cálculo direto na gold, em 2026
with mv as (
  select measure(receita_liquida) as receita, measure(pedidos) as pedidos,
         measure(unidades) as unidades, measure(ticket_medio) as ticket
  from ${catalogo}.gold_ai.mv_comercial where ano = 2026
),
direto as (
  select sum(receita_liquida) as receita, count(distinct id_pedido) as pedidos, sum(quantidade) as unidades,
         sum(receita_liquida) / count(distinct id_pedido) as ticket
  from ${catalogo}.gold.fato_vendas where status = 'concluida' and year(data_venda) = 2026
)
select mv.*, direto.* from mv cross join direto
where not coalesce(abs(mv.receita - direto.receita) < 0.01 and mv.pedidos = direto.pedidos
      and mv.unidades = direto.unidades and abs(mv.ticket - direto.ticket) < 0.01, false);

-- atingimento por região no 3º trimestre de 2026: metric view = direto
with mv as (
  select regiao, measure(atingimento_meta) as a from ${catalogo}.gold_ai.mv_comercial
  where ano = 2026 and trimestre = 3 group by regiao
),
realizado as (
  select r.regiao, sum(f.receita_liquida) as v from ${catalogo}.gold.fato_vendas f
  join ${catalogo}.gold.dim_cliente c on c.sk_cliente = f.sk_cliente
  join ${catalogo}.gold.dim_regiao r on r.uf = c.uf
  where f.data_venda between date'2026-07-01' and date'2026-09-30' group by r.regiao
),
meta as (
  select regiao, sum(valor_meta) as v from ${catalogo}.gold.fato_metas
  where mes between date'2026-07-01' and date'2026-09-01' group by regiao
)
select meta.regiao, mv.a, realizado.v / meta.v as direto
from meta left join mv using (regiao) left join realizado using (regiao)
where not coalesce(abs(mv.a - realizado.v / meta.v) < 0.00001, false);

-- taxa de garantia por linha, vendas de 2025: metric view = direto
with mv as (
  select linha, measure(taxa_acionamento_garantia) as taxa from ${catalogo}.gold_ai.mv_pos_venda
  where ano_venda = 2025 group by linha
),
unidades as (
  select p.linha, sum(f.quantidade) as n from ${catalogo}.gold.fato_vendas f
  join ${catalogo}.gold.dim_produto p using (id_produto)
  where f.status = 'concluida' and year(f.data_venda) = 2025 group by p.linha
),
chamados as (
  select p.linha, count(*) as n from ${catalogo}.gold.fato_chamados c
  join ${catalogo}.gold.fato_vendas f on f.id_venda = c.id_venda
  join ${catalogo}.gold.dim_produto p on p.id_produto = f.id_produto
  where c.em_garantia and f.status = 'concluida' and year(f.data_venda) = 2025 group by p.linha
)
select unidades.linha, mv.taxa, chamados.n / unidades.n as direto
from unidades left join mv using (linha) left join chamados using (linha)
where not coalesce(abs(mv.taxa - chamados.n / unidades.n) < 0.00001, false);

-- tags nos 31 objetos
select schema_name, table_name, count(*) as tags from ${catalogo}.information_schema.table_tags
where schema_name in ('silver', 'gold', 'gold_ai') and tag_name in ('camada', 'dominio', 'sensibilidade')
group by schema_name, table_name having count(*) <> 3;
select count(distinct schema_name, table_name) as objetos_com_tag from ${catalogo}.information_schema.table_tags
where schema_name in ('silver', 'gold', 'gold_ai') having count(distinct schema_name, table_name) <> 31;

-- comparativo_ano_anterior: a soma do ano corrente bate com gold_ai.vendas e o ano anterior é o mesmo dado deslocado
select 'comparativo_ano_anterior' as problema, atual.r as receita_comparativo, direto.r as receita_vendas
from (select sum(receita_liquida) r from ${catalogo}.gold_ai.comparativo_ano_anterior) atual,
     (select sum(receita_liquida) r from ${catalogo}.gold_ai.vendas) direto
where abs(atual.r - direto.r) > 0.01;
select 'comparativo: 2026 contra 2025 nao fecha' as problema, c.r26, c.r25, v.r25 as receita_2025_direta
from (select sum(case when ano = 2026 then receita_liquida_ano_anterior end) r25, sum(case when ano = 2026 then receita_liquida end) r26
      from ${catalogo}.gold_ai.comparativo_ano_anterior where mes between date'2026-01-01' and date'2026-11-01') c,
     (select sum(receita_liquida) r25 from ${catalogo}.gold_ai.vendas where data_venda between date'2025-01-01' and date'2025-11-30') v
where abs(c.r25 - v.r25) > 0.01;
