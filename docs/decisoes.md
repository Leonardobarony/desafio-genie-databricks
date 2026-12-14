# Registro de decisões

| Data | Decisão | Motivo | Alternativa descartada |
|---|---|---|---|
| 11/12/2026 | Lakeflow Declarative Pipelines com um único pipeline | Expectations, SCD2 e incremental nativos; limite da Free Edition | Notebooks PySpark + Job |
| 11/12/2026 | Sexto objeto `gold_ai.produtos` (aprovado pelo usuário) | Contagem de produtos não pode depender de haver venda | Forçar ao menos uma venda por produto nos dados sintéticos |
| 11/12/2026 | Catálogo `electrolux` | A Free Edition permitiu criá-lo | Usar `workspace` |
| 11/12/2026 | Usar metric views | Testadas no workspace sobre `samples.nyctaxi.trips`: contagem pela metric view igual à direta (21.932) | Views SQL documentadas |
| 11/12/2026 | Sujeira que invalida registro entra como linha extra no gerador | Um erro nunca derruba dado bom em cascata e a contagem fica exata | Estragar linhas da base limpa |
| 11/12/2026 | Silver em materialized views: padronizar, validar e só então deduplicar | Recalcula sempre do mesmo jeito (idempotente) e a conta bronze = válidas + quarentena + duplicatas fecha | Deduplicar em streaming |
| 11/12/2026 | Status válidos: venda `concluida`/`cancelada`; chamado `aberto`/`em_andamento`/`fechado` (usuário avisado e seguiu) | O PRD não fixava o domínio | — |
| 11/12/2026 | Vendas canceladas ficam fora de receita, unidades, pedidos e taxa de garantia (confirmado pelo usuário) | O PRD só falava em receita | Cancelar só a receita |
| 11/12/2026 | Região da venda é a da UF do cliente na data da venda (confirmado pelo usuário) | O histórico não muda quando o cliente se muda | Região atual do cliente |
| 11/12/2026 | `gold_ai.vendas` traz só vendas concluídas | Qualquer soma feita pelo Genie já sai certa, sem depender de filtro | Expor o status e confiar no filtro |
| 11/12/2026 | Metric views unem fatos de grãos diferentes (venda + meta, venda + chamado) | Atingimento e taxa de garantia sem join que duplique valores | Join entre fatos |
| 11/12/2026 | Comentário de coluna declarado no `schema` das tabelas do pipeline | Comentário via metadado do DataFrame é ignorado em materialized view | `ALTER` depois da execução |
| 11/12/2026 | Pergunta 11 reescrita (aprovado pelo usuário): "Qual canal, pelo nome, teve mais chamados em garantia abertos em 2026 na linha de refrigeração?" | A versão original tinha 3 respostas defensáveis (canal por abertura, canal por venda, tipo de canal); resposta esperada não mudou: Loja Online Site, 90 | Manter o texto e ensinar a regra ao Genie |
| 11/12/2026 | Toda medida de metric view tem `display_name`, `format` e `synonyms` sempre atualizados (pedido do usuário) | O usuário e o Genie leem esses campos | Só nome e comentário |
| 11/12/2026 | Sétimo objeto `gold_ai.comparativo_ano_anterior` (aprovado pelo usuário): cada mês com o mesmo mês um ano antes, por linha, região e canal, para receita e unidades | O Genie errava a comparação entre anos (Q7) ao montar dois filtros de data; com as duas colunas lado a lado, somar um intervalo de meses já cobre os mesmos meses nos dois anos | Medida com `window` na metric view (só soma certo se o mês estiver no `GROUP BY`; agregando janeiro a novembro devolveria só novembro); mais um SQL de exemplo (já tentado na R5b e piorou) |
| 14/12/2026 | Segunda tentativa de go-live encerrada em NO-GO depois de G1 e G2, sem rodar a G3 (decisão do usuário) | O trio já não podia passar; rodar só gastaria cota | Completar o trio; ajustar Q6, Q8 e Q13 e fazer nova tentativa agora |
