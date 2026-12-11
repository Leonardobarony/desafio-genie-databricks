-- Objetivo: schema baseline, cópia das tabelas gold SEM comentários, PK, FK nem tags.
-- Serve à rodada R0 do benchmark: o Genie lê esses metadados sozinho, e a primeira
-- rodada sairia inflada se estivessem presentes.
-- Uso: python tools/sql.py src/05_governanca/baseline.sql

create or replace table ${catalogo}.baseline.dim_data as select * from ${catalogo}.gold.dim_data;
create or replace table ${catalogo}.baseline.dim_regiao as select * from ${catalogo}.gold.dim_regiao;
create or replace table ${catalogo}.baseline.dim_produto as select * from ${catalogo}.gold.dim_produto;
create or replace table ${catalogo}.baseline.dim_canal as select * from ${catalogo}.gold.dim_canal;
create or replace table ${catalogo}.baseline.dim_cliente as select * from ${catalogo}.gold.dim_cliente;
create or replace table ${catalogo}.baseline.fato_vendas as select * from ${catalogo}.gold.fato_vendas;
create or replace table ${catalogo}.baseline.fato_metas as select * from ${catalogo}.gold.fato_metas;
create or replace table ${catalogo}.baseline.fato_chamados as select * from ${catalogo}.gold.fato_chamados;
