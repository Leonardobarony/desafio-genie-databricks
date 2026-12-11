---
name: apresentacao-executiva
description: Use quando for preciso montar o roteiro, os slides, o diagrama de arquitetura ou ensaiar a demo da apresentação.
---

# Apresentação executiva

## Quando usar
Na fase 9 e sempre que o conteúdo da apresentação mudar.

## Entradas
- `prd.md`, seção 13
- `benchmark/decisao_go_live.md`, `docs/decisoes.md`, `docs/adocao/plano.md`
- imagem de referência (não publicada)

## Passos
1. Seguir os 35 minutos.

| Min | Bloco |
|---|---|
| 4 | Cenário, personas e problema |
| 4 | Arquitetura |
| 7 | Camadas, decisões e boas práticas, com o porquê |
| 6 | Demo ao vivo (pipeline sem duplicar e perguntas no Genie) |
| 8 | Benchmark (baseline, evolução, erros, go-live) |
| 4 | Plano de adoção |
| 2 | Limitações e próximos passos |

2. Responder à pergunta central, "como provar que o agente está pronto para produção?". Mostrar o porquê, não só telas.
3. Usar apenas números que existem em `benchmark/`; explicar o que fez cada ponto subir.
4. Dizer que os dados são 100% sintéticos e o cenário é fictício.
5. Plano B com captura de cada passo da demo em `apresentacao/plano_b/`.
6. Ensaiar cronometrando, sem gastar a cota na véspera.

## Entrega
Slides, `apresentacao/roteiro.md`, diagrama e plano B.

## Pronto quando
Um ensaio completo fica entre 30 e 40 minutos e a demo funciona também só com as capturas.
