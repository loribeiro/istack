---
name: mathematical-modeling
description: "Formule e resolva decisões quantitativas de engenharia com restrições de capacidade, prazo ou custo. Use para derivar limites, comparar políticas e localizar quando a recomendação muda."
---

# Modelar uma escolha verificável

Identifique a decisão e a referência antes da fórmula. Se uma conta de conservação ou um contraexemplo resolver a questão, entregue essa evidência e pare. Quando for preciso comparar modelos, consulte o [guia de formulação](references/formulation.md).

## Do contrato à matemática

1. **Declare o conjunto viável.** Dê nome, domínio e unidade a índices, variáveis controláveis, parâmetros e resultados. Registre se cada parâmetro foi medido, informado, estimado ou assumido. Distinga limite rígido, valor típico e percentil. Explicite o que se sabe antes da ação.
2. **Escreva o objetivo.** Fixe horizonte, sentido de melhora e regra de desempate quando relevante. Se um dano não pode ser compensado, imponha uma restrição. Para objetivos incompatíveis sem pesos defensáveis, apresente alternativas não dominadas e o limiar que separa as escolhas.
3. **Elimine impossibilidades.** Compare trabalho indispensável com capacidade em cada janela ou corte crítico. Inclua preparação, limpeza, reservas e recursos simultâneos. Diga quando a conta é só necessária. Demonstre suficiência com uma alocação executável ou prova adequada. Se inviável, explicite qual limite teria de mudar.
4. **Resolva o caso mínimo.** Compare com a política atual e uma alternativa barata. Verifique extremos, fronteiras inclusivas, arredondamento e integridade. Para um ótimo, apresente prova, limite atingido ou enumeração completa. Rotule heurísticas e informe a lacuna conhecida. Confira o resultado com outra conta ou implementação independente.
5. **Ataque a conclusão.** Altere o parâmetro que mais ameaça a escolha até achar o ponto de troca. Depois rompa uma premissa estrutural, como independência ou execução sem interrupção. Compare custo, folga e perda na alternativa descartada. Para incerteza conjunta, explique quais combinações são admissíveis.

## Entrega

Abra com a escolha e a condição que a inverte. Inclua uma conta auditável, os limites de aplicação, o dado que mais vale medir e uma previsão testável. Se o ótimo exigir conhecer o futuro, use-o apenas como referência e derive uma regra executável com os sinais disponíveis.

Para um único recurso livre até uma reserva e poucos itens indivisíveis, o [enumerador](scripts/window.py) verifica todas as combinações e preserva empates. Use somente se as premissas do guia couberem. Não generalize a solução para múltiplos recursos ou chegadas futuras.
