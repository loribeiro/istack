# Histórico local do istack 0.14.0

O registro começa desativado. Ative no diretório do projeto a partir do qual inicia o Claude Code. O diretório de trabalho determina o histórico. Subpastas, worktrees e clones distintos têm configurações distintas. Os scripts usam Python 3.10+ em macOS ou Linux.

## Claude Code

```text
/istack:history enable standard
/istack:impact-mode Investigue por que o teste do cache falha. Apenas análise.
/istack:history last
/istack:feedback last
/istack:insights 14d
/istack:history
/istack:stats 30d
/istack:stats skill statechart
/istack:history status
/istack:history disable
```

Execute um comando por vez. O comando de ativação pede ao agente para configurar o registro. Confira a resposta da CLI. Se o ambiente pedir acesso à pasta local, o registro depende dessa permissão. Após instalação ou atualização, reinicie a sessão e confira os hooks na interface do cliente. O istack não altera as configurações globais do Claude Code. Os hooks são registrados pelo plugin. Desativar o registro mantém os dados existentes e não desinstala os hooks.

| Nível | Dados |
|---|---|
| minimal | Eventos operacionais básicos, horários, nomes e estado |
| standard | Também permite justificativas categóricas, decisões, evidências e vínculos |
| detailed | Também aceita alternativas descartadas declaradas explicitamente |

Use `/istack:history ID` para consultar uma execução. Sem argumentos, a lista mostra até 20 execuções recentes. As consultas não criam execuções. Para uma skill específica as estatísticas contam seus eventos e mostram duração das execuções que a incluem. O período padrão é de 30 dias.

## Como interpretar um relatório

Cada execução ganha um ID aleatório. O JSONL é a fonte do relatório Markdown, gerado localmente sem inferência. A tabela usa milissegundos desde o início e os primeiros oito caracteres dos identificadores de vínculo. Exemplo de uma execução de teste com chamadas programadas no Claude Code e comentário declarado pelo simulador.

| Evento | Capacidade | Origem | Motivo |
|---|---|---|---|
| skill.selected | pstack:how | reported | identificar a causa |
| guide.loaded | istack:diagnose-system | observed | — |
| skill.requested | pstack:how | observed | — |
| skill.started | pstack:how | observed | — |
| turn.ended | — | observed | — |

- **observed** registra o que o cliente comunicou. Um comando digitado é um pedido. O retorno positivo de Skill confirma o carregamento. Uma leitura de Markdown pelo Read dentro das pastas de skills aparece separadamente, mesmo se parcial. Leituras por shell podem não aparecer.
- **reported** significa declaração do agente ou operador. O [vocabulário](../tools/observability/notes.md) cobre motivos, alinhamento, verificações, decisões e revisões. Um campo vazio significa dado indisponível. O motivo não é inferido do nome da skill.
- **derived** identifica uma classificação local, como interrupção estimada por inatividade. O intervalo inclui espera humana. Não some intervalos sobrepostos como tempo de CPU.

O registro começa em um comando explícito do istack ou pstack, ou em PreToolUse de Skill com nome reconhecido. Stop marca fim de turno. A declaração run.waiting permite continuar a entrevista na mesma sessão. O agente pode declarar run.completed com o resultado. Sem declaração, o término da resposta não comprova conclusão, impacto ou sucesso. Um novo comando explícito inicia uma execução distinta. Um SessionEnd sem Stop pode sinalizar interrupção. A reconciliação local também classifica execuções abertas após 24 horas de inatividade.

## Cobertura e limites

| Capacidade | Claude Code 2.1.153 | Codex local |
|---|---|---|
| Comando, chamada de Skill e leitura de guia | Testados com servidor de respostas programadas | Registro manual |
| Seleção, motivo, conclusão e decisão | Declaração por CLI | Declaração por CLI |
| Subagente e compactação | Adaptadores testados com eventos sintéticos, dependem do cliente | Sem captura automática |
| Erros | Quando PostToolUseFailure chegar. Uma recusa pode ocorrer antes de qualquer hook | Declaração |
| Tokens | Resultado JSON opcional e amostras de agente quando disponíveis | Medição incremental declarada com chave única |

A CLI do Codex testada foi 0.0.2505291458. Não foi demonstrado suporte local a hooks equivalentes. Subagentes com outro diretório ou outra sessão podem ficar fora do relatório. O coletor não lê transcrições, usa somente o custo informado pelo cliente e não atribui tokens automaticamente a skills. Estatísticas descritivas não demonstram eficácia causal. O modelo pode omitir declarações e a execução pode proibir chamadas ao shell.

## CLI e Codex

Execute no diretório a observar. Ajuste a primeira linha para o caminho absoluto do clone. O ID retornado por start pode ser informado ao agente no pedido. Se o agente não utilizar a CLI, registre os eventos diretamente.

```sh
cli="/caminho/istack/tools/observability/cli.py"
python3 -IB "$cli" enable standard --days 30
id=$(python3 -IB "$cli" start istack:impact-mode)
python3 -IB "$cli" note "$id" intent.aligned istack:impact-mode scope
python3 -IB "$cli" note "$id" skill.selected pstack:statechart invariant
python3 -IB "$cli" note "$id" decision.revised istack:impact-mode defer
python3 -IB "$cli" note "$id" run.completed istack:impact-mode insufficient
python3 -IB "$cli" history "$id"
python3 -IB "$cli" resume "$id" istack:verify-impact
python3 -IB "$cli" stats 7d
python3 -IB "$cli" disable
```

Use `--runtime claude-code` em start ou resume manuais nesse ambiente. Para uma medição real de consumo incremental use `usage ID QUANTIDADE --key CHAVE`. Cada chave identifica uma medição por execução. Repetições são ignoradas. Para notas reenviadas, use uma chave única por evento lógico. Uma retomada manual cria outro ID com referências nos dois relatórios.

## Privacidade e retenção

Arquivos em `~/.istack/projects/<hash-do-diretório>/runs/<id>/` incluem events.jsonl e report.md. config.json e os vínculos temporários de sessão ficam no diretório do projeto sob ~/.istack. O hash pseudonimiza o caminho e não criptografa os dados. Horários e nomes de capacidades ainda podem ser sensíveis. O coletor não transmite dados. Os clientes e provedores de IA têm políticas próprias. Pedir ao agente que leia o histórico pode enviar o relatório ao modelo. Para leitura só local, use a CLI.

Os hooks recebem dados do ambiente e extraem campos permitidos. O coletor não persiste prompts, texto livre de ferramentas, código, credenciais, caminhos originais, transcrições ou raciocínio privado. A [estrutura dos eventos](../schemas/event-v1.schema.json) usa listas fechadas. O histórico não entra automaticamente em novas sessões.

A retenção padrão é de 30 dias desde a última escrita. A limpeza ocorre no início de novas execuções e em consultas com registro habilitado. Não existe processo em segundo plano. Com o registro desativado, execute `/istack:history cleanup` para aplicar a retenção pendente. A remoção do plugin não apaga ~/.istack. Eventos sem confirmação podem faltar se o disco estiver indisponível. O coletor tolera linhas incompletas e usa trava por diretório. A gravação do relatório usa substituição atômica.

## Reproduzir as verificações

```sh
python3 -m unittest discover -s tests
python3 experiments/pstack/probe.py --trace
python3 experiments/pstack/trace_cost.py
```

O teste de integração usa perfil temporário e respostas locais programadas. Valida ativação, seleção declarada, leitura, carregamento, encerramento e desativação. Não mede a qualidade das justificativas de um modelo real. O teste de tempo mede 40 processos Python locais com eventos sintéticos e diretório temporário. Não inclui o tempo do host, inferência ou concorrência sustentada.

## Consumo e custo

No modo de impressão do Claude Code, é possível importar automaticamente a medição de uma execução por sessão com o comando abaixo, após habilitar o histórico. Use a variável cli definida anteriormente. Execute em um diretório de teste autorizado. O comando chama o modelo configurado e pode consumir créditos. A saída exibida é o ID da execução. O texto da resposta passa pelo coletor em memória e é descartado.

```sh
claude -p --output-format json '/istack:impact-mode Analise o cache sem alterar arquivos' | python3 -IB "$cli" capture
python3 -IB "$cli" history last
```

O coletor exige um único resultado JSON e exatamente uma execução com o identificador pseudonimizado da sessão. Não use sessões retomadas ou compartilhadas para essa medição. Um segundo envio para a mesma execução não soma tokens de novo. Os campos registrados são entrada nova, saída, leitura e criação de cache, além do custo em USD quando informado. O total exige os quatro componentes. O valor em USD vem do cliente e pode divergir da cobrança do plano. As medições manuais ficam separadas. O relatório nunca soma amostras de agentes ao resultado do cliente.

No modo interativo, o coletor não recebe o total da conversa por padrão. Para observar a ocupação da janela, um script de statusLine existente pode enviar uma cópia do JSON recebido à entrada padrão de `python3 -IB "$cli" context`, com o caminho absoluto configurado no próprio script. Preserve a saída visual original. O comando registra somente novos máximos de context_window.used_percentage para a execução ativa. A instalação não configura nem substitui a barra. Essa interface foi testada com entradas sintéticas.

Um PostToolUse de Agent pode trazer o tempo total e tokens apenas da última requisição. Agentes em segundo plano podem não fornecer sequer essa amostra. A árvore apresenta vínculos identificados pelo cliente. Para declarações de resultados de uma skill simultânea, informe `--span ID_COMPLETO` em note com o span_id do JSONL. Sem esse campo o registro usa o vínculo mais recente da mesma skill. Ausência de identificação impede atribuição segura. O tempo de uma capacidade exige início e fim associados ou duração explícita. O tempo da execução exclui avaliações e importações posteriores.

## Feedback e interpretação

Use `/istack:feedback last` ou o ID de uma execução. As quatro perguntas opcionais cobrem resolução, mudança de decisão, etapa dispensável e reutilização. A ordem também vale para a CLI.

```sh
python3 -IB "$cli" feedback "$id" yes no unknown yes
python3 -IB "$cli" stats 14d
python3 -IB "$cli" insights 14d
python3 -IB "$cli" export 14d > resumo.csv
```

O CSV vai à saída padrão. Escolha um arquivo novo e mantenha-o privado. O export não inclui prompts nem transcrições. O último voto de cada execução substitui anteriores nas contagens. Respostas desconhecidas ficam fora do denominador. Um voto novo substitui as quatro respostas. Resultado útil é definido aqui como resolução declarada pela pessoa. Custo por resolução divide o custo de todos os casos com custo e resposta conhecida pela quantidade de casos resolvidos nesse subconjunto.

Stats compara janelas adjacentes com a mesma duração pelo início da execução. A retenção padrão de 30 dias comporta dois períodos de 14 dias. As janelas podem ter dados incompletos. O p50 e o p95 usam a posição inteira superior na amostra ordenada. Releituras são acessos adicionais ao mesmo caminho de guia na mesma execução, mesmo que o arquivo tenha mudado.

Insights conta uma vez por execução e por skill cada categoria de seleção, guia, início, conclusão, evidência, revisão ou falha. Conclusão, evidência e revisão exigem vínculo com um início observado. Seleções sem início vinculado contam vínculos individuais. A falta de um evento pode indicar uso de guia, indisponibilidade de hooks ou ausência de declaração. As sugestões são heurísticas de investigação e não modificam políticas. Compare custos de delegação apenas em tarefas de dificuldade equivalente.

## Experimento pareado

1. Escolha casos reproduzíveis, por exemplo um erro de recência em LRU e uma fila de CI com mudança no contador. Fixe versão, modelo, critérios de aceite, permissões e estado inicial.
2. Execute cada caso em duas sessões isoladas. Compare a rota A atual com uma única alteração B, como pedir uma entrevista explícita. Alterne qual roda primeiro e registre os dois IDs. Use a mesma interface de medição e evite reutilizar respostas.
3. Avalie o resultado sem revelar a rota, com o mesmo teste ou rubrica. Registre feedback e compare pares distintos.

```sh
python3 -IB "$cli" compare "$a1" "$b1" "$a2" "$b2"
```

Cada diferença é B menos A. Cada métrica usa somente os pares com os dois valores disponíveis. A resolução usa 1 para sim e 0 para não. A comparação é descritiva e não garante equivalência das entradas nem significância estatística. A suíte verifica o cálculo com dados sintéticos. Ainda não há experimento com usuários reais.

## Execução adaptativa

As extensões da 0.14.0 preservam a leitura dos eventos v1. [Códigos aceitos](../tools/observability/notes.md) para profundidade, saída, esclarecimento, suficiência, passagem e trabalho evitado. O consenso continua usando intent.aligned. Histórico mostra o motivo declarado, stats e insights agregam por execução. Resolução direta declarada não equivale ao feedback da pessoa. Uma ausência de evento permanece desconhecida.

O benchmark ativa ISTACK_EVAL=1 só no processo filho. Com monitoramento padrão ou detalhado, o hook Stop interpreta apenas a última linha no formato fechado ISTACK_EVAL profundidade saída entrega capacidade ação evidência. O registro contém códigos declarados pelo modelo. O texto da resposta fica no arquivo privado do experimento, não no log do hook. O instrumento pode influenciar o comportamento observado. Não habilite essa variável globalmente.

### Turnos na 0.14.0

Eventos novos têm turn_id. A retomada explícita pelo executor vincula somente uma sessão inequívoca no mesmo diretório. Não agrupe consultas independentes. A chave de captura é por turno. Repetir uma captura no mesmo turno é idempotente. Os totais de uso somam medições disponíveis e omitem métricas ausentes em parte dos resultados. Os registros v1 anteriores continuam legíveis.

O evento route.selected inclui delivery_type, capability, action e evidence_status. Os eventos depth.selected e outcome.recorded do mesmo turno preservam os códigos de motivo. Tudo é declarado, sem inferir que uma skill terminou. Use os [códigos de registro](../tools/observability/notes.md).
