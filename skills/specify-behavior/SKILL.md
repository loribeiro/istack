---
name: specify-behavior
description: "Defina um contrato de comportamento antes de implementar mudanças com concorrência, retries, efeitos externos ou ambiguidade de domínio. Use para escolher entre exemplos, máquina de estados e modelo formal."
---

# Especificar comportamento

Defina identidade lógica, tentativa, versão e instante de eficácia. Modele ações atômicas apenas onde o mecanismo real as sustenta. Se autorização e uso puderem intercalar com uma edição, represente os três passos.

| Obrigação | Evidência mínima |
|---|---|
| Segurança | Estado proibido e a menor história que o alcança em uma variante defeituosa |
| Progresso | O que deve terminar, sob quais garantias do ambiente e um caso de espera indefinida |
| Prazo | Relógios, limites inclusivos ou exclusivos e efeito de espera, queda e retomada |
| Correspondência | Campo, efeito durável ou rastro que revela cada estado decisivo |

Use exemplos de fronteira para decisões locais. Se a ordem importar, enumere transições e casos de duplicação, resposta perdida, reinício e resultado incerto. Distinga terminar uma tentativa de completar uma obrigação. Justifique fairness por mecanismos reais.

Para muitas intercalações, modele um domínio finito e registre propriedades configuradas, limites e contraexemplos. Para ligar uma propriedade ao código ou manter a verificação após mudanças, consulte as rotas de verificação formal no [adaptador do pstack](../impact-mode/references/pstack.md). Um resultado não executado continua como proposta. Entregue o contrato, teste positivo, mutação negativa e risco residual.
