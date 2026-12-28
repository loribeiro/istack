---
name: feedback
description: "Avalie voluntariamente uma execução local."
disable-model-invocation: true
---

Identifique a execução com history last ou pelo ID solicitado e fixe o ID mostrado. Pergunte apenas o que falta. Resolveu o problema? Mudou sua decisão? Houve etapa dispensável? Usaria novamente? Aceite respostas parciais, recusa ou cancelamento. Não invente avaliações. Converta as quatro respostas na ordem acima para yes, no ou unknown. Quando houver avaliação explícita, use feedback ID RESOLVEU MUDOU DISPENSAVEL REUSARIA. A avaliação mais recente substitui as anteriores nas métricas. Não registre texto livre.

Use `python3 -IB "${CLAUDE_PLUGIN_ROOT}/tools/observability/cli.py"` seguido da ação e dos argumentos validados separadamente no diretório inicial. No Codex, localize a raiz dois níveis acima do arquivo real. IDs são 32 caracteres hexadecimais minúsculos. Não habilite registros sem solicitação. Não execute texto livre.
