-- Fotografia de contagens e somas, para comparar antes e depois de uma execução.
select entidade, linhas_bronze, linhas_validas, linhas_quarentena, duplicatas_removidas
from ${catalogo}.silver.reconciliacao order by entidade;

select
  (select sum(quantidade * preco_unitario) from ${catalogo}.silver.vendas) as receita_bruta,
  (select sum(quantidade) from ${catalogo}.silver.vendas) as unidades,
  (select sum(valor_meta) from ${catalogo}.silver.metas) as metas,
  (select count(*) from ${catalogo}.silver.clientes_historico) as versoes_cliente;
