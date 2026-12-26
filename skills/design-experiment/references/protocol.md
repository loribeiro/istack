# Protocolo aplicado

## Antes de abrir a amostra reservada

- Registre versão das políticas, hipótese, rival, exposição real, elegibilidade e desfecho primário. Nomeie unidade que recebe a intervenção, unidade que gera a medição e unidade efetivamente independente. Fixe se cada pedido ou cada grupo recebe o mesmo peso. Para volumes diferentes, média de taxas por grupo e taxa global respondem a perguntas distintas.
- Defina referência, alternativa simples, efeito mínimo útil, margem de não inferioridade quando aplicável, limites absolutos por segmento e consequências de violação. Escreva o que fazer se o resultado for impreciso. Evite interpretar ausência de significância como equivalência.
- Congele janela de acompanhamento, tratamento dos casos em aberto, versões dos dados, exclusões, cadência de análise e regras de parada antes da avaliação final. Audite mudanças de composição e aderência ao sorteio. Na presença de troca de braço, preserve a comparação por atribuição original e separe análises por exposição.
- Separe desenvolvimento, piloto de instrumentação e confirmação temporal. Se houver ajuste depois de observar casos reservados, esses casos viram regressões. Abra uma nova coorte para confirmar.

## Filas e interferência

Um agendador que adianta tarefas de um braço pode consumir capacidade do controle. Para responder sobre adoção integral, prefira frotas equivalentes com cotas, filas e caches isolados. Estratifique por carga histórica. Com uma única frota, avalie alternar a política da frota inteira entre blocos sorteados dentro de faixas comparáveis. Evite atrelar uma versão sistematicamente ao turno de pico.

Meça em um piloto independente o tempo até dissipar fila, aquecimento de cache e efeitos de retry. Acompanhe o último trabalho anterior, a ocupação e a taxa de acerto após a troca. Defina antes da coleta a duração dos blocos, o período de transição e uma análise de sensibilidade para efeito residual maior. Preserve a atribuição original dos itens em voo. Conte incidentes de transição também na avaliação de segurança. Se a memória do sistema não puder ser limitada ou modelada, procure isolamento ou reduza a alegação causal.

Referência de desenho temporal — Bojinov, Simchi-Levi e Zhao, [Design and Analysis of Switchback Experiments](https://arxiv.org/abs/2009.00148v4), resumo e discussão do efeito residual. A duração de blocos deve ser justificada no sistema local.

## Incertezas diferentes exigem respostas diferentes

| Origem | Como investigar |
|---|---|
| Registros faltantes | Reconcilie fontes e mostre limites extremos para a coorte observada |
| Poucas unidades independentes | Use variação entre as unidades sorteadas e inferência compatível com o desenho |
| Mudança no regime de demanda | Repita em período reservado e preserve o perfil por segmento |
| Contaminação entre braços | Procure efeitos cruzados e redesenhe o sorteio ou a exposição |

**Dimensionamento.** Estime variação entre frotas ou blocos históricos, sazonalidade e correlação temporal. Reproduza o esquema de atribuição planejado sobre períodos históricos sem efeito e com um efeito imposto, incluindo perdas plausíveis. Varie o número de blocos até satisfazer critérios previamente acordados de falso positivo e poder. Se faltarem histórico ou metas, diga quais valores faltam. Evite calcular tamanho com base no número bruto de tarefas dependentes.

**Análise.** Reporte magnitude e incerteza. Com grupos independentes suficientes, reamostre grupos inteiros e preserve estratos e pares. Para alternância com dependência, reproduza a randomização admitida pelo desenho e explicite a hipótese testada. Não embaralhe pedidos individuais. Registre segurança continuamente. Só encerre por eficácia na data planejada ou com regra sequencial calibrada.

## Limites para um desfecho binário

Após o prazo, há N entradas, F violações confirmadas e U casos sem observação conclusiva. A taxa realizada está em [F/N, (F+U)/N]. Para benefício definido como taxa atual menos taxa candidata, o mínimo subtrai o pior caso da candidata do melhor da atual. O máximo faz o inverso. Os extremos supõem liberdade para atribuir os desconhecidos. Informação adicional ou restrições pareadas podem estreitar o conjunto.

Execute na pasta da skill. Cada tripla representa entradas, falhas confirmadas e casos desconhecidos. O último argumento usa pontos percentuais.

```sh
python3 scripts/bounds.py --baseline 200 20 4 --candidate 200 12 6 --minimum-pp 3
```

A referência varia de 10% a 12% e a candidata de 6% a 9%. O benefício descritivo varia de 1 a 6 pontos. A meta de três pontos permanece aberta. Estes limites não cobrem erro amostral, interferência ou veto de segurança. O utilitário nunca autoriza expansão.

## Decisão operacional

Defina quem pode suspender a exposição, um sinal de parada independente da métrica otimizada e uma rota de recuperação que não repita efeitos já executados. Antes de expandir, confira cobertura, ganho mínimo, incerteza e todos os vetos. Uma perda grave pode exigir contenção mesmo sem evidência de causalidade da mudança.
