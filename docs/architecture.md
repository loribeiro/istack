# Arquitetura e decisões de integração

**Decisão de 26 de dezembro de 2026.** Manter um repositório independente com integração por instruções e revisão fixada. O framework é conteúdo para agentes com utilitários locais. A escolha das rotas é interpretada pelo agente, sem um serviço de execução ou motor determinístico.

## Limites entre os projetos

O [checkout analisado](https://github.com/backnotprop/pstack/tree/8b6f0a1f7f2bb11009816b76701f03ed5ebb56c7) contém 60 arquivos de skills, incluindo 24 princípios, e 22 playbooks em poteto-mode. A contagem vem da árvore Git da revisão fixada. A leitura de uma skill externa não concede permissão para efeitos adicionais.

| Origem no pstack | Dependências e efeito | Decisão do istack |
|---|---|---|
| poteto-mode | Classifica por tarefa e direciona para playbooks. Alguns terminam em abertura de PR. | Preservar o escopo do pedido. Rodar uma análise em modo de leitura quando esse for o objetivo. |
| investigation, why e reframe | Código, histórico e termos de outras áreas | Distinguir intenção histórica, mecanismo medido e analogia sugerida. |
| feature, architect e arena | Desenho, alternativas e implementação delegada | Fixar contrato e titular da integração antes de distribuir trabalho. |
| perf-issue, hillclimb e benchmark-checklist | Medição repetida, retenção ou reversão de tentativas | Validar unidade, coorte e limites de dano antes de otimizar. |
| eval | Comparação cega de variantes de prompts | Reutilizar controles conforme disponibilidade. O piloto desta versão tem revisão manual aberta. |
| create-formal-verification-skill, statechart e maintain-formal-verification-skill | Propriedade ligada à implementação, contraexemplos e manutenção | Definir semântica e progresso antes de escolher a ferramenta e conferir correspondência depois. |
| swarm, interrogate e autopilot-full | Distribuição, revisão e possível merge | Separar autorização, versão, capacidade de revisão e conclusão do efeito. |
| reflect, correct e show-me-your-work | Aprendizados da sessão e evidência | Separar a decisão de adoção da demonstração de transferência e do custo de manutenção. |

## Decisões de projeto

1. **Rigor proporcional.** Uma edição local com teste claro não precisa de pesquisa. Uma escolha com efeitos compartilhados deve ter dono, critério de recuo e observação do efeito. A falta de um modelo formal não impede a correção de um erro trivial.
2. **Um único registro.** A [ficha](../skills/impact-mode/references/decision.md) liga perda, mecanismo, propriedade, experimento e efeito. Cada skill pode devolver somente o trecho que mudou a escolha.
3. **Dependência local.** O marketplace instala vendor/pstack como pstack@istack. A [política](../integrations/pstack/invocation-policy.json) libera dez rotas. O [adaptador](../skills/impact-mode/references/pstack.md) escolhe a menor rota e delimita o trabalho.
4. **Portabilidade.** Links relativos mantêm as especialidades juntas. O pstack pode depender de ferramentas do host, modelos, credenciais e recursos de outros plugins. Não instalar essas dependências implicitamente. Na ausência de suporte, registrar a limitação e seguir com o trabalho local permitido.
5. **Distribuição reproduzível.** A licença MIT e a autoria ficam em vendor/pstack/LICENSE. O manifesto Claude tem versão própria. O plugin.json da raiz do pstack registra a versão upstream.

## Atualizar a distribuição

Trabalhe em uma árvore limpa. Atualize a revisão em integrations/pstack/version.lock e incremente a versão da política e a do istack. Revise as mudanças de permissões, agentes e scripts antes de executar a nova versão. Com um clone do backnotprop/pstack que contenha o commit, execute na raiz do istack.

```sh
python3 tools/sync_pstack.py ../pstack
python3 tools/sync_pstack.py ../pstack --check
git add -f vendor/pstack
python3 -m unittest discover -s tests
python3 tools/check_claude.py --context
python3 experiments/pstack/probe.py
```

O CI reconstrói o pacote da revisão fixada e compara arquivos e bits de execução. A seleção de uma nova revisão exige revisão humana. Consulte os [testes de integração](../experiments/pstack/README.md).

## Descoberta e execução

Na versão 0.8.0, `help` e `impact-mode` mantêm descoberta automática. Cada uma das outras 12 pastas contém uma entrada manual em `SKILL.md` com `disable-model-invocation: true` e a política equivalente do Codex em `agents/openai.yaml`. O arquivo `guide.md` na mesma pasta concentra a lógica compartilhada. Tanto a entrada manual quanto o roteador consultam esse guia. Os caminhos dos recursos dentro dele são relativos à pasta da especialidade.

O roteador reduz dados na origem, reaproveita evidências e avalia o custo de iniciar agentes. O [guia de orquestração](../skills/optimize-orchestration/guide.md) detalha o critério de delegação. Os [limites de contexto](context.md) cobrem o índice, os caminhos simples de ajuda e as instruções de cada componente.

## Como o help prepara uma tarefa

Desde a versão 0.6.0, [help](../skills/help/SKILL.md) seleciona referências sob demanda. A [entrevista](../skills/help/references/grill.md) identifica decisões em aberto. A partir da versão 0.7.0, o [refinamento](../skills/help/references/sharpen.md) preserva o pedido original, os esclarecimentos e os limites aceitos. Hipóteses do usuário continuam em avaliação. Uma técnica exigida pelo usuário continua obrigatória. O [mapa](../skills/help/references/routing.md) escolhe a entrada para o [prompt final](../skills/help/references/prompt.md). A conversa guarda as respostas. A partir de 0.8.0, o caminho simples usa as instruções da entrada. O mapa, a entrevista e as referências de refinamento e entrega são consultados conforme o caso. O bloco pode ser salvo a pedido da pessoa, independentemente do [registro opcional](observability.md).

O [impact-mode](../skills/impact-mode/SKILL.md) confere se a formulação alterou a intenção. Antes de escolher fontes e métodos, verifica se a mudança observada representa perda e se a intervenção proposta pode afetar o resultado. Pode encerrar a investigação quando houver evidência suficiente para manter a situação atual. Para uma tarefa já decidida, segue o escopo acordado.

A entrevista foi inspirada em [grill-me e grilling, de Matt Pocock](https://github.com/mattpocock/skills/blob/main/skills/productivity/grilling/SKILL.md). O refinamento se inspira em [sharpen, de Lauren Tan, no espelho do pstack](https://github.com/backnotprop/pstack/blob/8b6f0a1f7f2bb11009816b76701f03ed5ebb56c7/skills/sharpen/SKILL.md). O istack usa instruções próprias, com profundidade ajustável, sem instalar o pacote de Matt Pocock ou invocar automaticamente comandos manuais do pstack.

## Atualização controlada

Compare o checkout novo em uma pasta separada com a revisão de [version.lock](../integrations/pstack/version.lock). Revise mudanças em autonomia, roteamento, efeitos externos, modelos e caminhos de arquivos. Atualize juntos o campo `source.sha` de pstack no [catálogo](../.claude-plugin/marketplace.json), `version.lock`, a versão do istack e o adaptador. Confira a instalação limpa e o caminho de atualização antes de publicar. Repita os cenários com a nova revisão. Mantenha a anterior disponível para recuo.

## Evidência e lacunas

Os [testes locais](../tests/test_project.py) exercitam limites do simulador e do instalador. O [protocolo de avaliação](../evals/protocol.md) mede decisões observáveis. Faltam ensaios de transferência entre pessoas, estabilidade entre modelos, revisão cega com repetições e um caso autorizado de entrega ponta a ponta. Não extrapole os resultados sintéticos para serviços reais.

## Revisão periódica

Toda segunda-feira, o [workflow de atualização](../.github/workflows/pstack.yml) compara a revisão com o espelho e, se houver diferença compatível, prepara um patch após os testes estáticos. Ele tem acesso de leitura. Revise o artefato pstack-review antes de aplicar com git apply. Incremente as versões do istack e da distribuição, regenere a cópia em uma árvore limpa e execute os testes de integração antes do merge. Mudanças incompatíveis exigem revisão da política.

## Alinhamento e passagem de tarefa na versão 0.10.0

O help e o impact-mode compartilham a [entrevista](../skills/help/references/grill.md). O modo grill-me reserva uma rodada para confirmar a síntese antes de prosseguir. Um pedido claro no modo adaptativo dispensa essa rodada. O acordo é local ao caso. Para outra sessão, inclua a síntese no bloco. Em caso de mudança de intenção, atualize o ponto afetado.

A [passagem](../skills/help/references/handoff.md) adapta o [guia do pstack](../vendor/pstack/skills/poteto-help/references/prompting.md). O help aplica o guia ao comando sugerido. O impact-mode e o adaptador o aplicam aos argumentos da delegação. A revisão é uma instrução ao modelo. Os testes de exemplos detectam regressões específicas, sem garantir a resposta de cada execução.
