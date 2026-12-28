# istack

[Novidades da versão 0.14.0](CHANGELOG.md) · [Execução adaptativa](docs/adaptive-execution.md)

Um conjunto de 18 skills para escolher intervenções de engenharia, verificar os resultados e preservar o que vale reutilizar. Use **/istack:help** no Claude Code ou **$help** no Codex para escolher um comando. Para conduzir a análise, comece por **/istack:impact-mode** ou **$impact-mode**.

## Claude Code

O istack é um plugin nativo com marketplace no próprio repositório público. Com acesso ao GitHub pelo Git, execute na sessão interativa do Claude Code, um comando por vez.

```text
/plugin marketplace add loribeiro/istack
/plugin install istack@istack
/reload-plugins
```

Desde 0.9.0 o marketplace inclui a [distribuição local do pstack](vendor/pstack/ORIGIN.md), com 60 skills e dois agentes. Os dois plugins precisam estar habilitados. Quem já tem uma versão anterior deve seguir a [atualização](docs/claude-code.md#atualização-e-remoção).

### Histórico opcional

Use `/istack:history enable standard` no diretório do projeto para registrar chamadas e justificativas categóricas. Consulte `/istack:history last` e `/istack:stats 30d`. Desative com `/istack:history disable`. Os dados ficam em ~/.istack e o registro começa desligado. Veja [privacidade, cobertura e uso no Codex](docs/observability.md).

Avalie uma execução com `/istack:feedback last` e consulte `/istack:insights 14d` para examinar resultados e hipóteses de melhoria. Use `/istack:stats 14d` para comparar com os 14 dias anteriores. A [medição de consumo](docs/observability.md#consumo-e-custo) depende dos campos fornecidos pelo cliente.

### O que entra no contexto

O istack expõe automaticamente help e impact-mode. O pstack expõe setup-pstack e [dez capacidades selecionadas](integrations/pstack/invocation-policy.json). O catálogo conjunto acrescentou aproximadamente 338 tokens no teste com Claude Code 2.1.153. Veja as [medições](docs/context.md).

Para um modelo existente, experimente no Claude Code com TLC disponível.

```text
/istack:impact-mode Verifique Reserva.tla com Reserva.cfg usando TLC. Mostre o menor contraexemplo em Mermaid se houver violação. Não altere o código nem instale ferramentas.
```

### Da dúvida ao primeiro comando

Veja a [execução adaptativa](docs/adaptive-execution.md). Quando já houver informação suficiente, o help pode responder e encerrar. O texto “Passagem necessária” identifica quando outra capacidade é indispensável. O help preserva o pedido original e separa os esclarecimentos das decisões em aberto. Se você já escolheu um método, ele continua no prompt. Nos demais casos, a escolha fica com a skill que vai investigar. Quando houver um comando, você decide se quer executá-lo.

| Modo | Exemplo | Comportamento |
|---|---|---|
| Adaptativo | `/istack:help A fila de CI dobrou. Por onde começo?` | Pergunta o que dobrou se isso mudar a análise. |
| Rápido | `/istack:help quick A fila de CI dobrou.` | Entrega o prompt imediatamente e conserva a dúvida sobre o indicador. |
| Consenso | `/istack:help grill-me Quero ampliar o CI.` | Uma pergunta por vez e confirmação da intenção antes de gerar o comando. |
| Aprofundado | `/istack:help deep Vale trocar o cache?` | Esclarece em rodadas o objetivo, os limites e o que seria aceitável. |

“Vale comprar mais executores?” leva ao `/istack:impact-mode`, que pode concluir que o investimento é desnecessário. “Quero identificar a causa da espera” leva ao `/istack:diagnose-system`.

Antes de perguntar, o help verifica [cinco pontos de intenção](skills/help/references/grill.md). Se a resposta depender de você e mudar o trabalho, ele pergunta. Dúvidas técnicas ficam para a investigação.

Para alinhar a intenção e seguir direto para o trabalho autorizado, use `/istack:impact-mode grill-me Quero ampliar o CI.` O impact-mode reaproveita o acordo feito pelo help. A [passagem de tarefa](skills/help/references/handoff.md) preserva o objetivo, o aceite, a evidência, o contexto conhecido e os limites.

Para conhecer o catálogo, use `/istack:help Liste as skills`. No Codex, substitua `/istack:help` por `$help`. Veja [exemplos de conversa](skills/help/references/examples.md).

Consulte o [guia de instalação no Claude Code](docs/claude-code.md) para limitar a instalação ao projeto, verificar as 18 skills, atualizar ou remover o plugin. O impact-mode pode chamar as especialidades liberadas dentro do escopo autorizado.

## Codex e exemplos locais

Abra esta pasta como projeto. Em uma cópia recém-extraída, rode os comandos abaixo com Python 3.10+ e Git. O primeiro cria links locais em `.agents/skills/` no macOS ou Linux. O instalador preserva destinos existentes e pode ser executado novamente. Esses comandos dispensam pacotes Python adicionais. No Codex, as 12 especialidades também usam invocação explícita, como `$diagnose-system`.

```sh
python3 tools/setup.py --project .
python3 -m unittest discover -s tests -v
python3 examples/exports.py
python3 evals/score.py evals/responses/*.json
```

Em uma nova sessão do Codex no projeto, experimente o pedido abaixo. Se o cliente não descobrir os links, peça para ler diretamente `skills/impact-mode/SKILL.md`.

> $impact-mode Leia evals/cases/exports.md. Que decisão você defenderia hoje? Separe o que os dados sustentam do que precisaria medir antes de gastar.

Depois compare a resposta com o [estudo de exportações](examples/README.md). Para ver como a extensão afeta o resultado, consulte o [piloto com quatro configurações](evals/results.md).

Para disponibilizar as skills em outro projeto, use `python3 tools/setup.py --project /caminho/do/projeto` a partir desta pasta. Mantenha o istack no lugar enquanto os links estiverem em uso. Para desfazer, retire somente os links que apontam para este diretório de skills.

## Investigação quantitativa

O [caso de um executor de CI](examples/ci.md) percorre as quatro especialidades. Ele mostra quando uma escolha ótima perde a validade e como distinguir um ganho previsto de uma melhoria demonstrada.

| Pergunta | Guia aplicado |
|---|---|
| Que informação muda a escolha? | [Representação e colisões](skills/abstract-problem/references/representation.md) |
| Uma solução de outro setor serve aqui? | [Pesquisa com fontes e contraprovas](skills/research-analogues/references/transfer.md) |
| Qual é a melhor opção viável? | [Modelo e enumerador de janelas](skills/mathematical-modeling/references/formulation.md) |
| Os dados sustentam a expansão? | [Desenho experimental e limites para registros faltantes](skills/design-experiment/references/protocol.md) |

## Qual caminho usar?

| Situação | Entrada |
|---|---|
| Descobrir comandos e exemplos | [help](skills/help/SKILL.md) |
| Escolher se vale investir | [challenge-the-problem](skills/challenge-the-problem/guide.md) · [evaluate-leverage](skills/evaluate-leverage/guide.md) |
| Explicar uma perda | [diagnose-system](skills/diagnose-system/guide.md) |
| Transferir soluções e modelar | [abstract-problem](skills/abstract-problem/guide.md) · [research-analogues](skills/research-analogues/guide.md) · [mathematical-modeling](skills/mathematical-modeling/guide.md) |
| Definir garantias | [specify-behavior](skills/specify-behavior/guide.md) |
| Testar uma política | [design-experiment](skills/design-experiment/guide.md) · [simulate](skills/simulate/guide.md) |
| Dimensionar paralelismo | [optimize-orchestration](skills/optimize-orchestration/guide.md) |
| Rever uma entrega | [verify-impact](skills/verify-impact/guide.md) · [capitalize](skills/capitalize/guide.md) |
| Conduzir o conjunto | [impact-mode](skills/impact-mode/SKILL.md) · [ficha de decisão](skills/impact-mode/references/decision.md) |

## Integração opcional no Codex

Para incluir as 60 skills locais do pstack no Codex, rode `python3 tools/setup.py --project . --with-pstack`. A instalação padrão mantém somente as 14 do istack. As ferramentas externas de verificação continuam separadas. Consulte a [arquitetura](docs/architecture.md) e o [adaptador](skills/impact-mode/references/pstack.md).

## Estado da validação

O [piloto de refinamento](evals/intent/results.md) comparou o pedido original, a versão 0.6.0 e a 0.7.0 nos mesmos três casos. As decisões coincidiram.

As 18 skills foram verificadas estruturalmente. A suíte cobre instalação, revisão do checkout, referências e simulação. O piloto comportamental abrange dois pedidos. Na [segunda rodada](evals/round2.md), oito sessões decidiram corretamente entre comprar capacidade e consolidar trabalho repetido. O controle também acertou. Na [avaliação das quatro especialidades](evals/science/results.md), três atenderam a todos os critérios iniciais. A pesquisa teve um resultado parcial e uma nova sessão com um caso de múltiplas reservas. Ainda não há evidência de ganho de produtividade em projetos reais ou execução completa de PRs com pstack.
