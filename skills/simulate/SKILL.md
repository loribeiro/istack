---
name: simulate
description: "Construa uma simulação reproduzível e compare políticas de um sistema com capacidade limitada, dinâmica temporal ou cenários de falha antes de um piloto."
---

# Simular uma intervenção

Estabeleça uma previsão independente do código e documente regras do relógio, ordem de empates, condição inicial, aquecimento, fronteira final e drenagem. Separe gerador de carga, política, evolução do sistema e medição. A política só enxerga o passado disponível.

Reutilize entradas e sementes entre alternativas para eventos exógenos. Recalcule repetições, bloqueios e filas se dependerem da política. Preserve identificadores e motivos de ausência. Verifique conservação do fluxo, limites de capacidade e equivalência de políticas idênticas.

Comece por um caso resolvido à mão. Introduza um defeito que a medição precisa detectar. Varie carga, atraso, falha comum e pelo menos uma premissa que favoreça a candidata. Informe a primeira divergência por caso, além do agregado. Explicite se a variação se deve a sorteio, premissa estrutural ou mudança de ambiente.

Entregue código executável se solicitado, comando, parâmetros, resultados e restrições. Sem execução, chame as saídas de previsões. Simulação permite descartar uma política ruim sob premissas declaradas. Para expandir uma política, valide também as premissas e o efeito real.
