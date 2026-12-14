# Roteiro da apresentação (34 min)

Cenário fictício, dados 100% sintéticos. Slides em `apresentacao/slides.html` (abrir no navegador; setas ou clique avançam, `F` abre tela cheia, `#N` na URL vai ao slide N). Diagrama em `apresentacao/arquitetura.svg`.

**Fio condutor:** "O assistente está pronto para usar?" Resposta no fim: ainda não, e sabemos por quê e o que fazer.

| Começa em | Bloco (min) | Slides |
|---|---|---|
| 0:00 | Cenário e quem usa (4) | 1 a 3 |
| 0:04 | Arquitetura (3) | 4 |
| 0:07 | Camadas, decisões e boas práticas (5) | 5 a 7 |
| 0:12 | Demonstração (5) | 8 |
| 0:17 | A prova e o resultado (12) | 9 a 18 |
| 0:29 | Adoção (3) | 19 |
| 0:32 a 0:34 | Limites e fechamento (2) | 20, 21 |

Total de 34 minutos, o que deixa até 6 para perguntas sem passar de 40. Os slides 22 (legenda dos códigos) e 23 (cada pergunta em cada prova) são apêndice: só abrir se perguntarem.

## O que falar

**1 (0,5 min).** "Construí um assistente que responde perguntas de vendas. A pergunta de hoje é: ele está pronto para usar?" Dizer que o cenário é fictício e os dados são inventados.

**2 (1,5 min).** "Para ver um número, o gestor entra numa fila. Um assistente resolve a fila, mas pode errar com confiança. Por isso ele faz uma prova antes."

**3 (2 min).** As três pessoas e a decisão de cada uma. O que ele responde e o que ele recusa.

**4 (3 min).** Da esquerda para a direita: arquivos, cópia, limpeza, organização, camada do assistente, Genie. Citar que a versão gratuita permite um pipeline só, por isso é um único.

**5 (2 min).** Uma frase por etapa. Destacar que o registro errado fica separado, com o motivo, e que o histórico do cliente é guardado.

**6 (1,5 min).** Escolher duas ou três decisões e contar o que cada uma evita.

**7 (1,5 min).** Qualidade, organização e processo. As respostas certas foram conferidas por um segundo caminho.

**8 (5 min).** Ver a seção da demonstração.

**9 (1,5 min).** "Fiz uma prova de 15 perguntas, com gabarito. Para liberar, preciso de três coisas juntas." Ler as três.

**10 (1 min).** "Um exemplo: perguntei como outubro se compara com setembro. Ele trouxe os dois valores certos, mas não disse que cresceu 2,4%. Errou."

**11 (1 min).** Na tela: a mesma pergunta 6, aprovada e reprovada. Apontar a coluna da variação, que aparece em uma e falta na outra.

**12 (0,5 min).** Duas que passaram. A 3 é a receita por região; a 7 falhava e foi corrigida.

**13 e 14 (2,5 min).** Não ler a tabela inteira. Mostrar as três vermelhas (6, 8 e 13), as duas armadilhas (14 e 15) e dizer que o ★ marca as críticas.

**15 (1 min).** "12 passaram, 3 falharam." Uma frase por falha. A 8 tem os valores certos, mas o corretor reprovou pelo formato da data: mantive o veredito.

**16 (1,5 min).** "A nota saiu de 6 e chegou a 15. Subiu principalmente quando ensinei regras e exemplos. E um exemplo a mais derrubou a nota."

**17 (1,5 min).** "Não liberei. Uma vez ele acertou tudo, mas não repetiu." Explicar NO-GO como "não liberar ainda". Na segunda tentativa a pergunta 7 foi corrigida e a 6 falhou numa das vezes.

**18 (1,5 min).** O plano, uma correção de cada vez. Avisar que a da 13 muda as métricas e precisa de aprovação.

**19 (3 min).** Piloto, como saber se deu certo, como reportar erro e quem cuida. Só começa depois de aprovado.

**20 (1,5 min).** Dados inventados, 15 perguntas, limite de uso, correção manual.

**21 (0,5 min).** "Ainda não está pronto. Sabemos por quê e o que fazer."

## Demonstração (5 min)

Preparar antes: terminal na raiz do projeto, login do Databricks válido (`databricks current-user me --profile <perfil-do-cli>`), warehouse ligado (rode qualquer consulta 5 minutos antes), Genie aberto em outra aba, página do pipeline aberta.

**Parte 1: o pipeline roda de novo sem duplicar (2,5 min)**
1. Fotografia antes: `python tools/sql.py tests/validacao/contagens.sql --catalogo electrolux`.
2. Rodar de novo: `databricks bundle run electrolux_medalhao`. Mostrar o grafo do pipeline enquanto roda.
3. Fotografia depois, mesmo comando: **os números são idênticos**, ou seja, nada duplicou.

A execução leva cerca de 2 min 12 s (medido em 11/12/2026). Deixar rodando, seguir para a parte 2 e voltar para a segunda fotografia no fim.

**Parte 2: o Genie (2,5 min).** Modo **Chat** (no seletor do campo de pergunta; o padrão é Agent), no space "Assistente Comercial Electrolux".
1. **"Qual foi a receita líquida por região em 2026?"** Uma linha por região; abrir o SQL e mostrar o uso de `mv_comercial`.
2. **"Qual foi o melhor canal?"** Ele não elege um canal: pergunta o critério e o período.
3. **"Qual a margem de lucro da linha de refrigeração?"** Recusa e diz que a base não tem custo.
4. *(Se der tempo)* **"Qual o crescimento da receita líquida de janeiro a novembro de 2026 contra o mesmo período de 2025, por linha?"** É a pergunta 7, corrigida. Abrir o SQL e mostrar a view `comparativo_ano_anterior`.

As perguntas 1 a 3 acertaram nas 3 execuções finais (F1 a F3). A 7 acertou em G1 e G2. Na passada de captura de 14/12/2026 as quatro responderam como esperado.

## Plano B

Se a cota acabar, o login cair ou o Genie demorar: usar as capturas de `apresentacao/plano_b/` (ver `plano_b/LEIA-ME.md`), contando o mesmo roteiro. Não tente reexecutar o pipeline.

## Ensaio

Cronometrar um ensaio completo só com os slides e o roteiro, sem rodar pipeline nem Genie na véspera (cota). No dia anterior, conferir login e warehouse.
