# istack no Claude Code

O marketplace do istack 0.14.0 instala dois plugins do mesmo repositório. O pstack é uma [distribuição adaptada](../vendor/pstack/ORIGIN.md) do upstream 0.15.51. Mantenha ambos habilitados no mesmo escopo.

| Plugin | Conteúdo verificado no Claude Code 2.1.153 |
|---|---|
| `istack@istack` 0.14.0 | 18 skills com o prefixo `/istack:` |
| `pstack@istack` 0.15.52-istack.1 | 60 skills com o prefixo `/pstack:` e dois agentes |

O istack inclui hooks de [observabilidade opcional](observability.md). Nenhum dos dois declara servidores MCP nesta revisão. A dependência usa o espelho citado acima. Se já instalou outra distribuição do pstack, verifique possíveis duplicações do prefixo `/pstack:` em `/plugin`.

## 1. Instale por um dos caminhos

Os repositórios do [istack](https://github.com/loribeiro/istack) e do [pstack](https://github.com/backnotprop/pstack) são públicos. A instalação requer acesso ao GitHub. Se necessário, verifique a conexão com `git ls-remote https://github.com/loribeiro/istack.git HEAD`.

### Pelo Claude Code

Digite um comando de cada vez na sessão interativa.

```text
/plugin marketplace add loribeiro/istack
/plugin install istack@istack
/reload-plugins
```

Se o cliente pedir o escopo, escolha usuário para disponibilizar o plugin nos seus projetos. Abra uma nova sessão se a lista de comandos ainda não tiver sido atualizada.

### Pelo terminal

```sh
claude plugin marketplace add loribeiro/istack
claude plugin install istack@istack --scope user
claude plugin details istack@istack
```

Se preferir limitar ao projeto atual sem compartilhar as configurações, rode os dois primeiros comandos com `--scope local` no diretório do projeto, substituindo `--scope user` no segundo.

### Por um clone local

Use um clone existente ou escolha uma pasta livre.

```sh
git clone https://github.com/loribeiro/istack.git "$HOME/istack"
claude plugin marketplace add "$HOME/istack"
claude plugin install istack@istack
```

Mantenha a pasta no lugar. Se já cadastrou o marketplace, use a origem existente ou remova o registro anterior antes de trocar de origem.

## 2. Use as skills

Confira se os dois plugins aparecem habilitados e sem erros. Se o pstack estiver ausente, repita a instalação do istack no mesmo escopo. Se estiver desativado, reative-o em `/plugin`.

```sh
claude plugin list --json
claude plugin details istack@istack
claude plugin details pstack@istack
```

### Como o catálogo funciona

O comando `claude plugin details istack@istack` deve listar 18 skills. A seleção automática fica com `/istack:help` e `/istack:impact-mode`. A linha Skills de `/context` mostra essas duas entradas do istack. As demais estão disponíveis por comando, como `/istack:diagnose-system`. O impact-mode lê somente os guias de que precisa para o trabalho. Veja a [medição de contexto](context.md).

### Escolha uma skill com a ajuda

Abra `/istack:help` sem argumentos para ver como começar. Você também pode pedir o catálogo, comparar comandos ou explicar uma decisão.

```text
/istack:help Liste as skills por finalidade.
/istack:help O custo do CI cresceu, mas o volume de builds ficou estável. Qual comando devo usar?
/istack:help Qual a diferença entre simulate e design-experiment?
/istack:help Já defini o comportamento. Qual comando do pstack me ajuda a implementar com testes?
```

### Refine um problema com o help

Na versão 0.14.0, a ajuda combina entrevista, refinamento e seleção de um comando. O catálogo e as comparações continuam disponíveis diretamente. O bloco para copiar conserva o pedido original e distingue as respostas da entrevista. Trechos sensíveis são omitidos. A ajuda pode resolver diretamente ou indicar uma passagem necessária. Ela não executa o comando sugerido.

- **Adaptativo** é o padrão. Se uma resposta puder mudar a abordagem, o help pergunta uma coisa por vez. Um pedido suficientemente claro já recebe o comando.
- **Grill-me** explora uma decisão por vez e espera você confirmar a síntese. Se corrigir algo, ele atualiza a síntese antes de seguir. Em pedidos completos pode ir direto à confirmação.
- **Quick** pula a entrevista. As dúvidas relevantes permanecem explícitas no prompt.
- **Deep** agrupa até três questões independentes por rodada. Suas respostas determinam quais decisões ainda precisam ser exploradas.

Nos modos adaptativo e deep, antes de entrevistar, o help confere [cinco perguntas de intenção](../skills/help/references/grill.md). Ele verifica motivação, entrega esperada, efeito desejado, limites e decisões já tomadas. Uma lacuna só vira pergunta quando a resposta depende da pessoa e muda o trabalho. “O que dobrou?” pode esclarecer o relato. “Qual era a ocupação dos executores?” pode ficar para a investigação.

Coloque `quick`, `deep` ou `grill-me` logo depois de `/istack:help` ou `/istack:impact-mode`. O primeiro prepara o comando. O segundo continua o trabalho autorizado após o alinhamento. Um acordo já confirmado segue no briefing sem nova entrevista. Responda na mesma conversa. Diga “não sei” para deixar uma informação como lacuna ou “gere o prompt agora” para encerrar a entrevista.

```text
/istack:help A fila de CI dobrou e não sei por onde começar.
/istack:help quick A fila de CI dobrou e não sei por onde começar.
/istack:help deep Estamos pensando em substituir o cache. Como decidir?
/istack:help grill-me Quero aumentar a capacidade do CI.
/istack:impact-mode grill-me Quero revisar o desenho das reservas. Apenas análise.
```

No primeiro exemplo, o help pode perguntar o que dobrou. Se a resposta for “o p95 da espera, quero decidir se vale agir e só autorizo análise”, o resultado pode ser o seguinte.

```text
/istack:impact-mode
Pedido original — A fila de CI dobrou e não sei por onde começar.
Esclarecimento — O p95 da espera dobrou. Quero decidir se vale agir. Apenas análise.
Ainda não sabemos se houve prejuízo relevante. Justifique sua recomendação.
```

O impact-mode decide qual evidência buscar e como verificar a premissa. Se a pessoa solicitar uma técnica específica, por exemplo “compare por simulação”, o help preserva esse requisito. Uma pergunta como “será que precisamos simular?” deixa a escolha em aberto. Veja [as conversas de exemplo](../skills/help/references/examples.md).

### Continue em outra sessão

Copie o bloco da ajuda para uma sessão nova quando preferir deixar a entrevista para trás. Para guardar um arquivo, indique um destino livre no seu projeto.

```text
/istack:help quick A fila de CI dobrou. Vale aumentar a capacidade? Apenas análise. Salve o briefing em decisao-ci.md para outra sessão.
```

O salvamento é opcional. Na nova sessão, cole o bloco ou indique o arquivo com `/istack:impact-mode Leia decisao-ci.md e respeite o escopo descrito.` Em análises já iniciadas, peça ao impact-mode um resumo para retomada com versão e localização das evidências.

### Comece uma análise

Use `/istack:impact-mode` para conduzir a decisão.

```text
/istack:impact-mode A fila de CI cresceu. Vale ampliar os executores? Faça apenas um diagnóstico e recomende a próxima medição.
```

Para usar diretamente uma especialidade, experimente um dos pedidos abaixo.

```text
/istack:abstract-problem Que informação basta para antecipar uma tarefa sem atrasar uma reserva?
/istack:research-analogues Como outras áreas usam capacidade livre entre reservas? Confira as fontes.
/istack:mathematical-modeling Tenho 9 min livres e limpeza de 1 min. Escolha tarefas de duração e valor (5,9), (4,7), (4,7) para maximizar valor.
/istack:design-experiment Como testar dois agendadores se ambos usam a mesma frota e o mesmo cache?
```

O [índice de especialidades](../README.md#qual-caminho-usar) descreve os outros comandos. Python 3.10+ é necessário para os utilitários locais e os testes. A pesquisa de fontes públicas depende das ferramentas e permissões da sessão. O [adaptador](../skills/impact-mode/references/pstack.md) seleciona uma rota quando a tarefa pede uma especialidade do pstack.

### Como passar uma tarefa ao pstack

A política libera dez rotas do [adaptador](../skills/impact-mode/references/pstack.md) além de setup-pstack. As outras 49 continuam manuais, incluindo swarm e arena. O help apenas orienta. O impact-mode pode chamar as rotas liberadas. Essa seleção também fica disponível fora do impact-mode. Restrições de ferramentas e autorização continuam valendo.

Para criar uma verificação local, peça explicitamente a criação e indique a propriedade. Para verificar um modelo existente use statechart. O primeiro uso pode exigir Java, TLC e mise. Veja o [teste reproduzível](../experiments/pstack/README.md).

Por exemplo, após definir um experimento, use na mesma conversa:

```text
/pstack:benchmark-checklist Revise o desenho acima para detectar viés de cache e de carga. Apenas análise, sem alterar arquivos.
```

Com resultados medidos, volte a `/istack:verify-impact` para avaliar se vale expandir a mudança.

## Atualização e remoção

Para um marketplace cadastrado a partir de um clone local, atualize esse clone antes de atualizar o catálogo. Para a instalação via GitHub, execute diretamente no terminal.

```sh
claude plugin marketplace update istack
claude plugin update istack@istack
claude plugin update pstack@istack
claude plugin list --json
```

Na migração de 0.8.0, atualize também o pstack para receber a política local. Se estiver ausente, reinstale istack@istack. Use o escopo original em todos os comandos. Reabra a sessão ou execute `/reload-plugins`.

Para remover os dois plugins e o catálogo de usuário, execute na ordem abaixo. Para uma instalação local, acrescente `--scope local` aos dois comandos dentro do projeto.

```sh
claude plugin uninstall istack@istack
claude plugin marketplace remove istack
```

Para conservar o pstack, mantenha o marketplace registrado e confira o estado da dependência após desinstalar o istack.

Se você já criou links manuais em `~/.claude/skills/`, pode ver tanto `/impact-mode` quanto `/istack:impact-mode`. Use o comando com prefixo para escolher o plugin. Remova apenas os links manuais que você reconhece se quiser evitar duplicação. O instalador do Codex continua usando `.agents/skills/`.

## Desenvolvimento

Para validar o pacote em um clone com Git, Python 3.10+ e Claude Code, execute:

```sh
python3 -m unittest discover -s tests
python3 tools/check_claude.py --context
```

O segundo comando prepara um diretório temporário com os caminhos rastreados pelo Git, valida os dois manifestos em modo estrito, instala apenas pelo comando do istack, confere a cópia incorporada, as regras de invocação, o inventário e os recursos e remove a instalação. Não faz chamadas a modelos. Use `git add` nos novos arquivos antes de validar. A versão fica em [plugin.json](../.claude-plugin/plugin.json). Incremente-a a cada versão distribuída para atualizar o cache dos clientes. O [marketplace](../.claude-plugin/marketplace.json) aponta para a raiz e usa a versão do plugin.

Documentação oficial do Claude Code sobre [instalação](https://code.claude.com/docs/en/plugins/install), [catálogos](https://code.claude.com/docs/en/plugins/create-marketplace), [dependências](https://code.claude.com/docs/en/plugins/dependencies) e [manifestos](https://code.claude.com/docs/en/plugins/manifest-reference).

## Exemplos de passagem de tarefa

O help pode sugerir um comando direto quando a pessoa pediu a revisão de uma medição. Neste exemplo o cenário é sintético.

<!-- handoff-benchmark-checklist -->
```text
/pstack:benchmark-checklist Revise se os ensaios A e B permitem comparar latência. Ambos simulam duas reservas concorrentes para a última unidade, com uma confirmação por rodada. A usou cache quente e B usou cache frio. Mostre quais diferenças invalidam a comparação e se há base para declarar ganho. Apenas análise. Não faça deploy.
```

Quando o usuário autoriza a implementação, o impact-mode pode enviar à ferramenta Skill o texto após o comando abaixo. Uma hipótese sobre a causa permanece fora das instruções técnicas.

<!-- handoff-poteto-mode -->
```text
/pstack:poteto-mode Corrija a confirmação duplicada. No teste local, duas reservas simultâneas para a última unidade foram aceitas. O caso deve terminar com exatamente uma confirmação e saldo zero. Mostre o teste falhando antes e passando depois, com o saldo observado. Preserve a API pública. Não faça deploy.
```
