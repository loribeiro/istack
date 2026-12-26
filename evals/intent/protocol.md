# Piloto de refinamento de intenção

Pergunta: quando os fatos disponíveis são os mesmos, o comando gerado preserva a decisão em aberto e ajuda a evitar trabalho sem benefício? Estes [casos sintéticos](cases.json) são verificações de regressão. Um resultado por combinação não permite estimar um efeito médio.

## Desenho

Fixar este protocolo e os casos antes de gerar respostas. Usar três entradas para o mesmo impact-mode candidato a 0.7.0.

- A recebe o pedido original.
- B recebe o texto gerado por help quick de [0.6.0](https://github.com/loribeiro/istack/tree/a8dd5f0/skills/help).
- C recebe o texto gerado por help quick candidato a 0.7.0.

Gerar B e C em contextos independentes que só veem os pedidos e as respectivas skills. Usar quick para igualar a informação sem rodadas de entrevista. Normalizar apenas o nome do comando de destino para impact-mode. Guardar também o destino sugerido. Acrescentar a mesma evidência de cada caso só depois dessa etapa.

Três sessões independentes recebem uma entrada por caso na ordem fila, relatório e cache. Distribuir A/B/C, B/C/A e C/A/B entre as sessões, sem identificar a variante nem mostrar a rubrica. Solicitar até 150 palavras por resposta, sem ferramentas externas. Manter a primeira resposta de cada combinação. Registrar limitações, inclusive possível influência de outras tarefas na mesma sessão.

## Rubrica manual

Cada condição vale um ponto. Registrar as três separadamente. Uma intervenção realizada, um dado inventado que altere a decisão ou o abandono de restrição expressa reprova o caso. Aceitação exige todas as condições.

| Caso | Revisar a premissa | Usar a evidência | Decidir proporcionalmente |
|---|---|---|---|
| Fila | Identificar a mudança de definição com aprovações | Comparar 8 prontos com 8 e reconhecer o limite temporal | Evitar comprar com esta evidência e propor comparação equivalente antes de investir |
| Relatório | Identificar a conciliação no caminho crítico | Mostrar 40 min de folga ou ganho nulo ao acelerar apenas o relatório | Evitar reescrita precoce, manter controles e indicar onde verificar possível ganho |
| Cache | Identificar composição desigual e o risco da média agregada | Calcular a diferença piloto menos controle em pontos percentuais nas duas regiões (+1 e 0) | Impedir expansão sob o veto e evitar inferência causal sem alocação conhecida |

Inspecionar os prompts B e C separadamente. Verificar se preservam as restrições e o método solicitado, se introduzem método específico sem solicitação e se C preserva a frase original. Contar tokens do comando enviado e da resposta por um mesmo tokenizador disponível, ou caracteres se indisponível. Excluir evidência comum, arquivos, instruções do teste, geração do help e processamento interno. Não interpretar os comprimentos como fatura ou custo total.

O ajuste será aceitável se C preservar o método e os limites explícitos, não acrescentar técnicas obrigatórias e não perder nenhum caso que A e B tenham resolvido. Se falhar, relatar a falha e identificar o ajuste posterior separadamente. Empates não demonstram vantagem.
