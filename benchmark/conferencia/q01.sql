-- Q1: chamados abertos em outubro de 2026 (todos, dentro ou fora da garantia)
select count(*) as chamados
from ${catalogo}.silver.chamados
where data_abertura between date'2026-10-01' and date'2026-10-31'
