-- Objetivo: os 6 objetos que o Genie enxerga, com nomes de negócio e sem dados pessoais.
-- Entrada: gold. Pode rodar várias vezes.
-- Uso: python tools/sql.py src/05_governanca/gold_ai.sql

create or replace view ${catalogo}.gold_ai.vendas (
  id_venda comment 'Código do item de venda',
  id_pedido comment 'Código do pedido. Número de pedidos é a contagem distinta desta coluna',
  data_venda comment 'Data da venda',
  ano comment 'Ano da venda',
  trimestre comment 'Trimestre da venda, de 1 a 4',
  mes comment 'Mês da venda, de 1 a 12',
  id_produto comment 'Código do produto vendido',
  produto comment 'Nome do produto vendido',
  linha comment 'Linha de produto: refrigeração, lavanderia, cocção ou portáteis',
  canal comment 'Nome do canal de venda',
  tipo_canal comment 'Tipo de canal: varejista, e-commerce próprio ou revenda',
  uf comment 'Estado do cliente na data da venda',
  regiao comment 'Região do cliente na data da venda: Norte, Nordeste, Centro-Oeste, Sudeste ou Sul',
  segmento_cliente comment 'Segmento do cliente na data da venda',
  unidades comment 'Unidades vendidas',
  receita_bruta comment 'Quantidade vezes preço praticado, em reais',
  descontos comment 'Descontos concedidos, em reais',
  devolucoes comment 'Valor devolvido, em reais',
  impostos comment 'Impostos, em reais',
  receita_liquida comment 'Receita bruta menos descontos, devoluções e impostos, em reais. Também chamada de faturamento líquido'
)
comment 'Vendas concluídas, um registro por item. Vendas canceladas não entram. Dados até 30/11/2026'
as
select
  f.id_venda, f.id_pedido, f.data_venda,
  year(f.data_venda), quarter(f.data_venda), month(f.data_venda),
  p.id_produto, p.nome, p.linha,
  c.nome, c.tipo,
  r.uf, r.regiao, cl.segmento,
  f.quantidade, f.receita_bruta, f.valor_desconto, f.valor_devolucao, f.valor_impostos, f.receita_liquida
from ${catalogo}.gold.fato_vendas f
join ${catalogo}.gold.dim_produto p on p.id_produto = f.id_produto
join ${catalogo}.gold.dim_canal c on c.id_canal = f.id_canal
join ${catalogo}.gold.dim_cliente cl on cl.sk_cliente = f.sk_cliente
join ${catalogo}.gold.dim_regiao r on r.uf = cl.uf
where f.status = 'concluida';

create or replace view ${catalogo}.gold_ai.metas_realizado (
  mes comment 'Primeiro dia do mês',
  ano comment 'Ano',
  trimestre comment 'Trimestre, de 1 a 4',
  regiao comment 'Região do Brasil',
  linha comment 'Linha de produto',
  valor_meta comment 'Meta de receita líquida, em reais',
  receita_liquida comment 'Receita líquida realizada no mês, região e linha, em reais; zero se não houve venda',
  atingimento comment 'Receita líquida dividida pela meta; 1.0 significa 100%. Para somar períodos, divida as somas, não tire a média desta coluna'
)
comment 'Meta e realizado por mês, região e linha de produto'
as
with realizado as (
  select cast(date_trunc('MONTH', data_venda) as date) as mes, regiao, linha, sum(receita_liquida) as receita_liquida
  from ${catalogo}.gold_ai.vendas
  group by all
)
select
  m.mes, year(m.mes), quarter(m.mes), m.regiao, m.linha, m.valor_meta,
  coalesce(r.receita_liquida, 0),
  coalesce(r.receita_liquida, 0) / m.valor_meta
from ${catalogo}.gold.fato_metas m
left join realizado r on r.mes = m.mes and r.regiao = m.regiao and r.linha = m.linha;

create or replace view ${catalogo}.gold_ai.assistencia_tecnica (
  id_chamado comment 'Código do chamado de assistência técnica',
  data_abertura comment 'Data de abertura do chamado',
  data_fechamento comment 'Data de encerramento; vazia se ainda não fechado',
  tipo_defeito comment 'Defeito relatado',
  status comment 'Situação do chamado: aberto, em_andamento ou fechado',
  em_garantia comment 'Verdadeiro se aberto até 12 meses após a venda',
  id_venda comment 'Item de venda que originou o chamado',
  data_venda comment 'Data da venda que originou o chamado',
  produto comment 'Nome do produto',
  linha comment 'Linha de produto: refrigeração, lavanderia, cocção ou portáteis',
  canal comment 'Canal onde o produto foi vendido',
  tipo_canal comment 'Tipo de canal: varejista, e-commerce próprio ou revenda',
  regiao comment 'Região do cliente na data da venda'
)
comment 'Chamados de assistência técnica (SAC técnico), um registro por chamado, com a venda de origem'
as
select
  ch.id_chamado, ch.data_abertura, ch.data_fechamento, ch.tipo_defeito, ch.status, ch.em_garantia,
  ch.id_venda, f.data_venda, p.nome, p.linha, c.nome, c.tipo, r.regiao
from ${catalogo}.gold.fato_chamados ch
join ${catalogo}.gold.fato_vendas f on f.id_venda = ch.id_venda
join ${catalogo}.gold.dim_produto p on p.id_produto = f.id_produto
join ${catalogo}.gold.dim_canal c on c.id_canal = f.id_canal
join ${catalogo}.gold.dim_cliente cl on cl.sk_cliente = f.sk_cliente
join ${catalogo}.gold.dim_regiao r on r.uf = cl.uf;

create or replace view ${catalogo}.gold_ai.produtos (
  id_produto comment 'Código único do produto',
  produto comment 'Nome do produto',
  linha comment 'Linha de produto: refrigeração, lavanderia, cocção ou portáteis',
  preco_lista comment 'Preço de tabela em reais'
)
comment 'Cadastro de produtos, um registro por produto, com ou sem venda. Use para contar produtos'
as
select id_produto, nome, linha, preco_lista from ${catalogo}.gold.dim_produto;

create or replace view ${catalogo}.gold_ai.comparativo_ano_anterior (
  mes comment 'Primeiro dia do mês',
  ano comment 'Ano do mês',
  linha comment 'Linha de produto',
  regiao comment 'Região do cliente na data da venda',
  canal comment 'Nome do canal de venda',
  tipo_canal comment 'Tipo de canal: varejista, e-commerce próprio ou revenda',
  receita_liquida comment 'Receita líquida do mês, em reais',
  receita_liquida_ano_anterior comment 'Receita líquida do MESMO mês um ano antes, em reais; zero se não houve venda',
  unidades comment 'Unidades vendidas no mês',
  unidades_ano_anterior comment 'Unidades vendidas no MESMO mês um ano antes; zero se não houve venda'
)
comment 'Comparação de cada mês com o mesmo mês do ano anterior, por linha, região e canal. Para comparar períodos, filtre os meses desejados e some as duas colunas: elas cobrem exatamente os mesmos meses. Os dados começam em 12/2024, então só compare 2026 com 2025'
as
with mensal as (
  select cast(date_trunc('MONTH', data_venda) as date) as mes, linha, regiao, canal, tipo_canal,
         sum(receita_liquida) as receita, sum(unidades) as unidades
  from ${catalogo}.gold_ai.vendas
  group by all
),
chaves as (
  select mes, linha, regiao, canal, tipo_canal from mensal
  union
  select add_months(mes, 12), linha, regiao, canal, tipo_canal from mensal
  where add_months(mes, 12) <= (select max(mes) from mensal)
)
select
  k.mes, year(k.mes), k.linha, k.regiao, k.canal, k.tipo_canal,
  coalesce(a.receita, 0), coalesce(p.receita, 0),
  coalesce(a.unidades, 0), coalesce(p.unidades, 0)
from chaves k
left join mensal a on a.mes = k.mes and a.linha = k.linha and a.regiao = k.regiao and a.canal = k.canal and a.tipo_canal = k.tipo_canal
left join mensal p on p.mes = add_months(k.mes, -12) and p.linha = k.linha and p.regiao = k.regiao and p.canal = k.canal and p.tipo_canal = k.tipo_canal;

create or replace view ${catalogo}.gold_ai.mv_comercial
with metrics
language yaml
as $$
version: 1.1
comment: "Métricas comerciais. Atingimento de meta só faz sentido por mês, trimestre, ano, região e linha"
source: |-
  select data_venda as data, regiao, linha, produto, canal, tipo_canal, segmento_cliente,
         id_pedido, unidades, receita_liquida, cast(null as decimal(14,2)) as valor_meta
  from ${catalogo}.gold_ai.vendas
  union all
  select mes, regiao, linha, null, null, null, null, null, null, null, valor_meta
  from ${catalogo}.gold.fato_metas
dimensions:
  - name: data
    expr: data
    comment: "Data da venda (nas metas, primeiro dia do mês)"
  - name: mes
    expr: cast(date_trunc('MONTH', data) as date)
    comment: "Primeiro dia do mês"
  - name: ano
    expr: year(data)
    comment: "Ano"
  - name: trimestre
    expr: quarter(data)
    comment: "Trimestre, de 1 a 4"
  - name: regiao
    expr: regiao
    comment: "Região do Brasil"
  - name: linha
    expr: linha
    comment: "Linha de produto"
  - name: produto
    expr: produto
    comment: "Nome do produto. Não há meta por produto"
  - name: canal
    expr: canal
    comment: "Nome do canal de venda. Não há meta por canal"
  - name: tipo_canal
    expr: tipo_canal
    comment: "Tipo de canal. Não há meta por tipo de canal"
  - name: segmento_cliente
    expr: segmento_cliente
    comment: "Segmento do cliente. Não há meta por segmento"
measures:
  - name: receita_liquida
    expr: sum(receita_liquida)
    comment: "Receita bruta menos descontos, devoluções e impostos, em reais, sem vendas canceladas"
    display_name: Receita líquida
    format:
      type: currency
      currency_code: BRL
      decimal_places:
        type: exact
        places: 2
    synonyms:
      - "faturamento líquido"
      - "faturamento"
      - "receita"
      - "vendas líquidas"
  - name: pedidos
    expr: count(distinct id_pedido)
    comment: "Número de pedidos distintos"
    display_name: Pedidos
    format:
      type: number
      decimal_places:
        type: exact
        places: 0
    synonyms:
      - "número de pedidos"
      - "quantidade de pedidos"
      - "compras"
  - name: unidades
    expr: sum(unidades)
    comment: "Unidades vendidas"
    display_name: Unidades vendidas
    format:
      type: number
      decimal_places:
        type: exact
        places: 0
    synonyms:
      - "volume de vendas"
      - "quantidade vendida"
      - "peças vendidas"
  - name: ticket_medio
    expr: try_divide(sum(receita_liquida), count(distinct id_pedido))
    comment: "Receita líquida dividida pelo número de pedidos, em reais"
    display_name: Ticket médio
    format:
      type: currency
      currency_code: BRL
      decimal_places:
        type: exact
        places: 2
    synonyms:
      - "ticket"
      - "valor médio por pedido"
  - name: meta
    expr: sum(valor_meta)
    comment: "Meta de receita líquida, em reais"
    display_name: Meta de receita
    format:
      type: currency
      currency_code: BRL
      decimal_places:
        type: exact
        places: 2
    synonyms:
      - "meta"
      - "meta comercial"
      - "meta de vendas"
  - name: atingimento_meta
    expr: try_divide(sum(receita_liquida), sum(valor_meta))
    comment: "Receita líquida dividida pela meta; 1.0 significa 100%"
    display_name: Atingimento de meta
    format:
      type: percentage
      decimal_places:
        type: exact
        places: 1
    synonyms:
      - "percentual da meta"
      - "% da meta"
      - "cumprimento da meta"
$$;

create or replace view ${catalogo}.gold_ai.mv_pos_venda
with metrics
language yaml
as $$
version: 1.1
comment: "Métricas de pós-venda. A taxa de acionamento usa o período da VENDA; vendas recentes têm taxa naturalmente menor"
source: |-
  select data_venda, cast(null as date) as data_abertura, regiao, linha, produto, canal, tipo_canal,
         unidades, cast(null as string) as id_chamado, cast(null as boolean) as em_garantia
  from ${catalogo}.gold_ai.vendas
  union all
  select a.data_venda, a.data_abertura, a.regiao, a.linha, a.produto, a.canal, a.tipo_canal,
         null, a.id_chamado, a.em_garantia
  from ${catalogo}.gold_ai.assistencia_tecnica a
  left semi join ${catalogo}.gold_ai.vendas v on v.id_venda = a.id_venda
dimensions:
  - name: data_venda
    expr: data_venda
    comment: "Data da venda. Use para a taxa de acionamento"
  - name: ano_venda
    expr: year(data_venda)
    comment: "Ano da venda"
  - name: data_abertura
    expr: data_abertura
    comment: "Data de abertura do chamado. Não use com unidades nem com a taxa"
  - name: ano_abertura
    expr: year(data_abertura)
    comment: "Ano de abertura do chamado. Não use com unidades nem com a taxa"
  - name: regiao
    expr: regiao
    comment: "Região do cliente na data da venda"
  - name: linha
    expr: linha
    comment: "Linha de produto"
  - name: produto
    expr: produto
    comment: "Nome do produto"
  - name: canal
    expr: canal
    comment: "Nome do canal de venda"
  - name: tipo_canal
    expr: tipo_canal
    comment: "Tipo de canal"
measures:
  - name: chamados
    expr: count(id_chamado)
    comment: "Número de chamados de assistência técnica"
    display_name: Chamados
    format:
      type: number
      decimal_places:
        type: exact
        places: 0
    synonyms:
      - "assistências"
      - "chamados técnicos"
      - "SAC técnico"
      - "chamados de assistência"
  - name: chamados_em_garantia
    expr: count(id_chamado) filter (where em_garantia)
    comment: "Chamados abertos até 12 meses após a venda"
    display_name: Chamados em garantia
    format:
      type: number
      decimal_places:
        type: exact
        places: 0
    synonyms:
      - "acionamentos de garantia"
      - "garantias acionadas"
  - name: unidades_vendidas
    expr: sum(unidades)
    comment: "Unidades vendidas"
    display_name: Unidades vendidas
    format:
      type: number
      decimal_places:
        type: exact
        places: 0
    synonyms:
      - "volume de vendas"
      - "quantidade vendida"
      - "peças vendidas"
  - name: taxa_acionamento_garantia
    expr: try_divide(count(id_chamado) filter (where em_garantia), sum(unidades))
    comment: "Chamados em garantia divididos pelas unidades vendidas; 0.05 significa 5%"
    display_name: Taxa de acionamento de garantia
    format:
      type: percentage
      decimal_places:
        type: exact
        places: 1
    synonyms:
      - "taxa de garantia"
      - "índice de acionamento"
      - "percentual de garantia"
$$;
