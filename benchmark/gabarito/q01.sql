-- P1. Chamados abertos em outubro de 2026
select count(*) as chamados
from ${catalogo}.gold.fato_chamados
where data_abertura between date'2026-10-01' and date'2026-10-31'
