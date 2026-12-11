-- Q2: produtos cadastrados na linha de lavanderia (com ou sem venda)
select count(*) as produtos
from ${catalogo}.silver.produtos
where linha = 'lavanderia'
