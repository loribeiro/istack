---
name: design-experiment
description: "Desenhe ou critique experimentos, replays e pilotos de engenharia. Use para decidir se uma mudança pode ser ampliada quando há viés de seleção, interferência, dados incompletos ou mudança de regime."
---

# Desenhar uma avaliação que possa mudar a decisão

Identifique se a pessoa quer um protocolo futuro ou uma leitura de resultados existentes. Preserve as regras anteriores à coleta. Marque qualquer análise ou limiar escolhido depois como exploratório. Não inicie um piloto por conta de um pedido de desenho.

## Fixe a pergunta

Descreva população elegível, unidade lógica, versão, período de atribuição, acompanhamento completo e efeito que se quer estimar. Por exemplo, diferença em pontos percentuais na fração de pedidos que violam o prazo, entre aplicar cada política à frota inteira sob a mesma mistura de carga. Especifique qual direção favorece a candidata. Dê uma previsão da hipótese principal e outra da rival que os dados possam separar.

## Escolha o desenho pelo mecanismo

- **Replay pareado** serve para comparar decisões sobre entradas reproduzíveis. Conserve a demanda exógena, recalcule retentativas e filas endógenas. Não apresente o replay como evidência de adoção.
- **Sorteio individual** só identifica o efeito desejado se a intervenção em um item não alterar materialmente o resultado dos demais. Mapeie filas, cache, retentativas e cotas antes de escolher a unidade.
- **Grupos isolados ou alternância de política no tempo** são candidatos quando o recurso é compartilhado. Justifique isolamento, dependência temporal, transição entre blocos e quem recebe o resultado de um trabalho que cruza a fronteira. Uma duração típica de drenagem não limita todo efeito residual.
- **Apenas dados observacionais** exigem explicar seleção, composição e tendências. Sem contrafactual defensável, delimite a associação e o que faltaria para identificar causalidade.

Para especificar randomização, tamanho, análise, parada e recuperação, use o [protocolo aplicado](references/protocol.md).

## Faça a auditoria antes do veredito

1. Reconstrua o denominador a partir da entrada. Diferencie ausência comprovada de entrega, ausência de telemetria e coorte ainda imatura. Faça a conta sob extremos plausíveis. O [calculador de limites](scripts/bounds.py) atende dois braços com contagens binárias e desconhecidos. Ele não estima incerteza amostral.
2. Em histórias pareadas, reconcilie chaves e conte perdas novas, recuperações e falhas comuns. Em grupos distintos, compare taxas, composição e efeito por segmento. Não fabrique pares. Exiba danos absolutos mesmo se a referência também falhar.
3. Diferencie redução mínima útil, piora tolerável e veto. Verifique se cada obrigação tem dados próprios. Se o intervalo plausível cruza o limiar, a decisão é inconclusiva. Um veto confirmado impede expansão. Um veto sem evidência suficiente impede afirmar segurança.
4. Separe o que os dados permitem dizer do que exige outra avaliação. Registre a menor medição capaz de mudar a decisão e as condições de interromper, reverter e reconciliar trabalho em andamento. Se a meta depende de autorização ou escolha de produto, explicite a pendência sem inventar um número.
