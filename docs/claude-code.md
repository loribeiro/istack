# istack no Claude Code

O marketplace e o plugin se chamam **istack**. O identificador de instalação é `istack@istack`. Os comandos começam com `/istack:`. As 13 skills compartilham os mesmos arquivos usados pelo Codex. O pacote não registra hooks, servidores MCP, agentes ou tarefas em segundo plano. A integração com o pstack é opcional.

## 1. Confirme o acesso ao GitHub

O [repositório](https://github.com/loribeiro/istack) é privado. O Git precisa conseguir cloná-lo sem pedir credenciais durante a instalação. Se já usa SSH ou um gerenciador de credenciais HTTPS, teste o método correspondente no terminal.

```sh
git ls-remote git@github.com:loribeiro/istack.git HEAD
# Ou, por HTTPS
GIT_TERMINAL_PROMPT=0 git ls-remote https://github.com/loribeiro/istack.git HEAD
```

Basta que um método funcione. Se o GitHub CLI está autenticado mas o Git via HTTPS não tem credenciais, veja a alternativa com o GitHub CLI abaixo. Evite incluir tokens na URL ou no histórico do terminal.

## 2. Instale por um dos caminhos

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

### Pelo GitHub CLI em um checkout local

Se a autenticação do marketplace falhar e `gh auth status` indicar acesso à conta, faça uma cópia usando o helper do GitHub CLI somente para esse comando. Escolha uma pasta livre. Se já tem um clone, use o caminho dele diretamente.

```sh
git -c credential.helper= -c 'credential.helper=!gh auth git-credential' clone https://github.com/loribeiro/istack.git "$HOME/istack"
claude plugin marketplace add "$HOME/istack"
claude plugin install istack@istack
```

Mantenha a pasta no lugar. Se já cadastrou o marketplace, use a origem existente ou remova o registro anterior antes de trocar de origem.

## 3. Use as skills

Verifique no terminal com `claude plugin details istack@istack`. O inventário deve incluir 13 skills. Na sessão interativa, digite `/istack:` e selecione um comando.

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

O [índice de especialidades](../README.md#qual-caminho-usar) descreve os outros comandos. Python 3.10+ é necessário para os utilitários locais e os testes. A pesquisa de fontes públicas depende das ferramentas e permissões da sessão. Para usar o [adaptador opcional](../skills/impact-mode/references/pstack.md), informe ao Claude o caminho absoluto do checkout do pstack. Ele pode estar fora da pasta de cache do plugin.

## Atualização e remoção

Para um marketplace cadastrado a partir de um clone local, atualize esse clone antes de atualizar o catálogo. Para a instalação via GitHub, execute diretamente no terminal.

```sh
claude plugin marketplace update istack
claude plugin update istack@istack
claude plugin details istack@istack
```

Reabra a sessão ou execute `/reload-plugins`. Se o catálogo já atualizou o plugin, a segunda etapa pode indicar que a versão é a mais recente.

Para remover a instalação de usuário e o catálogo, execute na ordem abaixo. Para uma instalação local, acrescente `--scope local` aos dois comandos dentro do projeto.

```sh
claude plugin uninstall istack@istack
claude plugin marketplace remove istack
```

Se você já criou links manuais em `~/.claude/skills/`, pode ver tanto `/impact-mode` quanto `/istack:impact-mode`. Use o comando com prefixo para escolher o plugin. Remova apenas os links manuais que você reconhece se quiser evitar duplicação. O instalador do Codex continua usando `.agents/skills/`.

## Desenvolvimento

Para testar as skills sem cadastrar um marketplace, na raiz do clone execute `claude --plugin-dir "$PWD"`. Para validar o pacote em um clone com Git, Python 3.10+ e Claude Code, execute:

```sh
python3 -m unittest discover -s tests
python3 tools/check_claude.py
```

O segundo comando prepara um diretório temporário com os caminhos rastreados pelo Git, valida os dois manifestos em modo estrito, instala o pacote, confere inventário e recursos e remove a instalação. Não faz chamadas a modelos. Use `git add` nos novos arquivos antes de validar. A versão fica em [plugin.json](../.claude-plugin/plugin.json). Incremente-a a cada versão distribuída para atualizar o cache dos clientes. O [marketplace](../.claude-plugin/marketplace.json) aponta para a raiz e usa a versão do plugin.

Documentação oficial do Claude Code sobre [instalação e acesso privado](https://code.claude.com/docs/en/plugins/install), [catálogos](https://code.claude.com/docs/en/plugins/create-marketplace) e [manifestos](https://code.claude.com/docs/en/plugins/manifest-reference).
