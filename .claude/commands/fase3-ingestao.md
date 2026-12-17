---
description: Fase 3 - trazer os dados da origem (sintética, data lake ou on-premise)
---

Siga `.claude/orquestracao.md` (ciclo de toda fase) para a **fase 3: ingestão**. Responda em português. Leia `docs/projeto.md` e `docs/fases.md` antes de tudo.

## Entrada
Fase 2 aprovada. Leia o tipo de origem em `docs/projeto.md` e a seção 5 de `docs/replicacao/guia.md`.

## Passos
1. Antes de escrever código, apresente a opção de ingestão e o que ela exige de rede, permissão e custo. Confirme a documentação atual no Context7.
2. **Sintética:** gerador com semente fixa, sujeira declarada e testes; dois lotes; `databricks fs cp` para o volume.
3. **Data lake:** storage credential e external location somente leitura (pedidos ao dono); Auto Loader apontando para o caminho.
4. **On-premise:** escolha entre conector gerenciado, conector por consulta, federação ou exportação de arquivos; documente host, porta, usuário somente leitura e coluna de cursor ou CDC.
5. Para dados reais: liste colunas com dado pessoal e o tratamento (não trazer, mascarar ou restringir) **antes** de copiar.
6. Comece com poucas tabelas e um recorte pequeno.

## Pronto quando
Contagens e somas de controle batem com a origem, e uma segunda carga traz só o que é novo.

Ao terminar, pare no passo 5 do ciclo. Não inicie a próxima fase.

Pedido extra do usuário: $ARGUMENTS
