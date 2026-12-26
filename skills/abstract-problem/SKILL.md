---
name: abstract-problem
description: "Transforme problemas de engenharia em decisões observáveis. Use ao escolher uma representação, distinguir modelos concorrentes ou descobrir por que estados aparentemente iguais exigem ações diferentes."
---

# Abstrair para decidir

Comece pela decisão concreta. Descreva quem escolhe qual ação, sobre qual unidade, em que instante, até quando e com qual consequência. Retire nomes de produtos e soluções propostas até conseguir reconhecer o mesmo problema em outra área. Preserve obrigações, direitos de decisão, identidades, dependências e relógios.

## Separe o que existe do que se sabe

Reconstrua um episódio na ordem em que os sinais ficaram disponíveis. Para cada dado decisivo, marque origem, instante de observação e confiabilidade. O instante de ocorrência e o de registro podem divergir. Se a ação muda o que será observado depois, explicite esse ciclo.

- **Estado** reúne fatos que alteram ações viáveis ou consequências, inclusive os invisíveis ao decisor.
- **Observação** reúne só a informação acessível antes da escolha. Declare quando uma estimativa substitui um limite garantido.
- **Ação** inclui esperar, adquirir informação e recusar a operação quando forem alternativas reais. Identifique quais efeitos são reversíveis.
- **Resultado** distingue obrigação rígida, preferência e indicador substituto. Dê unidade e horizonte a cada quantidade.

## Procure a menor representação que preserve a escolha

1. **Colisão.** Construa duas histórias que o resumo atual torna idênticas. Fixe objetivo e restrições e procure uma ação admissível em uma e proibida ou dominada na outra. Mostre o cálculo ou trace curto. Se a resposta precisa ser a mesma, essa dupla não demonstra perda de informação.
2. **Reparo.** Acrescente o menor sinal observável que separa as histórias. Se ele só aparecer depois, indique quais estados continuam possíveis e qual ação protege todos eles. Quando nenhuma servir, nomeie a medida ou mudança de contrato necessária.
3. **Excesso.** Retire uma variável de cada vez e reconstrua as ações viáveis e sua ordenação. Preserve o que muda um veto ainda que a decisão média permaneça igual. Registre quando reintroduzir o detalhe.

Consulte o [guia de representação](references/representation.md) para estados ocultos, dependência da política e escolha entre famílias. Não converta falta de evidência em uma distribuição conveniente.

## Entrega e retorno

Entregue a regra em linguagem do domínio, um par de histórias que a testa e o sinal que poderia invalidá-la. Em pesquisa ou modelagem subsequente, transfira decisão, informação disponível, objetivo, vetos, dinâmica e fronteira de validade. Se duas famílias sugerem ações opostas, proponha a observação mais barata que as separa. Se falta a definição de sucesso, volte ao diagnóstico antes de escolher a matemática.
