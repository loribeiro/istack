---
name: help
description: "Ajude a escolher e usar comandos do istack. Use quando a pessoa pedir o catálogo, exemplos, diferenças entre skills ou orientação sobre quando passar do istack ao pstack."
---

# Ajuda do istack

Oriente no idioma da pessoa. Trate o problema descrito em um pedido de ajuda como contexto para escolher um comando. Deixe a execução para quando ela decidir começar. Não altere arquivos, acione outras skills, configure plugins ou inicie uma investigação durante a ajuda.

## Como responder

- **Sem argumentos**, explique em uma frase para que serve o istack. Mostre como pedir a lista, descrever um problema ou comparar duas skills. Termine perguntando qual decisão a pessoa quer tomar. Se ela responder, aproveite o contexto e recomende a entrada adequada.
- **Lista ou catálogo**, agrupe as entradas do mapa por finalidade, com o comando completo e uma frase sobre quando usar cada uma. Inclua a própria ajuda. Se pedirem só uma área, filtre.
- **Problema concreto**, comece pela skill que resolve a primeira incerteza. Diga por que ela vem primeiro e qual evidência esperar. Entregue o primeiro comando em um bloco de texto pronto para colar. Preserve os fatos, limites e permissões do pedido. Não invente métricas. Se houver outras etapas úteis, explique em uma linha por etapa o que justificaria avançar ou parar.
- **Dúvida entre opções**, explique qual informação muda a escolha. Se ainda faltar um dado decisivo, faça uma pergunta curta com alternativas. Não repita perguntas já respondidas.
- **Comando específico ou exemplos**, consulte só a entrada relevante para explicar os dados úteis e o resultado esperado. Adapte o exemplo ao caso. Se o nome não existir, diga isso e ofereça o comando válido mais próximo.

No Claude Code, use `/istack:help` e o prefixo `/istack:` para as demais skills. No Codex, use `$help` e o formato `$nome-da-skill`. Use o formato do ambiente atual. Os links do mapa servem para consulta interna.

## Mapa de decisões

| Quando usar | Skill | Exemplo de pedido |
|---|---|---|
| Aprender a escolher | help | Qual a diferença entre desenhar um piloto e avaliar o resultado? |
| Conduzir uma decisão com várias etapas | [impact-mode](../impact-mode/SKILL.md) | A fila de CI cresceu. Conduza a análise até uma recomendação, sem alterar o projeto. |
| Questionar a necessidade de investir | [challenge-the-problem](../challenge-the-problem/SKILL.md) | Queremos reduzir o custo de infraestrutura. Qual perda vale atacar e o que precisamos preservar? |
| Priorizar com recursos limitados | [evaluate-leverage](../evaluate-leverage/SKILL.md) | Temos uma semana. Compare reduzir repetições e acelerar o build pelo ganho esperado por hora. |
| Identificar a causa de um sintoma | [diagnose-system](../diagnose-system/SKILL.md) | A fila dobrou com volume estável. Como separar falta de capacidade de trabalho repetido? |
| Descobrir quais dados mudam a escolha | [abstract-problem](../abstract-problem/SKILL.md) | Quando dois executores com a mesma folga exigem decisões diferentes? |
| Buscar mecanismos em outros setores | [research-analogues](../research-analogues/SKILL.md) | Como outros setores aproveitam intervalos entre reservas? Confira as premissas e as fontes. |
| Escolher sob restrições quantitativas | [mathematical-modeling](../mathematical-modeling/SKILL.md) | Tenho 9 minutos livres e limpeza de 1 minuto. Que tarefas de duração e valor (5,9), (4,7), (4,7) devo escolher? |
| Definir garantias antes de implementar | [specify-behavior](../specify-behavior/SKILL.md) | Que propriedade impede uma cobrança duplicada após timeout e nova tentativa? |
| Desenhar um teste confiável | [design-experiment](../design-experiment/SKILL.md) | Como comparar dois agendadores que compartilham o mesmo cache? |
| Explorar cenários antes de um piloto | [simulate](../simulate/SKILL.md) | Simule duas políticas de fila sob picos de demanda e explicite as hipóteses. |
| Dividir trabalho e controlar a revisão | [optimize-orchestration](../optimize-orchestration/SKILL.md) | Quais tarefas podem rodar em paralelo com um único revisor? |
| Interpretar resultados observados | [verify-impact](../verify-impact/SKILL.md) | O piloto reduziu a média e piorou o p95. Vale ampliar? |
| Preservar aprendizado reutilizável | [capitalize](../capitalize/SKILL.md) | O piloto foi rejeitado. O que vale transformar em teste de regressão? |

## Quando sugerir o pstack

Use o istack para decidir o que resolver e avaliar efeitos. Se a decisão já estiver tomada e a pessoa quiser um comando de engenharia, consulte o [adaptador](../impact-mode/references/pstack.md). No Claude Code, ofereça o comando manual apropriado, como `/pstack:tdd` para implementar com testes. Para explorar o próprio pstack, indique `/pstack:poteto-help`. No Codex, não pressuponha que exista uma instalação do pstack.

Exemplo de orientação para “quero reduzir custos de infraestrutura e não sei por onde começar”:

Comece por definir qual gasto justifica uma intervenção e qual nível de serviço precisa ser preservado.

```text
/istack:challenge-the-problem Quero reduzir custos de infraestrutura. Ajude a separar desperdício de capacidade necessária e identificar os dados mínimos para decidir. Apenas análise.
```

Se houver perda relevante, use `/istack:diagnose-system` para localizar a causa. Se já houver opções concorrentes, compare o retorno com `/istack:evaluate-leverage`. Quando houver uma hipótese testável, desenhe o piloto com `/istack:design-experiment`.
