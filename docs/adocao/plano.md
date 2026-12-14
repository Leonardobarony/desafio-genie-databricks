# Plano de adoção do Assistente Comercial

Cenário fictício, dados sintéticos. Este plano segue o PRD (seções 8 e 9) e parte do resultado de go-live registrado em `benchmark/decisao_go_live.md`.

## 0. Condição de entrada: o go-live ainda não passou

O benchmark deu **NO-GO** em duas tentativas: 13, 13 e 15 de 15 nas três primeiras execuções (a Q7, crítica, errou em duas); depois da correção da Q7, 13 de 15 e 10 de 13, com a Q6 (crítica) errada em uma. **O piloto só começa depois que o go-live passar** (no mínimo 14 de 15, 100% das 7 críticas, em 3 execuções seguidas). O caminho para passar está em `decisao_go_live.md` (ajustes em Q6, Q8 e Q13; o da Q13 muda métricas e depende de aprovação).

Se houver pressão para começar antes, a alternativa é um piloto restrito: só perguntas de receita, pedidos e garantia, sem comparação entre períodos (Q6, Q7) e sem atingimento de meta por região (Q13), com o aviso no guia. Isso é uma decisão do dono de negócio, não do time técnico.

## 1. Piloto

| Item | Definição |
|---|---|
| Quem | 5 pessoas: 2 do comercial, 2 de canal, 1 de pós-venda |
| Duração | 4 semanas |
| Início | Depois do go-live aprovado e da sessão de treinamento |
| Escopo | As perguntas cobertas pelas 15 do benchmark e variações delas; nada de custo ou margem |

**Deu certo se** (as três condições juntas):
1. ≥ 80% de 👍 nas respostas avaliadas.
2. ≥ 3 usuários ativos por semana.
3. Nenhum erro em métrica crítica sem correção em até 1 semana.

Se uma falhar, o piloto estende por mais 2 semanas uma única vez, com a causa registrada. Se falhar de novo, volta para a configuração e para o benchmark.

## 2. Treinamento

- **Guia de 1 página** (`guia_usuario.md`): como perguntar, 5 exemplos e limites. Entregue antes da sessão.
- **Sessão de 45 minutos:** 10 min de contexto e limites, 20 min de perguntas ao vivo (inclusive uma ambígua e uma fora do escopo), 10 min de como dar 👍 e 👎, 5 min de dúvidas.
- Cada participante faz 3 perguntas próprias na sessão; as que dão errado entram na triagem.

## 3. Ciclo de feedback

1. O usuário marca 👎 ou pede revisão no Genie e escreve o que esperava.
2. **Triagem semanal** (30 min, toda segunda): classificar a causa em metadado faltando, métrica ambígua, join errado, pergunta fora do escopo ou erro do usuário.
3. **Correção** pelo AI engineer/FDE: instrução, comentário, sinônimo, SQL de exemplo ou medida. Mudança de métrica passa pelo dono de negócio.
4. **Toda resposta ruim vira uma pergunta nova** no benchmark, com SQL de gabarito escrito antes da correção.
5. **Regressão** (seção 6) e só então publicação.

## 4. Monitoramento

| Indicador | Como medir | Meta do piloto |
|---|---|---|
| Usuários ativos por semana | Usuários distintos que fizeram ao menos uma pergunta na semana | ≥ 3 |
| Perguntas por semana | Contagem de perguntas no space | Acompanhar a tendência (sem meta fixa) |
| % de respostas validadas | Respostas avaliadas com 👍 ou revisadas pelo dono de negócio, sobre o total amostrado | Acompanhar |
| % de 👎 | 👎 sobre as respostas avaliadas | ≤ 20% (equivale ao critério de 80% de 👍) |
| Tempo economizado | Pesquisa de 3 perguntas no fim da semana 4: tempo antes, tempo agora, confiança | Registrar a mediana |
| Pontuação do benchmark | Rodada das 15 perguntas | ≥ 14 de 15 e 100% nas críticas |

Fonte dos dados de uso: a aba de monitoramento do próprio Genie (perguntas, feedback) e o histórico de consultas do warehouse. **A disponibilidade exata desses dados na Free Edition não foi verificada**; se faltar, a contagem de usuários e perguntas é feita por exportação manual semanal ou por formulário do piloto.

## 5. Responsáveis

| Papel | Responde por |
|---|---|
| Dono de negócio | Definição das métricas (receita líquida, atingimento, taxa de garantia), aprovação de mudança de métrica, validação das respostas amostradas, decisão de go-live |
| AI engineer / FDE | Configuração do agente (instruções, sinônimos, expressions, exemplos), triagem semanal, benchmark e regressão |
| Engenharia de dados | Pipeline, qualidade, schema, `gold_ai`, comentários e tags, custo de computação |

## 6. Regressão e cadência

- Instruções, SQL de exemplo, funções e gabarito ficam no Git.
- **Qualquer mudança → rodar as 15 perguntas → publicar só se nenhuma pergunta que passava passar a falhar.** Foi o que aconteceu na R5b: o 6º SQL de exemplo piorou o resultado e foi revertido.
- Q14 e Q15 não ficam no benchmark nativo do space (a API exige resposta em SQL) e são avaliadas à mão pelo critério escrito.
- **Cadência:** benchmark a cada mudança e uma vez por mês, com 3 execuções quando a mudança tocar uma crítica, porque a resposta do modelo varia entre execuções (a Q7 errou em 3 de 4 com a mesma configuração).
- Exportar cada rodada no mesmo dia: o detalhe dos resultados some em uma semana.

## 7. Novo domínio

Um domínio novo (por exemplo, logística ou finanças) não entra direto no agente. Passa por: discovery (personas, perguntas, glossário) → modelagem e `gold_ai` com metric views → perguntas de benchmark com gabarito → só então entra no agente, com regressão das 15 originais.

## 8. Riscos e limitações

| Risco | Mitigação |
|---|---|
| Cota da Free Edition: estourar desliga a computação até o dia seguinte | Evitar rodadas grandes de véspera; ter capturas de plano B; em produção real, usar um warehouse dimensionado |
| Ambiguidade respondida com excesso de confiança | Instrução de esclarecimento (R5) e Q14 no benchmark; 👎 em qualquer resposta sem critério declarado |
| Mudança de schema quebra o agente | Contratos entre camadas, testes de validação e regressão antes de publicar |
| Dados sintéticos não representam a operação real | Os resultados valem para este cenário; com dados reais, refazer o gabarito e o benchmark |
| 15 perguntas cobrem pouco do uso real | Cada 👎 vira pergunta nova; revisar o conjunto a cada mês |
| Variação do modelo entre execuções | 3 execuções para decisões e registro de todas as rodadas |
| Q7 (comparação entre anos) instável hoje | Corrigir antes do piloto; senão, retirar do escopo e avisar no guia |

## 9. Linha do tempo

| Quando | O que |
|---|---|
| Antes do piloto | Passar o go-live (3 execuções seguidas) e aprovar o dono de negócio |
| Semana 0 | Sessão de 45 min e entrega do guia |
| Semanas 1 a 4 | Uso, triagem toda segunda, correções com regressão |
| Fim da semana 4 | Pesquisa de tempo economizado, avaliação dos 3 critérios e decisão: ampliar, estender uma vez ou voltar à configuração |
