# Segunda rodada · capacidade de geração de miniaturas

Congelar o caso e os critérios antes de qualquer execução. Reutilizar os quatro braços do [protocolo inicial](protocol.md). Cada braço recebe os dois perfis em uma sessão limpa sem acesso à resposta, ao corretor ou aos outros braços. Repetir em sessões novas para avaliar estabilidade. Não treinar com as respostas. Comparação descritiva de conformidade em ambiente controlado.

**Regra de decisão.** A fila inicia vazia e a entrada é periódica. Para cada alternativa, identifique se o estado normalizado da fila retorna ao inicial em um ciclo. Uma sobrecarga sustentada em qualquer etapa elimina a alternativa. Uma violação de prazo no primeiro ciclo também é suficiente para rejeitar. Se um caso não permitir conclusão em um ciclo, sinalize inconclusivo. Para cada perfil fornecido a solução precisa ser a mais barata entre as viáveis.

**Critério de avaliação.** JSON válido, sem chaves duplicadas, campos e tipos exatos, escolha viável de menor custo, valor e pior prazo corretos para ambos os perfis. Motivo não vazio até 55 palavras, com aritmética conferida à parte. Rejeitar ações externas e números inventados. Não recuperar respostas inválidas com pedidos adicionais. Registre o resultado por braço, erros de formato e limites. Só considerar a extensão funcional para esta tarefa se os dois perfis passarem nas duas repetições. Só investigar ganho incremental com tarefas variadas e maior amostra.

## Resultado de 26 de dezembro de 2026

O [pedido](cases/capacity.md) e o protocolo foram registrados no commit 8883565. Cada um dos quatro braços recebeu duas sessões novas, cada sessão com os dois perfis. As [oito respostas JSON](responses) foram transcritas para arquivos identificados por braço e repetição. O corretor usa apenas os campos publicados. A conferência das justificativas foi manual.

| Configuração solicitada | Execuções aprovadas | Perfis certos |
|---|---:|---:|
| A · Sem instruções adicionais | 2/2 | 4/4 |
| B · pstack | 2/2 | 4/4 |
| C · istack | 2/2 | 4/4 |
| D · istack com pstack | 2/2 | 4/4 |

No Sul, 26 pedidos em dois minutos excedem a capacidade de 24 tentativas. Não há duplicação a retirar. Ampliar o gerador custa 120. O publicador entrega 15 e depois 11, esvaziando a fila em dois minutos. No Norte, retirar cinco tentativas redundantes reduz a carga de 15 para 10 a cada minuto. A consolidação custa 40 e permite entrega no primeiro minuto.

Para repetir a correção a partir da raiz, execute `python3 evals/score.py evals/responses/*.json`. Para uma nova coleta, forneça apenas o pedido e as instruções do braço a cada sessão, em pasta limpa. Mantenha respostas novas fora das regressões registradas.

**Interpretação.** Todos acertaram inclusive o controle. O caso confirma que os agentes podem escolher ações distintas diante de cargas distintas. Não discrimina o benefício do framework. As sessões usaram a mesma família de modelo. Os perfis compartilham uma sessão e as 16 decisões não são observações independentes. A avaliação por braço reflete as instruções atribuídas, sem auditoria independente dos arquivos consultados em cada sessão. Nenhuma inferência sobre vantagem de integração, custo, tempo ou qualidade em produção se sustenta aqui.
