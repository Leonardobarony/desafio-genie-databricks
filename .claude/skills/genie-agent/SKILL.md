---
name: genie-agent
description: Use quando for preciso criar, configurar ou otimizar o Genie Agent (instruções, sinônimos, SQL expressions, SQL de exemplo, funções).
---

# Genie Agent

## Quando usar
Na fase 7, depois do gabarito pronto, e a cada correção vinda do benchmark ou de usuário.

## Entradas
- `prd.md`, seções 7 e 8
- `docs/pesquisa/02_como_implementar_genie.md`
- Análise de erros da última rodada em `benchmark/resultados.csv`

## Passos
1. Nome "Assistente Comercial Electrolux"; dados apenas os 6 objetos de `gold_ai` (na R0, só o `baseline`).
2. Adicionar só o que a rodada prevê, para saber o que causou cada ganho.

| Rodada | Entra |
|---|---|
| R0 | Só as tabelas do `baseline` |
| R1 | Comentários, PK e FK |
| R2 | `gold_ai` e metric views |
| R3 | Sinônimos e SQL expressions |
| R4 | SQL de exemplo e funções |
| R5 | Regras de esclarecimento e recusa |

3. Preferir, nesta ordem, SQL expression, SQL de exemplo e, por último, texto livre.
4. Texto livre só para quando pedir esclarecimento, quando recusar, idioma e formato. Avisar que a taxa de garantia de vendas recentes é naturalmente menor.
5. Funções para atingimento de meta, receita líquida por período e taxa de garantia; usuários precisam de `EXECUTE`.
6. **Não ensinar a prova.** Nenhum SQL de exemplo copia pergunta do benchmark; `tests/test_sem_cola.py` precisa passar.
7. Versionar tudo em `genie/` antes de aplicar no workspace.

## Entrega
Genie publicado e configuração versionada em `genie/`.

## Pronto quando
O conteúdo do workspace é igual ao de `genie/` e o avaliador consegue rodar o benchmark.
