# Usuários e decisões

Cenário fictício da Electrolux, com dados 100% sintéticos.

**Problema:** gestores dependem do time de dados para responder perguntas sobre vendas, metas e assistência técnica. O Assistente Comercial Electrolux (Genie) responde em português, com respostas conferidas contra um gabarito.

| Quem usa | Pergunta típica | Decisão que toma |
|---|---|---|
| Gerente comercial | Estamos batendo a meta por região e linha? | Onde reforçar campanha, verba e equipe |
| Gestor de canal | Qual canal cresce e qual está com ticket médio caindo? | Política comercial, mix e prioridade por parceiro |
| Gestor de pós-venda | Qual linha ou produto aciona mais garantia? | Priorizar qualidade, estoque de peças e rede técnica |

**O agente responde:** vendas, receita, ticket médio, unidades, metas, canais, regiões, produtos, chamados e garantia.

**O agente recusa e explica:** margem, custo, lucro, previsões, dados pessoais, concorrentes, RH e qualquer outro tema.

**Regras de negócio que mudam a resposta**
- Receita líquida desconta descontos, devoluções e impostos; vendas canceladas não contam em nenhuma métrica.
- A região de uma venda é a do cliente na data da venda.
- Garantia vale por 12 meses; vendas recentes têm taxa de acionamento naturalmente menor.
