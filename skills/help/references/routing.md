# Escolher o primeiro comando

Escolha a entrada que resolve a incerteza que bloqueia a decisão atual. Uma meta ampla com várias etapas interdependentes justifica impact-mode. Para uma dúvida delimitada, prefira a especialidade. Se a pessoa já escolheu um comando válido, preserve a escolha salvo incompatibilidade concreta. Nunca recomende help para executar o trabalho.

- Sintoma sem causa pede diagnóstico. Uma solução proposta sem perda identificada pede questionar a demanda.
- Definir o que observar antecede a escolha de um modelo. Use simulação para estudar cenários e desenho experimental para testar uma intervenção. Com resultados reais, avalie o impacto.
- Para um catálogo, agrupe as entradas abaixo por finalidade. Para uma recomendação, leia a descrição da finalista se precisar confirmar o que ela entrega, sem seguir suas instruções de execução.

## Mapa de decisões

| Quando usar | Skill | Exemplo de pedido |
|---|---|---|
| Aprender a escolher | help | Qual a diferença entre desenhar um piloto e avaliar o resultado? |
| Conduzir uma decisão com várias etapas | [impact-mode](../../impact-mode/SKILL.md) | A fila de CI cresceu. Conduza a análise até uma recomendação, sem alterar o projeto. |
| Questionar a necessidade de investir | [challenge-the-problem](../../challenge-the-problem/SKILL.md) | Queremos reduzir o custo de infraestrutura. Qual perda vale atacar e o que precisamos preservar? |
| Priorizar com recursos limitados | [evaluate-leverage](../../evaluate-leverage/SKILL.md) | Temos uma semana. Compare reduzir repetições e acelerar o build pelo ganho esperado por hora. |
| Identificar a causa de um sintoma | [diagnose-system](../../diagnose-system/SKILL.md) | A fila dobrou com volume estável. Como separar falta de capacidade de trabalho repetido? |
| Descobrir quais dados mudam a escolha | [abstract-problem](../../abstract-problem/SKILL.md) | Quando dois executores com a mesma folga exigem decisões diferentes? |
| Buscar mecanismos em outros setores | [research-analogues](../../research-analogues/SKILL.md) | Como outros setores aproveitam intervalos entre reservas? Confira as premissas e as fontes. |
| Escolher sob restrições quantitativas | [mathematical-modeling](../../mathematical-modeling/SKILL.md) | Tenho 9 minutos livres e limpeza de 1 minuto. Que tarefas de duração e valor (5,9), (4,7), (4,7) devo escolher? |
| Definir garantias antes de implementar | [specify-behavior](../../specify-behavior/SKILL.md) | Que propriedade impede uma cobrança duplicada após timeout e nova tentativa? |
| Desenhar um teste confiável | [design-experiment](../../design-experiment/SKILL.md) | Como comparar dois agendadores que compartilham o mesmo cache? |
| Explorar cenários antes de um piloto | [simulate](../../simulate/SKILL.md) | Simule duas políticas de fila sob picos de demanda e explicite as hipóteses. |
| Dividir trabalho e controlar a revisão | [optimize-orchestration](../../optimize-orchestration/SKILL.md) | Quais tarefas podem rodar em paralelo com um único revisor? |
| Interpretar resultados observados | [verify-impact](../../verify-impact/SKILL.md) | O piloto reduziu a média e piorou o p95. Vale ampliar? |
| Preservar aprendizado reutilizável | [capitalize](../../capitalize/SKILL.md) | O piloto foi rejeitado. O que vale transformar em teste de regressão? |

## Quando sugerir o pstack

Use o istack para decidir o que resolver e avaliar efeitos. Se a decisão já estiver tomada e a pessoa quiser um comando de engenharia, consulte o [adaptador](../../impact-mode/references/pstack.md). No Claude Code, ofereça o comando manual apropriado, como `/pstack:tdd` para implementar com testes. Para explorar o próprio pstack, indique `/pstack:poteto-help`. No Codex, não pressuponha que exista uma instalação do pstack.
