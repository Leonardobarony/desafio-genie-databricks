"""Regras da camada silver, em expressões SQL.

Objetivo: um só lugar para padronização, regras de qualidade e chaves.
Não usa Spark, para poder ser testado na máquina local.

PADRONIZACAO[entidade] = {coluna: expressão sobre o texto da bronze}
REGRAS[entidade]       = {nome da expectation: condição que o registro válido cumpre}
CHAVES[entidade]       = colunas que identificam duplicata

Cada problema dispara só a sua regra. Por isso as regras de referência aceitam
chave nula (que já é pega por chaves_preenchidas).
"""

# referenciadas antes de quem as referencia
ORDEM = ["regioes", "produtos", "canais", "clientes", "metas", "vendas", "chamados"]

LINHAS = "('refrigeração', 'lavanderia', 'cocção', 'portáteis')"
REGIOES = "('Norte', 'Nordeste', 'Centro-Oeste', 'Sudeste', 'Sul')"
UFS = (
    "('AC','AL','AP','AM','BA','CE','DF','ES','GO','MA','MT','MS','MG','PA','PB','PR',"
    "'PE','PI','RJ','RN','RS','RO','RR','SC','SP','SE','TO')"
)


def _texto(coluna):
    return f"nullif(trim({coluna}), '')"


def _data(coluna):
    """Aceita ISO, dd/mm/aaaa e aaaammdd. O que não converte vira nulo."""
    formatos = ("yyyy-MM-dd", "dd/MM/yyyy", "yyyyMMdd")
    tentativas = ", ".join(f"try_to_timestamp(trim({coluna}), '{f}')" for f in formatos)
    return f"cast(coalesce({tentativas}) as date)"


def _ou_nao_informado(coluna):
    return f"coalesce({_texto(coluna)}, 'Não informado')"


def _sem_acento(coluna):
    return f"translate(lower(trim({coluna})), 'çãáó', 'caao')"


def _linha(coluna):
    s = _sem_acento(coluna)
    return (
        f"case {s} when 'refrigeracao' then 'refrigeração' when 'lavanderia' then 'lavanderia' "
        f"when 'coccao' then 'cocção' when 'portateis' then 'portáteis' else {_texto(coluna)} end"
    )


def _tipo_canal(coluna):
    s = _sem_acento(coluna)
    return (
        f"case when {s} in ('varejista', 'varejo') then 'varejista' "
        f"when {s} in ('e-commerce proprio', 'ecommerce proprio') then 'e-commerce próprio' "
        f"when {s} = 'revenda' then 'revenda' else {_texto(coluna)} end"
    )


def _decimal(coluna):
    return f"try_cast({coluna} as decimal(14,2))"


PADRONIZACAO = {
    "regioes": {
        "uf": f"upper({_texto('uf')})",
        "estado": _texto("estado"),
        "regiao": _texto("regiao"),
    },
    "produtos": {
        "id_produto": _texto("id_produto"),
        "nome": _ou_nao_informado("nome"),
        "linha": _linha("linha"),
        "preco_lista": _decimal("preco_lista"),
    },
    "canais": {
        "id_canal": _texto("id_canal"),
        "nome": _texto("nome"),
        "tipo": _tipo_canal("tipo"),
    },
    "clientes": {
        "id_cliente": _texto("id_cliente"),
        "segmento": _ou_nao_informado("segmento"),
        "cidade": _ou_nao_informado("cidade"),
        "uf": f"upper({_texto('uf')})",
        "atualizado_em": "try_cast(atualizado_em as timestamp)",
    },
    "metas": {
        "mes": _data("mes"),
        "regiao": _texto("regiao"),
        "linha": _linha("linha"),
        "valor_meta": _decimal("valor_meta"),
    },
    "vendas": {
        "id_venda": _texto("id_venda"),
        "id_pedido": _texto("id_pedido"),
        "data_venda": _data("data_venda"),
        "id_cliente": _texto("id_cliente"),
        "id_produto": _texto("id_produto"),
        "id_canal": _texto("id_canal"),
        "quantidade": "try_cast(quantidade as int)",
        "preco_unitario": _decimal("preco_unitario"),
        "valor_desconto": _decimal("valor_desconto"),
        "valor_devolucao": _decimal("valor_devolucao"),
        "valor_impostos": _decimal("valor_impostos"),
        "status": f"lower({_texto('status')})",
    },
    "chamados": {
        "id_chamado": _texto("id_chamado"),
        "id_venda": _texto("id_venda"),
        "data_abertura": _data("data_abertura"),
        "data_fechamento": _data("data_fechamento"),
        "tipo_defeito": _ou_nao_informado("tipo_defeito"),
        "status": f"lower({_texto('status')})",
    },
}

# colunas iniciadas por "_ref_" vêm dos joins feitos em silver.py
REGRAS = {
    "regioes": {
        "chaves_preenchidas": "uf is not null",
        "uf_valida": f"uf is null or uf in {UFS}",
        "regiao_valida": f"regiao in {REGIOES}",
    },
    "produtos": {
        "chaves_preenchidas": "id_produto is not null",
        "linha_valida": f"linha in {LINHAS}",
        "preco_valido": "preco_lista > 0",
    },
    "canais": {
        "chaves_preenchidas": "id_canal is not null",
        "tipo_valido": "tipo in ('varejista', 'e-commerce próprio', 'revenda')",
    },
    "clientes": {
        "chaves_preenchidas": "id_cliente is not null",
        "uf_valida": f"uf in {UFS}",
        "data_atualizacao_valida": "atualizado_em is not null",
    },
    "metas": {
        "chaves_preenchidas": "regiao is not null and linha is not null",
        "data_valida": "mes is not null",
        "regiao_valida": f"regiao is null or regiao in {REGIOES}",
        "linha_valida": f"linha is null or linha in {LINHAS}",
        "valor_positivo": "valor_meta > 0",
    },
    "vendas": {
        "chaves_preenchidas": (
            "id_venda is not null and id_pedido is not null and id_cliente is not null "
            "and id_produto is not null and id_canal is not null"
        ),
        "data_valida": "data_venda is not null",
        "quantidade_positiva": "quantidade > 0",
        "preco_positivo": "preco_unitario > 0",
        "status_valido": "status in ('concluida', 'cancelada')",
        "produto_existente": "id_produto is null or _ref_produto is not null",
        "cliente_existente": "id_cliente is null or _ref_cliente is not null",
        "canal_existente": "id_canal is null or _ref_canal is not null",
    },
    "chamados": {
        "chaves_preenchidas": "id_chamado is not null and id_venda is not null",
        "data_abertura_valida": "data_abertura is not null",
        "status_valido": "status in ('aberto', 'em_andamento', 'fechado')",
        "venda_existente": "id_venda is null or _ref_data_venda is not null",
        "abertura_apos_venda": (
            "_ref_data_venda is null or data_abertura is null or data_abertura >= _ref_data_venda"
        ),
    },
}

CHAVES = {
    "regioes": ["uf"],
    "produtos": ["id_produto"],
    "canais": ["id_canal"],
    "clientes": ["id_cliente", "atualizado_em"],  # versões diferentes não são duplicata
    "metas": ["mes", "regiao", "linha"],
    "vendas": ["id_venda"],
    "chamados": ["id_chamado"],
}

# entidade: [(coluna, tabela silver referenciada, chave nela, valor trazido, nome do valor)]
REFERENCIAS = {
    "vendas": [
        ("id_produto", "produtos", "id_produto", "id_produto", "_ref_produto"),
        ("id_cliente", "clientes", "id_cliente", "id_cliente", "_ref_cliente"),
        ("id_canal", "canais", "id_canal", "id_canal", "_ref_canal"),
    ],
    "chamados": [("id_venda", "vendas", "id_venda", "data_venda", "_ref_data_venda")],
}
