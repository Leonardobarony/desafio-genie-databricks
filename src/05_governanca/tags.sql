-- Objetivo: tags de camada, domínio e sensibilidade em silver, gold e gold_ai.
-- 'restrito' = tabelas com atributos de clientes. Uso: python tools/sql.py src/05_governanca/tags.sql

alter materialized view ${catalogo}.silver.regioes set tags ('camada' = 'silver', 'dominio' = 'cadastro', 'sensibilidade' = 'interno');
alter materialized view ${catalogo}.silver.quarentena_regioes set tags ('camada' = 'silver', 'dominio' = 'qualidade', 'sensibilidade' = 'interno');
alter materialized view ${catalogo}.silver.produtos set tags ('camada' = 'silver', 'dominio' = 'cadastro', 'sensibilidade' = 'interno');
alter materialized view ${catalogo}.silver.quarentena_produtos set tags ('camada' = 'silver', 'dominio' = 'qualidade', 'sensibilidade' = 'interno');
alter materialized view ${catalogo}.silver.canais set tags ('camada' = 'silver', 'dominio' = 'cadastro', 'sensibilidade' = 'interno');
alter materialized view ${catalogo}.silver.quarentena_canais set tags ('camada' = 'silver', 'dominio' = 'qualidade', 'sensibilidade' = 'interno');
alter materialized view ${catalogo}.silver.clientes set tags ('camada' = 'silver', 'dominio' = 'cadastro', 'sensibilidade' = 'restrito');
alter materialized view ${catalogo}.silver.quarentena_clientes set tags ('camada' = 'silver', 'dominio' = 'qualidade', 'sensibilidade' = 'restrito');
alter materialized view ${catalogo}.silver.metas set tags ('camada' = 'silver', 'dominio' = 'comercial', 'sensibilidade' = 'interno');
alter materialized view ${catalogo}.silver.quarentena_metas set tags ('camada' = 'silver', 'dominio' = 'qualidade', 'sensibilidade' = 'interno');
alter materialized view ${catalogo}.silver.vendas set tags ('camada' = 'silver', 'dominio' = 'comercial', 'sensibilidade' = 'interno');
alter materialized view ${catalogo}.silver.quarentena_vendas set tags ('camada' = 'silver', 'dominio' = 'qualidade', 'sensibilidade' = 'interno');
alter materialized view ${catalogo}.silver.chamados set tags ('camada' = 'silver', 'dominio' = 'pos_venda', 'sensibilidade' = 'interno');
alter materialized view ${catalogo}.silver.quarentena_chamados set tags ('camada' = 'silver', 'dominio' = 'qualidade', 'sensibilidade' = 'interno');
alter materialized view ${catalogo}.silver.reconciliacao set tags ('camada' = 'silver', 'dominio' = 'qualidade', 'sensibilidade' = 'interno');
alter streaming table ${catalogo}.silver.clientes_historico set tags ('camada' = 'silver', 'dominio' = 'cadastro', 'sensibilidade' = 'restrito');
alter materialized view ${catalogo}.gold.dim_data set tags ('camada' = 'gold', 'dominio' = 'cadastro', 'sensibilidade' = 'interno');
alter materialized view ${catalogo}.gold.dim_regiao set tags ('camada' = 'gold', 'dominio' = 'cadastro', 'sensibilidade' = 'interno');
alter materialized view ${catalogo}.gold.dim_produto set tags ('camada' = 'gold', 'dominio' = 'cadastro', 'sensibilidade' = 'interno');
alter materialized view ${catalogo}.gold.dim_canal set tags ('camada' = 'gold', 'dominio' = 'cadastro', 'sensibilidade' = 'interno');
alter materialized view ${catalogo}.gold.dim_cliente set tags ('camada' = 'gold', 'dominio' = 'cadastro', 'sensibilidade' = 'restrito');
alter materialized view ${catalogo}.gold.fato_vendas set tags ('camada' = 'gold', 'dominio' = 'comercial', 'sensibilidade' = 'interno');
alter materialized view ${catalogo}.gold.fato_metas set tags ('camada' = 'gold', 'dominio' = 'comercial', 'sensibilidade' = 'interno');
alter materialized view ${catalogo}.gold.fato_chamados set tags ('camada' = 'gold', 'dominio' = 'pos_venda', 'sensibilidade' = 'interno');
alter view ${catalogo}.gold_ai.vendas set tags ('camada' = 'gold_ai', 'dominio' = 'comercial', 'sensibilidade' = 'interno');
alter view ${catalogo}.gold_ai.metas_realizado set tags ('camada' = 'gold_ai', 'dominio' = 'comercial', 'sensibilidade' = 'interno');
alter view ${catalogo}.gold_ai.assistencia_tecnica set tags ('camada' = 'gold_ai', 'dominio' = 'pos_venda', 'sensibilidade' = 'interno');
alter view ${catalogo}.gold_ai.produtos set tags ('camada' = 'gold_ai', 'dominio' = 'cadastro', 'sensibilidade' = 'interno');
alter view ${catalogo}.gold_ai.comparativo_ano_anterior set tags ('camada' = 'gold_ai', 'dominio' = 'comercial', 'sensibilidade' = 'interno');
alter view ${catalogo}.gold_ai.mv_comercial set tags ('camada' = 'gold_ai', 'dominio' = 'comercial', 'sensibilidade' = 'interno');
alter view ${catalogo}.gold_ai.mv_pos_venda set tags ('camada' = 'gold_ai', 'dominio' = 'pos_venda', 'sensibilidade' = 'interno');
