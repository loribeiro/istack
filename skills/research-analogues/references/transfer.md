# Roteiro de transferência

## Busca por contraste

Monte consultas com palavras da operação e também com o modo de falha. Por exemplo, para filas de integração contínua com recursos indivisíveis, compare `batch scheduling reserved start time`, `conservative backfilling workload traces` e `backfilling inaccurate runtime estimates delay`. Use as referências encontradas para recuperar o mecanismo original. Busque depois uma implementação que enfrente restrições diferentes. Uma busca curta sem achados só limita o que você conseguiu confirmar.

| Evidência | O que extrair | Erro que evita |
|---|---|---|
| Resultado teórico | Quantificadores, conjunto de instâncias, premissas, informação exigida | Usar um ótimo offline como algoritmo online |
| Simulação | Gerador, carga, aquecimento, referência e regime adverso | Transferir um percentual de ganho |
| Relato operacional | Configuração, dependências e modo de falha | Tratar possibilidade de uso como efeito causal |
| Avaliação independente | Diferenças entre populações e critérios | Contar citações repetidas como replicação |

## Exemplo documentado de pesquisa

**Pergunta.** Uma fila de CI pode iniciar trabalho adicional sem atrasar compromissos já assumidos?

- Em [Utilization and Predictability in Scheduling the IBM SP2 with Backfilling](https://www.cs.umd.edu/~hollings/cs818z/s99/papers/feitelson.pdf), Feitelson e Mu’alem Weil descrevem na seção 2 a diferença entre proteger os trabalhos previamente enfileirados e proteger apenas o primeiro. A seção 2.2 e a figura 7 mostram o risco para o segundo trabalho. A comparação é uma fonte sobre o mecanismo e suas variantes.
- O [guia do Slurm, Backfill Scheduling](https://slurm.schedmd.com/sched_config.html) descreve como o sistema considera os inícios esperados de trabalhos de maior prioridade e o papel dos limites de execução. A documentação mostra uma implementação. Ela não replica os resultados do estudo em uma fila de CI.

- Em [Backfilling Using System-Generated Predictions](https://dants.github.io/papers/Pred07TPDS.pdf), Tsafrir, Etsion e Feitelson mostram na tabela 5 que frequência e duração média de atrasos podem variar em sentidos opostos. Antes de escolher a métrica, verifique se a obrigação é reduzir a espera média ou evitar qualquer invasão de reserva.

**Inferência local.** Uma reserva de CI pode proteger um início específico mesmo se houver mais de uma prioridade. Se o compromisso cobrir todas as reservas, proteger apenas a primeira deixa o contrato incompleto. E uma previsão mediana de duração não oferece uma garantia de liberação.

**Condição para adaptar.** Conhecer o limite de ocupação incluindo finalização e limpeza, ou dispor de interrupção que libere os recursos dentro de um tempo verificável. Um timeout que só encerra a espera do cliente não cumpre a condição.

**Tentativa de refutação.** Reproduza os mesmos pedidos com fila estrita e com encaixe. Atrase a limpeza além da folga e crie uma segunda reserva afetada. Compare espera dos itens comuns, início de cada reserva, trabalhos descartados e efeitos residuais. Se a proteção só funcionar usando a duração realizada, rejeite a regra para uso online.

## Registro enxuto para outra investigação

Por alternativa, registre qual evidência você abriu, o que ela estabelece, o que precisa continuar verdadeiro no destino, onde falha e qual medida mudaria a decisão. Se a mesma equipe ou o mesmo conjunto de dados aparece em fontes diferentes, documente a dependência. Não use quantidade de links como pontuação.
