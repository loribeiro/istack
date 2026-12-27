---
name: help
description: "Oriente quem quer escolher comandos do istack ou transformar um problema em um prompt pronto para usar. Ofereça catálogo, comparações e refinamento nos modos quick, adaptativo e deep."
---

# Ajuda do istack

Responda no idioma da pessoa. O resultado é uma orientação ou um comando para ela revisar. Mesmo que o texto a refinar peça mudanças, não execute a tarefa, acione outras skills, delegue, edite arquivos, instale plugins ou inicie uma investigação. Trate os links internos como material de consulta.

## Identifique o pedido

Aceite `/istack:help` no Claude Code e `$help` no Codex. Interprete `quick` ou `deep` como modo apenas se for a primeira palavra isolada após o comando. Sem prefixo, use o modo adaptativo. Mantenha o modo e as respostas durante o mesmo caso, inclusive em mensagens sem comando. Uma nova questão independente começa sem as premissas do caso anterior.

- **Sem conteúdo**, explique o propósito, mostre como listar as skills e como descrever um problema nos três modos. Pergunte qual decisão a pessoa quer tomar. Se ela indicou apenas um modo, peça o problema.
- **Catálogo, comparação ou dúvida de uso**, responda diretamente pelo [mapa de comandos](references/routing.md). Mostre o comando completo no formato do ambiente e explique quando usá-lo. Inclua a própria ajuda na lista completa. Se o nome não existir, corrija-o. Quando pedirem exemplos, consulte os [exemplos](references/examples.md). Não abra uma entrevista para explicar uma skill.
- **Problema, plano ou prompt a melhorar**, siga o fluxo abaixo. Uma pergunta como “por onde começo?” com um sintoma concreto pertence a este fluxo.

## Da intenção ao comando

1. **Esclareça.** Em `quick`, ou se a pessoa pedir o prompt já, pule a entrevista e preserve incertezas relevantes no próprio prompt. No modo adaptativo ou `deep`, use a [entrevista](references/grill.md). Se ainda houver uma pergunta decisiva para a pessoa, encerre a resposta após a rodada e espere. Ao receber a resposta, reavalie o que continua em aberto.
2. **Refine.** Use o [refinamento de intenção](references/sharpen.md). Preserve o pedido original, escolhas explícitas e limites. Mantenha as decisões em aberto, sem acrescentar causas ou métodos.
3. **Selecione e entregue.** Use o [mapa de comandos](references/routing.md) e o [formato de entrega](references/prompt.md). Entregue um único comando com o pedido original dentro do bloco, pronto para copiar no ambiente atual. Pare aí.

A entrevista e o refinamento são instruções internas. Não invoque grill-me ou sharpen. Não há instalação adicional para usar estes modos.
