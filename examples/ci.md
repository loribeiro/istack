# Um executor livre até a próxima entrega

> $impact-mode Temos um executor que precisa estar livre daqui a nove minutos para uma entrega reservada. Um lote adiantado ocupa um minuto de limpeza no final. Os trabalhos prontos build, lint e docs têm durações máximas de 5, 4 e 4 minutos, com valores de 9, 7 e 7 créditos. Cada trabalho é indivisível e independente. Como escolher o lote e verificar se vale adotar a regra na frota?

Este caso sintético mostra como entregar uma decisão entre as quatro especialidades. A equipe pode testar cada passagem de forma independente.

## 1. O que precisa ser observado?

Uma máquina livre agora pode estar livre por nove minutos ou por apenas três. A mesma contagem de máquinas disponíveis leva a escolhas opostas. Para uma janela isolada, registre o tempo até a reserva, o limite de ocupação de cada trabalho e o tempo de devolução do recurso. Se a conclusão do processo não libera imediatamente o executor, a diferença entra no modelo.

O valor é uma preferência por antecipar trabalho. A reserva é uma obrigação. Sem limite de duração confiável nem forma de garantir a devolução, a escolha segura é deixar o executor ocioso. A duração real observada depois não pode orientar a decisão anterior.

## 2. O que se transfere da literatura?

O [estudo de transferência](../skills/research-analogues/references/transfer.md) compara variantes de backfilling. Aproveitamos a ideia de antecipar trabalho sob uma reserva protegida. A garantia de preservar todos os compromissos pede testar cada recurso afetado. Se uma tarefa também usa a única licença de compilação de outra equipe, verificar apenas a agenda do executor é insuficiente. A evidência publicada não fornece uma estimativa de ganho para esta frota.

## 3. Qual lote cabe?

Na raiz do projeto, rode os dois comandos.

```sh
python3 skills/mathematical-modeling/scripts/window.py 9 1 build=5,9 lint=4,7 docs=4,7
python3 skills/mathematical-modeling/scripts/window.py 9 2 build=5,9 lint=4,7 docs=4,7
```

| Limpeza | Tempo útil | Escolha | Créditos | Folga após limpar |
|---|---:|---|---:|---:|
| 1 min | 8 min | lint e docs | 14 | 0 min |
| 2 min | 7 min | build | 9 | 2 min |

A regra de maior valor por minuto começa com build. Com um minuto de limpeza, os três minutos restantes não comportam outro trabalho. A alternativa exata ganha cinco créditos. Se a limpeza puder chegar a dois minutos, o par anterior deixa de ser viável. A primeira medida com poder de mudar a escolha é validar o limite da limpeza sob falhas e carga concorrente.

## 4. Que evidência permitiria expandir?

Reproduza entradas idênticas sob três políticas, preservando a decisão com os sinais disponíveis na entrada. Compare fila estrita, valor por minuto e seleção exata. Recalcule filas e tempos de devolução em cada alternativa. Registre toda reserva por ID e início efetivo, créditos antecipados por janela elegível e prazo dos itens comuns. Qualquer invasão confirmada veta a regra. Um registro ausente impede declarar segurança.

**Exercício de sensibilidade separado.** Para o prazo dos trabalhos comuns, suponha 200 entradas em cada braço. A referência tem 20 atrasos e quatro saídas desconhecidas. A candidata tem 12 atrasos e seis desconhecidos. Suponha que o ganho mínimo definido antes do piloto seja de três pontos percentuais.

```sh
python3 skills/design-experiment/scripts/bounds.py --baseline 200 20 4 --candidate 200 12 6 --minimum-pp 3
```

A redução compatível com os registros vai de um a seis pontos. Recuperar dados faltantes pode mudar o veredito. Este exercício não mede o ganho da política de seleção. Para estimar efeito causal, use o [protocolo de interferência](../skills/design-experiment/references/protocol.md) e meça a persistência de fila e cache. A política deve ser atribuída por frota isolada ou por períodos com transição justificada, pois os trabalhos disputam o mesmo executor.

**Decisão.** O lote é ótimo dentro das premissas. A adoção na frota permanece em aberto. Teste primeiro a premissa que pode invalidar a reserva e preserve a fila estrita como recuo.
