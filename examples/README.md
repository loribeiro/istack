# Vale dobrar o número de workers de exportação?

**Recomendação para o caso fictício.** Reserve a verba até reconciliar os atrasos por pedido. Aumentar a renderização pode ser útil durante um pico. Com demanda sustentada de 10 pedidos por minuto e capacidade de 9 publicações, a fila cresce pelo menos um pedido por minuto mesmo com renderização instantânea.

## O que os dados permitem afirmar

O [recorte](../evals/cases/exports.md) tem 600 pedidos, 900 tentativas e 480 publicações. Há 180 tentativas aguardando e 120 pedidos sem entrega. Os denominadores medem coisas distintas. A publicação só consegue liberar 90 dos 120 pendentes nos próximos dez minutos. Como todos entraram até o minuto 60, ao menos 30 perdem o prazo, mesmo que nenhuma nova chegada tenha prioridade. O p95 de 7 minutos dos concluídos não descreve essas ausências.

## O que acrescentamos para simular

Execute `python3 examples/exports.py` na raiz. O cenário usa filas FIFO, dez pedidos por minuto e duas tentativas adjacentes para os cinco primeiros de cada minuto. Cada repetição é redundante por construção. O primeiro resultado basta, as tentativas sempre funcionam, a publicação pode consumir a saída no mesmo minuto e a fila drena após cessarem as entradas. O prazo inclui o minuto 10. O p95 final usa o posto superior da coorte completa.

| Plano | Tentativas totais | Fila de renderização em 60 min | Fila de publicação em 60 min | Publicados em 60 min | No prazo após drenar | p95 final (min) |
|---|---:|---:|---:|---:|---:|---:|
| Atual | 900 | 180 | 0 | 480 | 377 | 15 |
| Dobrar renderização | 900 | 0 | 60 | 540 | 600 | 7 |
| Consolidar | 600 | 0 | 60 | 540 | 600 | 7 |
| Ampliar publicação | 900 | 180 | 0 | 480 | 377 | 15 |
| Consolidar e ampliar publicação | 600 | 0 | 0 | 600 | 600 | 1 |

**Limite de calibração.** A referência reproduz os volumes do enunciado. O p95 dos 480 já publicados no minuto 60 é 12 minutos no simulador e 7 no recorte. O p95 de 15 minutos na tabela inclui a drenagem. Os dados agregados não identificam a política real de chegada, repetição ou priorização. Os ganhos acima valem para o modelo.

## Experimento que muda a decisão

Sob as premissas sintéticas, consolidar tem os mesmos tempos por pedido que dobrar os executores e economiza 300 tentativas. Se o pico durar 180 minutos, os dois planos deixam 180 pedidos abertos ao corte e só 855 de 1.800 terminam no prazo. A vantagem de curto prazo depende da duração do pico.

Antes de escolher uma intervenção, reconstrua a coorte pelo ID lógico e pela versão do relatório. Diferencie reenvio redundante de recuperação de falha ou pedido com parâmetros novos. Meça espera por estágio e idade dos abertos. Em reprodução isolada, preserve o perfil real de chegada e compare os efeitos por versão. Vete qualquer perda ou troca de conteúdo. Se o modelo continuar divergindo nos tempos observados, revise o diagnóstico antes de testar em produção.

O teste automatizado compara os tempos individuais das duas políticas e verifica o horizonte estendido. A igualdade no simulador não autoriza consolidar tentativas reais.
