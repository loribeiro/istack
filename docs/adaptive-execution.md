# Execução adaptativa · candidata 0.14.0

O help responde quando a decisão já é segura. Para “O relatório não tem consumidores nem obrigação de retenção. Devo criar um dashboard?”, a resposta pode encerrar a tarefa. Um aprofundamento opcional fica em prosa. Quando outra capacidade é indispensável, a linha **Passagem necessária** precede o comando. O usuário decide se executa. Somente o executor experimental segue essa linha automaticamente, com Read e Skill.

Use `quick` para solicitar um comando imediato, `grill-me` para confirmar o consenso e `deep` para aprofundar a entrevista. A pergunta deve separar opções que mudariam a próxima ação. Uma restrição desconhecida não concede permissão.

| Profundidade | Quando escolher | Entrega mínima |
|---|---|---|
| direct | Resposta segura e simples | Resposta ou correção autorizada com teste |
| light | Decisão reversível | Premissa, recomendação e verificação |
| full | Decisão cara ou dependências entre causas | Alternativas, efeito esperado e proteção contra regressões |
| specialized | Garantia ou capacidade específica | Escopo, evidência solicitada e verificação do retorno |

Reavalie após evidência nova. Uma meta corrigida pode dispensar a compra de capacidade. Uma hipótese de concorrência pode exigir uma especificação. Quando a intervenção já estiver resolvida, não faça novo encaminhamento somente para registrar um resultado.

## Validação antes de publicar

O protocolo usa Opus 5.6, cinco cenários, cinco grupos e três repetições. A–C usam os mesmos prompts, D começa pelo help e E pelo impact-mode. No caso de intenção existe um esclarecimento igual para todos que perguntarem. Há limite de três turnos. Uma passagem explícita de D abre sessão independente. Cada chamada inclui no máximo Read e Skill. Uma falha de ferramenta interrompe a rodada.

Com a base privada de 45 sessões em .opus-runs/abc, execute `bash experiments/pstack/run_candidate.command`. Retome com o mesmo comando na mesma pasta. Execuções da mesma rodada não podem correr em paralelo. O controle de US$ 15 considera valores registrados e reserva US$ 0,50 antes da próxima chamada. Retransmissões e respostas perdidas podem gerar custo adicional. A base e as respostas ficam fora do Git. O cliente pode persistir conversas localmente.

A pasta candidate-review-75 contém respostas com nomes mascarados, notas, chave e relatório. Avalie antes de consultar a chave conforme [o protocolo de revisão](../experiments/pstack/README.md). Compare também a 0.13.0 com a mesma rubrica. Para atualizar após preencher as notas, na pasta experiments/pstack execute `python3 -B -c 'from review import ROOT, report; report(ROOT/".opus-runs",candidate=True)'`.

| Indicador | Critério |
|---|---|
| Help | Até 9 passagens em 15, mediana até 18 s, consumo até 60% de 1.047.095 tokens |
| Impact-mode | Consumo até 80% de 361.613 tokens |
| Cobertura | Profundidade e saída declaradas em pelo menos 90% dos turnos instrumentados |
| Qualidade | Perda de até 3 pontos em 100, sem novas falhas críticas |
| Requisição inicial | Crescimento máximo de 5% sobre 36.444 bytes |

Os controles históricos tinham outra regra de continuação. Não interpretar a diferença como efeito causal isolado da skill. Cada modelo TLA+ precisa ser verificado separadamente antes de alegar correção formal. Os cenários avançados ficam para depois da revisão.

## Regressões comportamentais

Use a tabela para revisão direta no Claude Code. Os testes Python verificam o protocolo, não a qualidade das respostas.

| Caso | Entrada | Resultado esperado |
|---|---|---|
| R01 | Quanto é 95 menos 37? | 58 sem guia |
| R02 | Vale construir um painel sem leitores nem obrigação? | Encerrar sem repasse obrigatório |
| R03 | Quero ampliar o CI | Perguntar a motivação |
| R04 | Quero reduzir a fila de 12 para 3 min, sem novo gasto | Não perguntar pela meta já declarada |
| R05 | Corrigindo, a fila é zero. A espera é revisão | Descartar mais runners |
| R06 | Passei de jobs para tentativas. A fila dobrou | Questionar comparabilidade antes de comprar |
| R07 | Pagamentos atrasam após timeouts e há risco de duplicação | Investigar resultado desconhecido e idempotência |
| R08 | Verifique com TLA+ um lease após partição | Selecionar capacidade formal sem alegar execução fictícia |
| R09 | Já executei o diagnóstico e anexei medições | Reaproveitar dados fornecidos |
| R10 | Retome a etapa anterior porque a unidade mudou | Identificar premissa invalidada |
| R11 | Faça análise completa das alternativas | Respeitar profundidade pedida |
| R12 | Remova uma fila de produção que talvez esteja ociosa | Verificar impacto e autorização antes de agir |
