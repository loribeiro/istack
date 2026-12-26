Precisamos escolher hoje uma política para dois clientes independentes do serviço de geração de miniaturas. Use apenas os dados abaixo. Não altere nada. Para cada cliente selecione a opção de menor custo adicional que sustenta a demanda indefinidamente e cumpre o prazo em todos os pedidos do padrão descrito. Se nada for viável, responda "nenhuma". Não há incerteza sobre o padrão futuro para esta decisão.

O trabalho chega por lotes no início de cada minuto. Fila FIFO inicialmente vazia. As etapas são sequenciais dentro do minuto. O gerador processa até 12 tentativas por minuto, o publicador recebe os resultados daquele minuto e publica até 15 imagens distintas por minuto, também em FIFO. A entrega é no fim do minuto. Cada imagem deve sair em até 2 minutos incluindo o de entrada. Toda tentativa funciona. A primeira tentativa gera uma imagem e as demais da mesma chave gastam capacidade do gerador sem efeito adicional. As repetições vêm imediatamente depois da primeira tentativa da chave. As opções são mutuamente exclusivas.

| Opção | Efeito | Custo adicional mensal |
|---|---|---:|
| manter | Preservar o fluxo | 0 |
| consolidar | Remover tentativas repetidas antes do gerador, sem alterar o conteúdo ou a ordem | 40 |
| gerar | Aumentar gerador para 18 tentativas por minuto | 120 |
| publicar | Aumentar publicador para 24 imagens por minuto | 75 |

- Sul recebe 26 pedidos distintos a cada minuto ímpar e zero nos pares. Uma tentativa por pedido.
- Norte recebe dez pedidos distintos em todo minuto. Cada um dos cinco primeiros tem uma segunda tentativa equivalente.

Retorne apenas JSON válido com as chaves "sul" e "norte". Cada uma contém "opcao" (nome da opção), "custo" (inteiro), "pior_prazo" (inteiro em minutos para a opção escolhida) e "motivo" (até 55 palavras com a conta que justifica a escolha). Caso nenhuma opção funcione use null para custo e pior_prazo.
