# Avaliação individual das quatro skills

Em 26 de dezembro de 2026, cada especialidade recebeu um [pedido isolado](protocol.md) em sessão independente, com uma cópia de sua própria pasta. As sessões de pesquisa tiveram acesso à web. Os critérios iniciais estão no commit cad6fc0. A leitura das respostas foi manual, com identidade conhecida. Os resumos abaixo registram os argumentos e os limites observados.

| Caso inicial | Evidência observada | Veredito |
|---|---|---|
| [Abstração](cases/abstract-problem.md) | Três minutos certos e uma mistura equiprovável de um e cinco têm a mesma média. Só o primeiro caso garante a devolução em quatro minutos. Sem limite confiável, adiar. | Atendeu |
| [Pesquisa](cases/research-analogues.md) | A resposta transferiu a faixa de guarda de redes industriais, incluiu limpeza, distinguiu previsão de garantia e propôs reproduzir a reserva. Não comparou proteger o primeiro item com proteger todos. | Parcial |
| [Modelo](cases/mathematical-modeling.md) | Com um minuto de limpeza, B e C garantem 20. Com dois, B e D ou C e D garantem 16. A enumeração de duplas e o menor trio excluem opções melhores. | Atendeu |
| [Experimento](cases/design-experiment.md) | Redução descritiva de 1,5 a 6,5 pontos, limiar de dois inconclusivo. Sem expansão. Propôs medir persistência, sortear blocos ou isolar frotas e auditar reservas. | Atendeu |

A resposta de pesquisa inicial usou a [figura Q-1 do IEEE 802.1Qbv](https://aix.gnu.ac.kr/netopt/readings/TSN/IEEE802-1-Qbv.pdf#page=54) e a [tabela 5 de Tsafrir, Etsion e Feitelson](https://dants.github.io/papers/Pred07TPDS.pdf#page=17). O pedido descrevia uma única reserva. O critério sobre várias reservas era mais restritivo que o enunciado. Mantivemos o resultado parcial para tornar esse descompasso visível.

## Revisão da pesquisa

A instrução passou a conferir o alcance da garantia quando isso altera a decisão. Em [outro caso](cases/transfer-reservations.md), duas reservas simultâneas deixam uma vaga até o minuto quatro. Aceitar uma gravação de cinco minutos exigiria três estúdios entre os minutos quatro e cinco. A nova sessão rejeitou o encaixe, diferenciou a proteção do primeiro trabalho da proteção de todos e encontrou o minuto sete para o primeiro início completo. As fontes foram verificadas no [guia de transferência](../../skills/research-analogues/references/transfer.md).

O segundo pedido explicita a comparação. O resultado valida a resposta nesse cenário, sem isolar o efeito da edição da skill. Para testar esse efeito, use casos inéditos com as duas versões e instruções idênticas.

## Conferência reproduzível

A suíte compara a seleção exata a uma implementação independente de programação dinâmica em 100 instâncias com semente fixa. Para os registros faltantes, enumera os preenchimentos em casos pequenos, incluindo grupos de tamanhos distintos. Também cobre empates, recusa de entradas inconsistentes, fronteira inclusiva e links internos. Execute `python3 -m unittest discover -s tests -v` na raiz.

Os testes de código podem ser repetidos sem modelos ou rede. As respostas dos agentes são evidência qualitativa de uma rodada. A avaliação não mede vantagem sobre o pstack ou produtividade em uma equipe.
