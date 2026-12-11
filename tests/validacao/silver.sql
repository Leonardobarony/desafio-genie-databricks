-- Validações da silver. Cada consulta volta SEM linhas quando passa.

-- a) as 7 entidades estão na reconciliação
select count(*) as entidades from ${catalogo}.silver.reconciliacao having count(*) <> 7;

-- a) bronze = válidas + quarentena + duplicatas (critério de aceite 3)
select * from ${catalogo}.silver.reconciliacao
where linhas_bronze <> linhas_validas + linhas_quarentena + duplicatas_removidas
   or linhas_bronze = 0 or duplicatas_removidas < 0;

-- b) cada sujeira que vai para a quarentena aparece contada (critério de aceite 4)
with motivos as (
  select 'vendas' as entidade, motivo_quarentena from ${catalogo}.silver.quarentena_vendas
  union all select 'chamados', motivo_quarentena from ${catalogo}.silver.quarentena_chamados
  union all select 'produtos', motivo_quarentena from ${catalogo}.silver.quarentena_produtos
  union all select 'clientes', motivo_quarentena from ${catalogo}.silver.quarentena_clientes
),
obtido as (select distinct entidade, explode(split(motivo_quarentena, ', ')) as motivo from motivos),
esperado(entidade, motivo) as (values
  ('vendas', 'chaves_preenchidas'), ('vendas', 'produto_existente'), ('vendas', 'data_valida'),
  ('vendas', 'quantidade_positiva'), ('vendas', 'preco_positivo'),
  ('chamados', 'chaves_preenchidas'), ('chamados', 'venda_existente'), ('chamados', 'status_valido'),
  ('chamados', 'abertura_apos_venda'), ('chamados', 'data_abertura_valida'),
  ('produtos', 'linha_valida'), ('clientes', 'uf_valida')
)
select * from esperado left anti join obtido using (entidade, motivo);

-- b) duplicatas removidas onde o PRD as prevê
select * from ${catalogo}.silver.reconciliacao
where entidade in ('vendas', 'clientes', 'metas') and duplicatas_removidas = 0;

-- b) grafias padronizadas e nulos preenchidos
select 'linha de produto fora do padrão' as problema, linha from ${catalogo}.silver.produtos
where linha not in ('refrigeração', 'lavanderia', 'cocção', 'portáteis');
select 'tipo de canal fora do padrão' as problema, tipo from ${catalogo}.silver.canais
where tipo not in ('varejista', 'e-commerce próprio', 'revenda');
select 'nulo não preenchido' as problema
where (select count(*) from ${catalogo}.silver.produtos where nome = 'Não informado') = 0
   or (select count(*) from ${catalogo}.silver.clientes where 'Não informado' in (segmento, cidade)) = 0;

-- b) só os 2 produtos fora do domínio foram barrados
select count(*) as produtos_validos from ${catalogo}.silver.produtos having count(*) <> 200;

-- c) chave duplicada na silver
select 'vendas' as entidade, id_venda as chave from ${catalogo}.silver.vendas group by id_venda having count(*) > 1;
select 'chamados' as entidade, id_chamado from ${catalogo}.silver.chamados group by id_chamado having count(*) > 1;
select 'clientes' as entidade, id_cliente from ${catalogo}.silver.clientes group by id_cliente, atualizado_em having count(*) > 1;
select 'metas' as entidade, regiao from ${catalogo}.silver.metas group by mes, regiao, linha having count(*) > 1;

-- d) quarentena sem motivo ou sem arquivo de origem
select 'vendas' as entidade from ${catalogo}.silver.quarentena_vendas
where coalesce(motivo_quarentena, '') = '' or _arquivo_origem is null limit 5;
select 'chamados' as entidade from ${catalogo}.silver.quarentena_chamados
where coalesce(motivo_quarentena, '') = '' or _arquivo_origem is null limit 5;

-- e) data impossível não entra como válida (Review Focus 5)
select 'vendas' as entidade from ${catalogo}.silver.vendas
where data_venda is null or data_venda not between date'2024-12-01' and date'2026-11-30' limit 5;
select 'chamados' as entidade from ${catalogo}.silver.chamados
where data_abertura is null or data_abertura not between date'2024-12-01' and date'2026-11-30' limit 5;

-- f) histórico: uma versão atual por cliente e nenhum cliente de fora
select id_cliente from ${catalogo}.silver.clientes_historico where __END_AT is null group by id_cliente having count(*) > 1;
select id_cliente from ${catalogo}.silver.clientes
left anti join (select id_cliente from ${catalogo}.silver.clientes_historico where __END_AT is null) using (id_cliente) limit 5;
