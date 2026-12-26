---
name: diagnose-system
description: "Investigue degradação de serviço, filas, repetições ou divergência entre uma métrica local e o resultado entregue. Reconstrua o fluxo para distinguir restrições e testar causas rivais."
---

# Diagnosticar o sistema

Escolha uma unidade útil, identidade, versão, início e fim observável. Separe pedidos, tentativas, conclusões únicas e efeitos confirmados. Indique exatamente quem entra no denominador, inclusive trabalho aberto. Um timeout pode esconder um efeito já ocorrido.

- Reconstrua um caso típico, um ruim e um caso protegido que a hipótese favorita previa que falharia. Aponte a primeira divergência verificável. Onde faltam rastros, nomeie a lacuna.
- Reconcilie saldo final = inicial + entradas − saídas, na mesma fronteira e unidade. Conte retornos por fila, sem fabricar nova demanda lógica. Confira idade dos abertos, esperas, concorrência e lotes. Calcule percentis a partir das durações de cada caso completo.
- Diferencie gatilho, mecanismo, recurso limitante e intervenção. Procure ciclos em que demora gera demanda adicional. Para cada rival plausível, indique previsão exclusiva, sinal que a enfraquece e a medida de menor custo que a distingue. Admitir causas simultâneas evita um falso vencedor.
- Teste o contrafactual de aliviar uma restrição. Onde a carga aparecerá depois? Compare pelo prazo, qualidade e custo do efeito útil. Diga em qual faixa de carga a previsão vale.

Conclua com fatos, inferências, próximo teste e regra de recuo. Quando um painel exclui casos ausentes, reconstrua a coorte pela entrada antes de declarar melhoria.
