---
name: modelagem-medalhao
description: Use quando for preciso desenhar ou revisar o modelo dimensional, o grão das tabelas, os contratos entre camadas ou o diagrama de arquitetura.
---

# Modelagem medalhão

## Quando usar
Antes de criar ou alterar tabela, ao definir grão ou chave e ao desenhar a arquitetura.

## Entradas
- `prd.md`, seções 4, 5 e 6
- imagem de referência (não publicada) (modelo visual, com Electrolux no lugar da empresa da referência)

## Passos
1. Escrever o contrato de cada camada.

| Camada | Contrato |
|---|---|
| landing | Arquivos como chegaram |
| bronze | Tudo texto, mais `_arquivo_origem` e `_data_carga`, sem regra de negócio |
| silver | Tipado, deduplicado, padronizado; inválidos em quarentena com motivo |
| gold | Fatos e dimensões com PK e FK |
| gold_ai | Único conjunto que o Genie enxerga, 6 objetos, nomes de negócio, sem dado pessoal |

2. Declarar o grão antes das colunas: `dim_data` (dia), `dim_produto`, `dim_cliente` (versão SCD2), `dim_canal`, `dim_regiao` (UF), `fato_vendas` (item), `fato_metas` (mês × região × linha), `fato_chamados` (chamado).
3. Conferir joins que multiplicam linhas: uma venda pode ter vários chamados; agregar antes de juntar.
4. Metas se comparam no grão mês × região × linha, nunca no item.
5. Catálogo sempre por parâmetro. As três camadas ficam em um único pipeline (limite da Free Edition).

## Entrega
Modelo e contratos em `docs/modelo_dados.md` e diagrama em `apresentacao/`.

## Pronto quando
As 15 perguntas do PRD têm caminho claro no modelo e nenhum join duplica receita ou unidades.
