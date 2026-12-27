# Especificar comportamento

Defina identidade lógica, tentativa, versão e instante de eficácia. Modele ações atômicas apenas onde o mecanismo real as sustenta. Se autorização e uso puderem intercalar com uma edição, represente os três passos.

| Obrigação | Evidência mínima |
|---|---|
| Segurança | Estado proibido e a menor história que o alcança em uma variante defeituosa |
| Progresso | O que deve terminar, sob quais garantias do ambiente e um caso de espera indefinida |
| Prazo | Relógios, limites inclusivos ou exclusivos e efeito de espera, queda e retomada |
| Correspondência | Campo, efeito durável ou rastro que revela cada estado decisivo |

Use exemplos de fronteira para decisões locais. Se a ordem importar, enumere transições e casos de duplicação, resposta perdida, reinício e resultado incerto. Distinga terminar uma tentativa de completar uma obrigação. Justifique fairness por mecanismos reais.

Para muitas intercalações, modele um domínio finito e registre propriedades configuradas, limites e contraexemplos. Para concorrência e falhas de ordenação considere TLA+. Siga o [adaptador do pstack](../impact-mode/references/pstack.md) e acione statechart para verificar um modelo existente com TLC. Com autorização de escrita, use create-formal-verification-skill para criar a verificação ou maintain-formal-verification-skill após mudanças. Confira a correspondência entre transições e código. Declare invariantes de estado como INVARIANT no TLC e confira se a verificação cobre estados posteriores ao inicial. Informe configuração, estados explorados, limites e menor contraexemplo disponível. Sem TLC, declare a lacuna. Um resultado não executado continua como proposta. Entregue o contrato, teste positivo, mutação negativa e risco residual.
