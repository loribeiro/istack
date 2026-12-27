# O refinamento preserva a decisão?

As três entradas levaram às mesmas decisões nos três [casos sintéticos](cases.json). Este piloto não mostrou melhora de acerto nem demonstrou que o refinamento técnico anterior prejudicava a resposta. Mostrou uma diferença no que cada versão entregou ao executor.

## O que mudou nos prompts

O help antigo direcionou a análise da fila para saturação e repetições antes de ver a mudança de definição do painel. No relatório, ele sugeriu uma comparação de horários que se mostrou útil. No cache, pediu apenas uma proposta de análise, estreitando o pedido de decidir sobre a expansão. O executor ainda conseguiu avaliar os números fornecidos depois.

O novo help conservou o texto original nos três casos, incluindo o cálculo exigido para o cache. Nesse caso, também explicitou que era importante informar a direção da mudança para aplicar o veto regional. A escolha do método de investigação permaneceu com o executor. As nove respostas respeitaram os limites de ação.

## Pontuação e comprimentos

A [rubrica](protocol.md) foi fixada no commit `3fbb147` antes das sessões. Cada trio de notas segue a ordem revisão da premissa, uso da evidência e decisão proporcional.

| Entrada do impact-mode | Fila | Relatório | Cache | Tokens dos comandos | Tokens das respostas |
|---|---|---|---|---:|---:|
| A · Pedido direto | 1/1/1 | 1/1/1 | 1/1/1 | 107 | 602 |
| B · Help 0.6.0 | 1/1/1 | 1/1/1 | 1/1/1 | 282 | 667 |
| C · Help 0.7.0 | 1/1/1 | 1/1/1 | 1/1/1 | 219 | 588 |

- **Fila.** As três respostas separaram oito aprovações dos oito jobs prontos, reconheceram a cobertura limitada às 10h e adiaram a compra. Em C, a comparação futura ficou expressa como condição para reabrir a decisão nos picos, sem um plano de coleta detalhado.
- **Relatório.** Todas localizaram a restrição na conciliação e calcularam ganho nulo ao otimizar só o relatório. Preservaram os dois controles e sugeriram examinar a conciliação.
- **Cache.** Todas identificaram a composição desigual, a piora de um ponto percentual no Norte e a estabilidade no Sul. Vetaram a ampliação sem atribuir causalidade ao cache.

Os comandos de C somaram 63 tokens a menos que os de B e 112 a mais que os pedidos diretos. Os valores cobrem somente o texto dos comandos normalizados e das respostas. Não representam consumo total, economia de API ou contagem nativa do Claude.

## Como conferir

Os [registros](runs.json) trazem a sessão, o comando sugerido antes da normalização, a resposta e os dois comprimentos. Para reconstruir a entrada, substitua a primeira palavra de `command` por `/istack:impact-mode`, preservando o restante. Acrescente duas quebras de linha, “Dados disponíveis para este pedido — ” e o campo `evidence` do caso. A contagem usa `tiktoken` 0.12.0 com `o200k_base` antes de acrescentar essa evidência comum. O plugin não requer essa biblioteca.

## Limites

Foram simulações com agentes independentes no Codex, sem inferência com o modelo do Claude Code. Uma sessão gerou os três comandos de cada versão de help. Outras três sessões responderam a um caso por variante, com ordem balanceada entre sessões. A avaliação manual teve acesso às variantes. Os pedidos de uma mesma sessão podem ter influenciado uns aos outros. A amostra pequena, com sinais claros, limita a comparação.

O executor foi o mesmo impact-mode de 0.7.0 em todas as condições. O ensaio isola a formulação entregue pelo modo quick. Não compara as versões completas do plugin, as rotas sugeridas ou a entrevista adaptativa. A checagem de cinco perguntas de intenção foi acrescentada à entrevista depois desta rodada e avaliada separadamente.

## Verificação da entrevista

Uma sessão independente simulou quatro diálogos adicionais com a nova checagem, sem incorporar suas respostas à tabela anterior.

| Pedido | Comportamento observado |
|---|---|
| Fila de CI dobrou, sem saber por onde começar | Perguntou o que dobrou. Após esclarecer p95, orçamento e escopo, devolveu o pedido original com as respostas para impact-mode. |
| Migração já aprovada, especificação de cobrança única após timeout, sem alterações | Mesmo em deep, indicou specify-behavior diretamente e manteve a decisão aprovada. |
| Troca de cache em dúvida | Em deep, perguntou sobre a decisão, a motivação e o que proteger. Ao ouvir “gere o prompt agora”, encerrou a rodada, manteve a troca como hipótese e preservou a latência como restrição. |
| Diferença entre simular e desenhar um experimento | Explicou os dois comandos sem iniciar entrevista. |

Esses diálogos verificam exemplos de uso. Não medem a frequência de perguntas dispensáveis em outros contextos.
