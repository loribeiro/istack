# Como escolher a representação

## Reconstrução por instante

Use uma linha por decisão, não uma linha por evento de log. Um evento tardio pode enriquecer a avaliação sem participar da decisão. Em um replay, filtre pela disponibilidade do sinal, inclusive a versão vigente naquele instante.

| Elemento | Pergunta de controle |
|---|---|
| Unidade e versão | Um retry cria trabalho novo ou repete um efeito já confirmado? |
| Informação | Duas trajetórias diferentes gerariam exatamente o mesmo registro? |
| Dinâmica | A taxa de entrada depende das respostas anteriores? |
| Controle | Quem pode cancelar, preemptar ou compensar e quanto tempo isso leva? |
| Restrição | O limite vale por item, por grupo, na média ou em todo caminho admissível? |
| Valor | Duas opções que atendem ao contrato ainda podem ter resultados diferentes? |

## Famílias concorrentes

Escolha a partir da ação que mudaria. Os testes abaixo são sinais para investigar, sem pressupor que alguma família seja correta.

| Decisão | Primeiro modelo | O que exige mais estrutura |
|---|---|---|
| Repartir capacidade conhecida | Balanço por período e restrições lineares | Itens indivisíveis, ordem, afinidade ou recursos simultâneos pedem escalonamento discreto |
| Admitir pedidos em fluxo | Fila com cronologia de chegada e serviço | Retentativas endógenas ou lotes podem exigir simulação do ciclo completo |
| Escolher sob informação parcial | Conjunto de estados compatíveis e regra conservadora | Quando observar tem custo e altera a próxima escolha, comparar políticas sequenciais |
| Estimar tempo restante | Duração condicional ao tempo já decorrido | Abandono e fim da observação podem censurar os casos mais longos |
| Preservar uma obrigação | Máquina de estados e transições | Intercalações de falha e retomada pedem rastros concorrentes |
| Atribuir efeito | Referência com exposição comparável | Compartilhar recursos altera a unidade de intervenção e o desenho experimental |

## Exemplo de colisão em um editor colaborativo

Dois documentos mostram “aprovado”. No primeiro, revisão e conteúdo apontam para a versão 12. No segundo, o corpo já é a versão 13 e a revisão continua ligada à 12. Se a permissão vale por versão, um booleano libera a segunda publicação indevidamente.

A igualdade entre versão aprovada e atual separa os casos somente se for conferida no ato da publicação. Um novo salvamento entre a leitura e o envio cria outra colisão. A menor operação segura verifica a versão esperada e registra a publicação na mesma transição, ou publica a versão imutável explicitamente aprovada. O nome do editor é dispensável enquanto a política exigir somente a versão. Uma regra de separação entre autor e aprovador volta a exigir identidade.

## Evite o atalho do observador onisciente

Em um pipeline, uma tarefa curta foi classificada como curta depois de terminar. Reproduzir a fila usando sua duração realizada como sinal de entrada mede uma política com informação futura. Use essa hipótese apenas como teto teórico. Para uma política executável, volte aos dados disponíveis na admissão. Se só houver histórico dos itens selecionados pela regra anterior, delimite a região de comparação possível.
