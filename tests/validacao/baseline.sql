-- A baseline não pode ter metadado nenhum. Cada consulta volta SEM linhas quando passa.

select table_name from ${catalogo}.information_schema.tables
where table_schema = 'baseline' and coalesce(trim(comment), '') <> '';

select table_name, column_name from ${catalogo}.information_schema.columns
where table_schema = 'baseline' and coalesce(trim(comment), '') <> '';

select table_name, constraint_type from ${catalogo}.information_schema.table_constraints
where table_schema = 'baseline';

select table_name, tag_name from ${catalogo}.information_schema.table_tags where schema_name = 'baseline';
select table_name, column_name, tag_name from ${catalogo}.information_schema.column_tags where schema_name = 'baseline';

-- as 8 tabelas existem e têm as mesmas linhas da gold
select count(*) as tabelas from ${catalogo}.information_schema.tables where table_schema = 'baseline' having count(*) <> 8;
select 'fato_vendas' as tabela where (select count(*) from ${catalogo}.baseline.fato_vendas) <> (select count(*) from ${catalogo}.gold.fato_vendas);
select 'fato_chamados' as tabela where (select count(*) from ${catalogo}.baseline.fato_chamados) <> (select count(*) from ${catalogo}.gold.fato_chamados);
select 'fato_metas' as tabela where (select count(*) from ${catalogo}.baseline.fato_metas) <> (select count(*) from ${catalogo}.gold.fato_metas);
select 'dim_cliente' as tabela where (select count(*) from ${catalogo}.baseline.dim_cliente) <> (select count(*) from ${catalogo}.gold.dim_cliente);
