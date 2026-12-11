---
name: discovery-negocio
description: Use quando for preciso definir ou revisar personas, perguntas de negócio, escopo ou glossário do agente da Electrolux.
---

# Discovery de negócio

## Quando usar
Para descrever quem usa o agente e o que decide, para avaliar um pedido novo (entra no escopo?) ou para fixar o sentido de um termo.

## Entradas
- `prd.md`, seções 1, 2, 7 e 9

## Passos
1. Partir da decisão, não do dado. Para cada persona, registrar pergunta típica e decisão tomada.

| Persona | Decide |
|---|---|
| Gerente comercial | Onde reforçar campanha, verba e equipe |
| Gestor de canal | Política comercial, mix e prioridade por parceiro |
| Gestor de pós-venda | Qualidade, estoque de peças e rede técnica |

2. Manter o escopo explícito. Responde vendas, receita, ticket médio, unidades, metas, canais, regiões, produtos, linhas, chamados e garantia. Recusa margem, custo, lucro, previsões, dados pessoais, concorrentes, RH e outros temas.
3. Montar o glossário com sinônimos como o negócio fala (faturamento líquido = receita líquida; loja ou varejo = canal varejista; assistência, chamado ou SAC técnico = chamados; geladeira = refrigeração; fogão = cocção).
4. Marcar toda ambiguidade ("melhor canal" por receita, volume, ticket ou meta?) como caso em que o agente deve perguntar.
5. Domínio novo segue a ordem discovery → gold_ai → perguntas de benchmark → agente.

## Entrega
`docs/usuarios_e_decisoes.md` (meia página) e glossário com sinônimos em `genie/sinonimos.md`.

## Pronto quando
Cada persona tem uma decisão concreta, cada termo tem um único sentido e não há pergunta de negócio sem dado que a sustente.
