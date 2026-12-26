---
name: abstract-problem
description: "Represente um problema de decisão em termos de estado, observações, ações, custos e restrições. Use para escolher uma família de modelos ou detectar perda de informação na representação."
---

# Abstrair para decidir

Comece com o verbo decisório. Descreva a unidade, o horizonte, quem controla cada ação, o que se sabe naquele instante e o objetivo com unidade. Separe estado real, observação parcial e efeito da política sobre a próxima observação.

**Colisão.** Encontre dois históricos que produzam o mesmo estado resumido e peçam ações diferentes. Acrescente apenas o sinal que os distingue, ou exponha a incerteza se for inacessível. Exemplo de fila vazia ao fechar o dia tanto com atendimento contínuo quanto com liberação tardia em lote.

**Excesso.** Remova uma variável e identifique qual previsão, decisão ou obrigação mudou. Se nada mudou, guarde a condição que faria essa variável voltar a importar.

Escolha a representação mais barata. Espera e recursos sugerem filas, custos acoplados sugerem otimização com restrições, interleavings sugerem transições e invariantes, tempo até um evento com observação incompleta sugere análise de duração. Exija uma previsão que diferencie dois modelos se a escolha alterar a ação.

Retorne um mapa entre termos do domínio e variáveis, condições de validade, uma referência simples e um caso que a representação deixa de explicar. Não introduza uma distribuição por conveniência sem testar a consequência.
