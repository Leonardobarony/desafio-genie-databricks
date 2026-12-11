-- Critério de aceite 5: nada sem comentário em silver, gold e gold_ai. Volta SEM linhas quando passa.
select table_schema, table_name from ${catalogo}.information_schema.tables
where table_schema in ('silver', 'gold', 'gold_ai')
  and table_name not like '\\_\\_%' and coalesce(trim(comment), '') = ''
order by 1, 2;

select table_schema, table_name, column_name from ${catalogo}.information_schema.columns
where table_schema in ('silver', 'gold', 'gold_ai')
  and table_name not like '\\_\\_%' and coalesce(trim(comment), '') = ''
order by 1, 2, 3;

-- a consulta acima só vale se os objetos existem
select table_schema, count(*) as objetos from ${catalogo}.information_schema.tables
where table_schema in ('silver', 'gold', 'gold_ai') and table_name not like '\\_\\_%'
group by table_schema
having (table_schema = 'silver' and count(*) <> 16)
    or (table_schema = 'gold' and count(*) <> 8)
    or (table_schema = 'gold_ai' and count(*) <> 6);
