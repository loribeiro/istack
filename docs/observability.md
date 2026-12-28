# Histórico local do istack 0.11.0

O registro começa desativado. Ative no diretório do projeto a partir do qual inicia o Claude Code. O diretório de trabalho determina o histórico. Subpastas, worktrees e clones distintos têm configurações distintas. Os scripts usam Python 3.10+ em macOS ou Linux.

## Claude Code

```text
/istack:history enable standard
/istack:impact-mode Investigue por que o teste do cache falha. Apenas análise.
/istack:history last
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
| Tokens | Somente medição incremental informada com chave única | Mesmo procedimento |

A CLI do Codex testada foi 0.0.2505291458. Não foi demonstrado suporte local a hooks equivalentes. Subagentes com outro diretório ou outra sessão podem ficar fora do relatório. O coletor não lê transcrições, não calcula custo financeiro e não atribui tokens automaticamente a skills. Estatísticas descritivas não demonstram eficácia causal. O modelo pode omitir declarações e a execução pode proibir chamadas ao shell.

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
