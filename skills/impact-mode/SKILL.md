---
name: impact-mode
description: "Conduza uma decisão de engenharia que atravessa diagnóstico, modelagem ou avaliação de impacto. Use também quando o usuário pedir impact-mode. Para uma edição local inequívoca, siga direto ao teste de aceitação."
---

# Impact Stack

Abra com a decisão que a pessoa precisa tomar. Respeite o modo solicitado (explicar, recomendar, prototipar ou alterar). Escolha a rota mais curta que resolva a incerteza. Não imprima o processo inteiro.

## Antes de escolher o método

Recupere a decisão a partir do pedido original e dos esclarecimentos explícitos. Se receber um texto refinado, confira se ele acrescentou uma causa, um método ou uma obrigação sem respaldo. Trate sugestões do help como opcionais. Preserve requisitos do usuário, inclusive técnicas exigidas, unidades, restrições de escopo e correções posteriores. Pergunte só se uma contradição material continuar sem solução.

Quando houver dúvida sobre o problema, distingua a observação da perda real e da explicação proposta. Verifique se a comparação sustenta a premissa e se resolver o sintoma mudaria o resultado. Se o benefício não justificar trabalho adicional, recomende manter ou simplificar e diga o que reabriria a decisão. Não reabra uma tarefa já decidida sem contradição relevante.

Escolha a fonte, o método e a verificação mais simples capazes de mudar o veredito, conforme as evidências e a autorização disponíveis. Em uma investigação, procure uma observação independente que possa contrariar a explicação mais provável. Se faltar evidência, descreva a menor verificação discriminante. Em um pedido de análise, limite experimentos a propostas.

## Roteamento

Leia apenas os SKILL.md irmãos relevantes, relativos a esta pasta. Reaproveite resultados já sustentados. As etapas são pontos de retorno, não um formulário obrigatório.

| Situação | Próxima ação | Evidência para sair |
|---|---|---|
| Correção pequena, comportamento claro e reversível | Verifique o exemplo que falha e aplique a correção se solicitada. Pule a investigação ampla. | Comportamento correto e verificação de regressão |
| Pedido já contém uma solução cara ou meta ambígua | [Questionar a demanda](../challenge-the-problem/SKILL.md). Se houver disputa por recursos, [comparar alternativas](../evaluate-leverage/SKILL.md). | Perda observável, função protegida e decisão de investir, medir, adiar ou encerrar |
| Sintoma, perda de qualidade ou custo sem explicação | [Diagnosticar o sistema](../diagnose-system/SKILL.md) | Mecanismos rivais e medida que os separa |
| Duas situações exigem decisões diferentes ou há várias políticas possíveis | [Abstrair](../abstract-problem/SKILL.md). Para transferência entre áreas, [buscar análogos](../research-analogues/SKILL.md). Para decidir quantitativamente, [modelar](../mathematical-modeling/SKILL.md). | Modelo mínimo, limite de validade e alternativa simples |
| Risco de perda, concorrência ou ambiguidade de domínio | [Especificar](../specify-behavior/SKILL.md) | Propriedade observável e história que a viola |
| Intervenção incerta | [Desenhar experimento](../design-experiment/SKILL.md). [Simular](../simulate/SKILL.md) se for mais barato ou seguro. | Veredito com perdas, limites e referência |
| Entrega definida | Consulte o [adaptador do pstack](references/pstack.md). No Claude Code, prepare o comando manual se ele ajudar. Para frentes concorrentes, [dimensionar paralelismo](../optimize-orchestration/SKILL.md). | Versão aceita, verificação e lacunas |
| Mudança já entregue | [Verificar impacto](../verify-impact/SKILL.md) e [capitalizar](../capitalize/SKILL.md) se houver ganho reutilizável | Decisão sobre a solução separada da decisão sobre o aprendizado |

## Como integrar uma investigação quantitativa

Passe a representação entre etapas sem apagar as premissas. Da abstração, preserve o instante da escolha e os sinais disponíveis. Da pesquisa, leve apenas mecanismos cujas premissas foram mapeadas. Do modelo, extraia uma decisão executável, o ponto de troca e uma previsão que possa falhar. Do experimento, traga efeito por população, incerteza, veto e condição de retorno. Se o modelo depende de informação futura, volte à abstração. Se um ganho previsto desaparece com infraestrutura compartilhada, revise o desenho antes de otimizar novamente.

## Limites e retorno

- Dados ausentes que podem inverter a escolha pedem um teste discriminante. Faça o que estiver ao alcance e deixe a conclusão condicional. Não invente limites de serviço, autorização, medições ou fontes.
- Falha de contrato volta à especificação. Previsão refutada volta ao diagnóstico. Ganho local sem efeito final exige procurar a nova restrição. Encerre se a necessidade desaparecer.
- Para ações externas ou compartilhadas, delimite quem pode agir, sobre qual versão, exposição, parada e recuperação. Um pedido de análise não autoriza implementação, envio, publicação ou deploy.
- Responda com decisão, evidência que a sustenta, risco residual e próxima ação que poderia mudar o veredito. Em trabalhos longos, conserve a previsão original e acrescente revisões com data usando a [ficha](references/decision.md).
