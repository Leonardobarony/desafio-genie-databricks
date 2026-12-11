---
name: adocao-e-operacao
description: Use quando for preciso planejar piloto, treinamento, feedback, monitoramento, responsáveis ou riscos do agente em produção.
---

# Adoção e operação

## Quando usar
Na fase 8 e quando surgir pergunta sobre como manter o agente no ar.

## Entradas
- `prd.md`, seções 8 (regressão) e 9
- Resultado do go-live em `benchmark/decisao_go_live.md`

## Passos
1. Piloto de 5 pessoas (2 comercial, 2 canal, 1 pós-venda) por 4 semanas.
2. Sucesso = ≥ 80% de 👍 nas respostas avaliadas, ≥ 3 usuários ativos por semana e nenhum erro em métrica crítica sem correção em até 1 semana.
3. Treinamento com guia de 1 página e sessão de 45 minutos.
4. Ciclo de feedback: 👎 ou pedido de revisão → triagem semanal → correção → benchmark → publicação.
5. Monitorar usuários ativos, perguntas por semana, % validadas, % de 👎 e tempo economizado.
6. Responsáveis: dono de negócio (métricas), AI engineer/FDE (agente), engenharia de dados (pipeline).
7. Benchmark a cada mudança e uma vez por mês.
8. Declarar os riscos: cota, ambiguidade respondida com excesso de confiança, mudança de schema, dado sintético, 15 perguntas cobrem pouco do uso real.

## Entrega
`docs/adocao/plano.md` e `docs/adocao/guia_usuario.md`.

## Pronto quando
Cada métrica tem como ser medida, cada ação tem responsável e o guia cabe em 1 página.
