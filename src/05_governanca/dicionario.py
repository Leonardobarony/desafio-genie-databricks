"""Dicionário de dados: comentários, tipos e chaves de silver e gold.

Objetivo: metadado declarado na própria definição das tabelas do pipeline
(um ALTER posterior poderia ser sobrescrito na execução seguinte).
Não usa Spark, para poder ser testado na máquina local.
"""

TABELAS: dict[str, str] = {}
COMENTARIOS: dict[str, dict[str, str]] = {}


def _registrar(nome: str, descricao: str, colunas: dict[str, str]) -> None:
    TABELAS[nome] = descricao
    COMENTARIOS[nome] = colunas


# ---------------------------------------------------------------- silver
_CARGA = {
    "_arquivo_origem": "Caminho do arquivo de onde o registro veio",
    "_data_carga": "Momento em que o registro foi carregado na bronze",
}

_SILVER = {
    "regioes": ("Unidades da federação e a região de cada uma", {
        "uf": "Sigla da unidade da federação, 2 letras",
        "estado": "Nome do estado por extenso",
        "regiao": "Região do Brasil: Norte, Nordeste, Centro-Oeste, Sudeste ou Sul",
    }),
    "produtos": ("Cadastro de produtos padronizado", {
        "id_produto": "Código único do produto",
        "nome": "Nome comercial do produto; 'Não informado' quando ausente na origem",
        "linha": "Linha de produto: refrigeração, lavanderia, cocção ou portáteis",
        "preco_lista": "Preço de tabela em reais",
    }),
    "canais": ("Canais de venda padronizados", {
        "id_canal": "Código único do canal de venda",
        "nome": "Nome do canal de venda",
        "tipo": "Tipo de canal: varejista, e-commerce próprio ou revenda",
    }),
    "clientes": ("Versões válidas do cadastro de clientes, sem dados de identificação pessoal", {
        "id_cliente": "Código interno do cliente",
        "segmento": "Segmento do cliente: residencial, pequeno negócio, corporativo ou Não informado",
        "cidade": "Cidade do cliente; 'Não informado' quando ausente na origem",
        "uf": "Sigla do estado do cliente nesta versão do cadastro",
        "atualizado_em": "Momento a partir do qual esta versão do cadastro vale",
    }),
    "metas": ("Metas comerciais de receita líquida por mês, região e linha", {
        "mes": "Primeiro dia do mês a que a meta se refere",
        "regiao": "Região do Brasil da meta",
        "linha": "Linha de produto da meta",
        "valor_meta": "Meta de receita líquida em reais",
    }),
    "vendas": ("Itens de venda válidos, concluídos ou cancelados", {
        "id_venda": "Código único do item de venda",
        "id_pedido": "Código do pedido; um pedido pode ter vários itens",
        "data_venda": "Data em que a venda foi feita",
        "id_cliente": "Código do cliente que comprou",
        "id_produto": "Código do produto vendido",
        "id_canal": "Código do canal onde a venda ocorreu",
        "quantidade": "Unidades vendidas no item",
        "preco_unitario": "Preço praticado por unidade, em reais",
        "valor_desconto": "Desconto total do item, em reais",
        "valor_devolucao": "Valor devolvido do item, em reais",
        "valor_impostos": "Impostos do item, em reais",
        "status": "Situação da venda: concluida ou cancelada",
    }),
    "chamados": ("Chamados de assistência técnica válidos", {
        "id_chamado": "Código único do chamado de assistência técnica",
        "id_venda": "Item de venda que originou o chamado",
        "data_abertura": "Data em que o chamado foi aberto",
        "data_fechamento": "Data de encerramento; vazia enquanto o chamado não é fechado",
        "tipo_defeito": "Defeito relatado pelo cliente",
        "status": "Situação do chamado: aberto, em_andamento ou fechado",
    }),
}

for _entidade, (_descricao, _colunas) in _SILVER.items():
    _registrar(f"silver.{_entidade}", _descricao, {**_colunas, **_CARGA})
    _registrar(
        f"silver.quarentena_{_entidade}",
        f"Registros de {_entidade} reprovados nas regras de qualidade, como chegaram",
        {
            **{c: f"{d} (texto original, sem tratamento)" for c, d in _colunas.items()},
            "motivo_quarentena": "Nomes das regras de qualidade que o registro não cumpriu",
            "_arquivo_origem": _CARGA["_arquivo_origem"],
        },
    )

_registrar("silver.clientes_historico", "Histórico de segmento, cidade e UF de cada cliente (SCD tipo 2)", {
    **_SILVER["clientes"][1],
    "__START_AT": "Início da validade desta versão do cadastro",
    "__END_AT": "Fim da validade desta versão; vazio na versão atual",
})

_registrar("silver.reconciliacao", "Conferência por entidade: bronze = válidas + quarentena + duplicatas", {
    "entidade": "Nome da entidade conferida",
    "linhas_bronze": "Linhas recebidas na camada bronze",
    "linhas_validas": "Linhas aprovadas e sem duplicata na silver",
    "linhas_quarentena": "Linhas reprovadas nas regras de qualidade",
    "duplicatas_removidas": "Linhas aprovadas descartadas por repetirem a chave",
})

# colunas da silver que não são texto
_TIPOS = {
    "preco_lista": "DECIMAL(14,2)", "valor_meta": "DECIMAL(14,2)", "preco_unitario": "DECIMAL(14,2)",
    "valor_desconto": "DECIMAL(14,2)", "valor_devolucao": "DECIMAL(14,2)", "valor_impostos": "DECIMAL(14,2)",
    "quantidade": "INT", "mes": "DATE", "data_venda": "DATE", "data_abertura": "DATE",
    "data_fechamento": "DATE", "atualizado_em": "TIMESTAMP", "_data_carga": "TIMESTAMP",
    "linhas_bronze": "BIGINT", "linhas_validas": "BIGINT", "linhas_quarentena": "BIGINT",
    "duplicatas_removidas": "BIGINT",
}


def esquema_silver(tabela: str) -> str:
    """Schema em SQL na ordem das colunas. Na quarentena tudo é texto, como chegou."""
    em_texto = tabela.startswith("silver.quarentena_")
    colunas = [(c, "STRING" if em_texto else _TIPOS.get(c, "STRING")) for c in COMENTARIOS[tabela]]
    return ddl(colunas, COMENTARIOS[tabela])


# ---------------------------------------------------------------- gold
# tabela: (descrição, [(coluna, tipo, comentário)], chave primária, {coluna: "tabela(coluna)"})
ESQUEMA_GOLD = {
    "dim_data": ("Calendário, um registro por dia de 01/12/2024 a 30/11/2026", [
        ("data", "DATE", "Dia do calendário"),
        ("ano", "INT", "Ano com quatro dígitos"),
        ("trimestre", "INT", "Trimestre do ano, de 1 a 4"),
        ("mes", "INT", "Número do mês, de 1 a 12"),
        ("nome_mes", "STRING", "Nome do mês em português"),
        ("inicio_mes", "DATE", "Primeiro dia do mês"),
    ], ["data"], {}),
    "dim_regiao": ("Estados e suas regiões, um registro por UF", [
        ("uf", "STRING", "Sigla da unidade da federação"),
        ("estado", "STRING", "Nome do estado por extenso"),
        ("regiao", "STRING", "Região do Brasil: Norte, Nordeste, Centro-Oeste, Sudeste ou Sul"),
    ], ["uf"], {}),
    "dim_produto": ("Produtos, um registro por produto", [
        ("id_produto", "STRING", "Código único do produto"),
        ("nome", "STRING", "Nome comercial do produto"),
        ("linha", "STRING", "Linha de produto: refrigeração, lavanderia, cocção ou portáteis"),
        ("preco_lista", "DECIMAL(14,2)", "Preço de tabela em reais"),
    ], ["id_produto"], {}),
    "dim_canal": ("Canais de venda, um registro por canal", [
        ("id_canal", "STRING", "Código único do canal de venda"),
        ("nome", "STRING", "Nome do canal de venda"),
        ("tipo", "STRING", "Tipo de canal: varejista, e-commerce próprio ou revenda"),
    ], ["id_canal"], {}),
    "dim_cliente": ("Clientes com histórico, um registro por versão do cadastro", [
        ("sk_cliente", "STRING", "Chave da versão do cliente"),
        ("id_cliente", "STRING", "Código interno do cliente, igual em todas as versões"),
        ("segmento", "STRING", "Segmento do cliente nesta versão"),
        ("cidade", "STRING", "Cidade do cliente nesta versão"),
        ("uf", "STRING", "Estado do cliente nesta versão"),
        ("valido_de", "DATE", "Primeiro dia em que a versão vale"),
        ("valido_ate", "DATE", "Dia em que a versão deixa de valer; vazio na versão atual"),
        ("versao_atual", "BOOLEAN", "Verdadeiro para a versão vigente do cadastro"),
    ], ["sk_cliente"], {"uf": "dim_regiao(uf)"}),
    "fato_vendas": ("Vendas, um registro por item; receita líquida de venda cancelada é zero", [
        ("id_venda", "STRING", "Código único do item de venda"),
        ("id_pedido", "STRING", "Código do pedido; conte distintos para saber o número de pedidos"),
        ("data_venda", "DATE", "Data em que a venda foi feita"),
        ("sk_cliente", "STRING", "Versão do cliente válida na data da venda"),
        ("id_produto", "STRING", "Produto vendido"),
        ("id_canal", "STRING", "Canal onde a venda ocorreu"),
        ("status", "STRING", "Situação da venda: concluida ou cancelada. Métricas consideram só concluida"),
        ("quantidade", "INT", "Unidades do item"),
        ("preco_unitario", "DECIMAL(14,2)", "Preço praticado por unidade, em reais"),
        ("valor_desconto", "DECIMAL(14,2)", "Desconto total do item, em reais"),
        ("valor_devolucao", "DECIMAL(14,2)", "Valor devolvido do item, em reais"),
        ("valor_impostos", "DECIMAL(14,2)", "Impostos do item, em reais"),
        ("receita_bruta", "DECIMAL(18,2)", "Quantidade vezes preço unitário, em reais"),
        ("receita_liquida", "DECIMAL(18,2)", "Receita bruta menos descontos, devoluções e impostos; zero se cancelada"),
    ], ["id_venda"], {
        "data_venda": "dim_data(data)",
        "sk_cliente": "dim_cliente(sk_cliente)",
        "id_produto": "dim_produto(id_produto)",
        "id_canal": "dim_canal(id_canal)",
    }),
    "fato_metas": ("Metas de receita líquida, um registro por mês, região e linha", [
        ("mes", "DATE", "Primeiro dia do mês da meta"),
        ("regiao", "STRING", "Região do Brasil da meta"),
        ("linha", "STRING", "Linha de produto da meta"),
        ("valor_meta", "DECIMAL(14,2)", "Meta de receita líquida em reais"),
    ], ["mes", "regiao", "linha"], {"mes": "dim_data(data)"}),
    "fato_chamados": ("Chamados de assistência técnica, um registro por chamado", [
        ("id_chamado", "STRING", "Código único do chamado"),
        ("id_venda", "STRING", "Item de venda que originou o chamado"),
        ("data_abertura", "DATE", "Data de abertura do chamado"),
        ("data_fechamento", "DATE", "Data de encerramento; vazia se ainda não fechado"),
        ("tipo_defeito", "STRING", "Defeito relatado pelo cliente"),
        ("status", "STRING", "Situação do chamado: aberto, em_andamento ou fechado"),
        ("dias_apos_venda", "INT", "Dias entre a venda e a abertura do chamado"),
        ("em_garantia", "BOOLEAN", "Verdadeiro se aberto até 12 meses após a data da venda"),
    ], ["id_chamado"], {"id_venda": "fato_vendas(id_venda)", "data_abertura": "dim_data(data)"}),
}

for _tabela, (_descricao, _colunas, _, _) in ESQUEMA_GOLD.items():
    _registrar(f"gold.{_tabela}", _descricao, {c: d for c, _, d in _colunas})


def ddl(colunas: list[tuple[str, str]], comentarios: dict[str, str], restricoes: list[str] = []) -> str:
    """Monta o schema em SQL, com o comentário de cada coluna."""
    partes = []
    for nome, tipo in colunas:
        texto = comentarios[nome].replace("'", "''")
        partes.append(f"{nome} {tipo} COMMENT '{texto}'")
    return ",\n".join(partes + restricoes)


def tabela_gold(tabela: str, catalogo: str) -> dict[str, str]:
    """Argumentos comment e schema (com PK e FK) para a definição no pipeline."""
    descricao, colunas, chave, estrangeiras = ESQUEMA_GOLD[tabela]
    tipos = [(c, f"{t} NOT NULL" if c in chave else t) for c, t, _ in colunas]
    restricoes = [f"CONSTRAINT pk_{tabela} PRIMARY KEY ({', '.join(chave)})"]
    for coluna, destino in estrangeiras.items():
        restricoes.append(
            f"CONSTRAINT fk_{tabela}_{coluna} FOREIGN KEY ({coluna}) REFERENCES {catalogo}.gold.{destino}"
        )
    return {"comment": descricao, "schema": ddl(tipos, COMENTARIOS[f"gold.{tabela}"], restricoes)}
