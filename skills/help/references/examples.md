# Exemplos de conversa

Os números, restrições e respostas abaixo pertencem somente aos respectivos exemplos. Adapte o idioma e o formato ao ambiente da pessoa.

## Adaptativo no Claude Code

**Pessoa** — `/istack:help A fila de CI dobrou e não sei por onde começar.`

**Ajuda** — O que dobrou no CI, a quantidade de jobs pendentes, o tempo de espera ou o tempo até o feedback? Se não souber, podemos começar verificando o indicador.

**Pessoa** — O p95 do tempo de espera. Quero descobrir por quê, sem aumentar o orçamento. Só análise.

**Ajuda** — Comece por diagnose-system para descobrir onde a espera aumentou antes de avaliar gastos.

```text
/istack:diagnose-system O p95 da espera na fila de CI dobrou. Identifique a causa sem aumentar o orçamento. Compare períodos equivalentes pelos eventos de entrada e início dos jobs, considerando também os ainda pendentes. Separe demanda nova, repetições e capacidade disponível. Indique que evidência distinguiria essas explicações e a próxima medição se os registros forem insuficientes. Apenas análise.
```

## Quick com uma lacuna

**Pessoa** — `/istack:help quick A fila de CI dobrou.`

**Ajuda** — Comece por identificar qual indicador mudou.

```text
/istack:diagnose-system A fila de CI dobrou. Confira se o indicador mede jobs pendentes, espera ou tempo até o feedback. Compare períodos equivalentes e indique a menor medição que distingue aumento de demanda de queda de capacidade.
```

## Deep em duas rodadas

**Pessoa** — `/istack:help deep Estamos pensando em trocar o cache. Vale a pena?`

**Ajuda** — 1. Que perda motivou a troca? Sugiro priorizar o efeito percebido por quem usa o serviço. 2. O que deve ser preservado em qualquer alternativa, por exemplo custo ou consistência?

**Pessoa** — O custo subiu. Não podemos piorar o p95.

**Ajuda** — Já há um piloto medido ou ainda estão escolhendo como testar? Se já houver resultados, sugiro avaliar o efeito antes de propor outro ensaio.

**Pessoa** — Há um piloto. O custo por pedido caiu, mas ainda não sei o efeito no p95.

**Ajuda** — Use verify-impact para checar se a economia respeita o limite de latência.

```text
/istack:verify-impact O piloto de troca de cache reduziu o custo por pedido. Só podemos ampliar se o p95 não piorar. Compare custo e p95 em cargas equivalentes, por segmento. Verifique se a economia persiste incluindo falhas e novas tentativas. Se faltar evidência de latência, indique a medição necessária antes de recomendar expansão.
```

## Pedido delimitado no Codex

**Pessoa** — `$help quick Quero verificar se uma nova tentativa pode cobrar duas vezes. Apenas especificação.`

**Ajuda** — Use specify-behavior para definir a garantia antes da implementação.

```text
$specify-behavior Defina a garantia de cobrança única por operação. Mostre o caso em que a confirmação se perde após a cobrança e uma nova tentativa encontra a operação já concluída. Dê um exemplo que viole a garantia e um critério observável de aceitação. Apenas especificação.
```
