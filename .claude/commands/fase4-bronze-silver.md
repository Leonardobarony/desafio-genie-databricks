---
description: Fase 4 - bronze, silver, quarentena e histórico
---

Siga `.claude/orquestracao.md` (ciclo de toda fase) para a **fase 4: bronze e silver**. Responda em português. Leia `docs/projeto.md` e `docs/fases.md` antes de tudo.

## Entrada
Fase 3 aprovada.

## Passos
1. Perfile a bronze antes de escrever regra: nulos, duplicatas, formatos de data, domínios, chaves órfãs. Mostre os achados.
2. Escreva `tests/test_regras.py` primeiro; regras nomeadas em `regras.py` (sem Spark, testável local).
3. Silver na ordem padronizar, validar e só então deduplicar as válidas. Inválidos em quarentena com motivo e arquivo de origem. SCD2 com `AUTO CDC` onde o histórico importa.
4. Declare comentários no `schema` da definição (um `ALTER` posterior pode ser sobrescrito).
5. `databricks bundle deploy` e `bundle run`.
6. `python tools/sql.py tests/validacao/silver.sql --validar`.

7. Projeto real: Lakeflow Job que agenda o pipeline, roda as validações e avisa quando falha (guia, 6.3). Provoque uma falha em `dev` para testar o aviso.

## Pronto quando
bronze = válidas + quarentena + duplicatas; rodar de novo não muda contagens nem somas; o lote novo só adiciona o que é novo.

Ao terminar, pare no passo 5 do ciclo. Não inicie a próxima fase.

Pedido extra do usuário: $ARGUMENTS
