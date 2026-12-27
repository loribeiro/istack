# Exemplos de conversa

Use apenas os fatos do caso atual. Os exemplos mostram como separar a fala original de esclarecimentos e de escolhas em aberto.

## Adaptativo no Claude Code

**Pessoa** — `/istack:help A fila de CI dobrou e não sei por onde começar.`

**Ajuda** — O que dobrou no CI? Se você só viu o alerta, pode dizer “não sei”.

**Pessoa** — O p95 do tempo de espera. Quero decidir se vale intervir, sem aumentar o orçamento. Só análise.

**Ajuda** — Use impact-mode para avaliar se a mudança justifica alguma ação.

```text
/istack:impact-mode
Pedido original — A fila de CI dobrou e não sei por onde começar.
Esclarecimento — O indicador é o p95 do tempo de espera. Quero decidir se vale intervir, sem aumentar o orçamento. Só análise.
Ainda não sabemos se houve prejuízo relevante. Justifique a recomendação, inclusive se for manter a situação atual.
```

## Quick com uma lacuna

**Pessoa** — `/istack:help quick A fila de CI dobrou.`

**Ajuda** — Use impact-mode para avaliar a relevância da mudança.

```text
/istack:impact-mode
Pedido original — A fila de CI dobrou.
O indicador e o impacto ainda não estão claros. O que podemos concluir sobre a necessidade de agir?
```

## Deep em duas rodadas

**Pessoa** — `/istack:help deep Estamos pensando em trocar o cache. Vale a pena?`

**Ajuda**

1. Que resultado vocês querem melhorar?
2. O que precisa ser preservado?

**Pessoa** — O custo subiu. Não podemos piorar o p95.

**Ajuda** — A escolha ainda está no papel ou vocês já têm resultados da mudança?

**Pessoa** — Há um piloto. O custo por pedido caiu, mas ainda não sei o efeito no p95.

**Ajuda** — Use verify-impact para avaliar se o piloto justifica ampliar a mudança.

```text
/istack:verify-impact
Pedido original — Estamos pensando em trocar o cache. Vale a pena?
Esclarecimentos — O custo motivou a proposta. No piloto, o custo por pedido caiu. Não podemos piorar o p95 e ainda não sabemos como ele mudou.
Que decisão esses resultados sustentam? Indique o que continua em aberto.
```

## Resultado delimitado no Codex

**Pessoa** — `$help quick Quero identificar a causa do aumento da espera no CI. Apenas análise.`

**Ajuda** — Use diagnose-system para investigar a causa.

```text
$diagnose-system Quero identificar a causa do aumento da espera no CI. Apenas análise. Mostre o que sustenta a explicação ou por que os dados são insuficientes.
```

## Método escolhido pela pessoa

**Pessoa** — `/istack:help quick Compare as duas políticas por simulação. Use a mesma carga nas duas. Não faça deploy.`

**Ajuda** — Use simulate para respeitar a comparação solicitada.

```text
/istack:simulate Compare as duas políticas por simulação. Use a mesma carga nas duas. Não faça deploy. Mostre os resultados comparáveis e as limitações.
```

## Grill-me com correção

**Pessoa** — `/istack:help grill-me Quero aumentar a capacidade do CI.`

**Ajuda** — A ampliação já foi decidida ou você quer avaliar se ela vale a pena?

**Pessoa** — Quero avaliar. O p95 da fila subiu. Não altere nada.

**Ajuda** — Se a fila diminuir e o tempo até o resultado continuar igual, isso já seria sucesso?

**Pessoa** — Sim, quero menos espera na fila.

**Ajuda** — Vamos avaliar se ampliar capacidade reduz o p95 da fila, só em análise. É isso que você quer?

**Pessoa** — Na verdade, quero reduzir o p95 até o primeiro teste falhar.

**Ajuda** — Então a decisão é se ampliar capacidade antecipa a primeira falha no p95, sem alterar o CI. É isso que você quer?

**Pessoa** — Sim.

**Ajuda** — Use impact-mode para avaliar o ganho esperado.

```text
/istack:impact-mode
Pedido original — Quero aumentar a capacidade do CI.
Acordo confirmado — Avaliar se ampliar capacidade reduziria o p95 até a primeira falha. Só análise, sem alterações. O p95 da fila subiu. Mostre o que os tempos das etapas sustentam e indique se faltam dados para recomendar a ampliação.
```
