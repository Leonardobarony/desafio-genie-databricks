---
name: metadados-unity-catalog
description: Use quando for preciso escrever comentários, declarar PK e FK, aplicar tags, revisar regras de qualidade ou preparar o schema baseline.
---

# Metadados no Unity Catalog

## Quando usar
Ao criar ou alterar tabela de silver, gold ou gold_ai, e antes da rodada R0 do benchmark.

## Entradas
- `prd.md`, seções 5 (sujeira) e 6 (governança)
- `src/05_governanca/dicionario.py`

## Passos
1. Comentar 100% das tabelas e colunas de `silver`, `gold` e `gold_ai`. O comentário diz o sentido de negócio, a unidade e os valores possíveis; repetir o nome da coluna não conta.
2. Em tabela criada pelo pipeline, declarar comentário, PK e FK na própria definição, porque um `ALTER` pode ser sobrescrito na próxima execução.
3. Aplicar tags de camada, domínio e sensibilidade.
4. Garantir que `gold_ai` não expõe dado pessoal.
5. Conferir que cada tipo de sujeira tem regra nomeada, e que a quarentena guarda motivo e arquivo de origem.
6. Manter `baseline` **sem** comentário, PK ou FK. O Genie lê esses metadados sozinho e a rodada R0 sairia inflada.

## Entrega
Dicionário, tags e validações em `tests/validacao/`.

## Pronto quando
A consulta de colunas sem comentário volta vazia em silver, gold e gold_ai, e a consulta de comentários e constraints no `baseline` também volta vazia.
