-- P2. Produtos cadastrados na linha de lavanderia, com ou sem venda
select count(*) as produtos
from ${catalogo}.gold.dim_produto
where linha = 'lavanderia'
