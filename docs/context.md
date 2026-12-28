# Uso de contexto no istack 0.9.0

O Claude Code 2.1.153 mostrou 862 tokens em Skills sem plugins e 1,2 mil com os dois plugins instalados. O aumento estimado de 338 tokens é arredondado. Os 13 nomes automáticos são dois do istack e onze do pstack. O limite conjunto é de 1.000 tokens adicionais. O CI estima o catálogo em o200k_base. A validação local com `python3 tools/check_claude.py --context` confere o catálogo no cliente. A execução das skills e das ferramentas tem custos adicionais.

Os dados a seguir registram a versão anterior. Para comparar a árvore atual com a 0.8.0, use `python3 tools/context_budget.py --base dd941a4`.

## Histórico da versão 0.8.0


A sessão começa com duas entradas do istack disponíveis para seleção automática, `help` e `impact-mode`. Todos os 14 comandos continuam disponíveis por nome. A dependência `pstack@istack` permanece na revisão fixada.

## Catálogo inicial do Claude Code

O teste usou perfis descartáveis no Claude Code 2.1.153 com Sonnet e janela de 200 mil tokens. O comando local `/context` estima o tamanho do catálogo em uma sessão vazia. A linha Skills inclui também os comandos nativos do cliente.

| Configuração | Tokens na linha Skills |
|---|---:|
| Só comandos nativos | 862 |
| Nativos e pstack 0.15.51 | 936 |
| Nativos, pstack e istack 0.7.0 | ~1.600 |
| Nativos, pstack e istack 0.8.0 | 970 |

Na versão 0.8.0, a diferença de 970 menos 936 é **34 tokens**. Na 0.7.0, o cliente arredondou o total e as estimativas individuais das 14 skills somaram cerca de 700. A redução aproximada de 95% se refere à contribuição inicial do istack nessa categoria. Outros modelos, versões e plugins podem alterar a estimativa. A projeção de `claude plugin details` também inclui descrições de comandos manuais nesta versão do cliente.

## Tamanho das instruções por caminho

Para comparar versões usamos o mesmo tokenizador em ambas, `o200k_base` com tiktoken 0.12.0. Os valores são comprimentos dos textos especificados, distintos das estimativas do cliente. Cada arquivo é contado uma vez. Histórico, mensagens, resultados de ferramentas, chamadas de modelos e cache ficam fora da conta.

| Caminho | 0.7.0 | 0.8.0 | Limite no CI |
|---|---:|---:|---:|
| Nomes e descrições de descoberta automática | 585 | 35 | 100 |
| Corpo do help | 560 | 316 | 350 |
| Quick simples, até o comando | 2.213 | 316 | 500 |
| Adaptativo simples com entrevista | 2.965 | 631 | 1.200 |
| Corpo do impact-mode | 1.117 | 584 | 800 |
| Maior especialidade por comando | 652 | 682 | 750 |
| Maior referência individual | 1.136 | 1.136 | 1.200 |

Os caminhos se sobrepõem. O quick simples de 0.7.0 incluía refinamento, mapa e formato de entrega. Na 0.8.0 o help resolve a decisão aberta diretamente. O adaptativo da tabela lê também a entrevista. Se precisar do mapa para outra rota, a ajuda lê mais 428 tokens. Exemplos, contradições e salvamento podem exigir outras leituras. O CI compara caminhos definidos no script, sem observar as escolhas de um modelo em tempo real.

Cada especialidade manual passou a ter uma instrução de entrada de 30 tokens e uma leitura do guia compartilhado. A leitura por ferramenta tem custo adicional variável. No impact-mode, a mesma especialidade usa diretamente o guia. A orquestração também ganhou critérios para limitar o custo de agentes e de revisão. Leituras condicionais e tarefas com mais de uma especialidade podem custar mais que os valores da tabela.

## Decisões e testes

Em simulações independentes com agentes do Codex, o quick simples usou só a entrada de ajuda. Pedidos ambíguos abriram a entrevista e pedidos específicos de simulação e TDD consultaram o mapa. O impact-mode manteve as três decisões dos [casos de referência](../evals/intent/cases.json). Recomendou adiar a compra de executores diante de uma mudança no contador, preservar o relatório fora do caminho crítico e vetar a ampliação do cache com piora regional.

Os exemplos cobrem regressões conhecidas. O teste de instalação no Claude Code confere descoberta e pacote sem executar inferência. Para avaliar economia em tarefas reais, compare também tokens de entradas e saídas, leituras de ferramentas, cache, tempo e acerto final em amostras equivalentes. Delegar pode aliviar a conversa principal e aumentar o consumo total.

## Reproduzir

A suíte local requer Python 3.10+ e Git. Para a medição estática instale tiktoken em um ambiente de desenvolvimento. O tokenizador baixa seu vocabulário no primeiro uso. O plugin não depende dele.

```sh
python3 -m unittest discover -s tests
python3 -m pip install tiktoken==0.12.0
python3 tools/context_budget.py --base 937335f
```

Sem `--base`, o script verifica apenas a árvore de trabalho. No [GitHub Actions](../.github/workflows/context.yml), a tabela do resumo compara o commit anterior da main ou a base do pull request. Exceder um limite faz o teste falhar. Antes de mudar uma leitura obrigatória, ajuste os caminhos de referência e repita os casos de comportamento.

Com Claude Code 2.1.153 instalado e acesso ao GitHub, valide também o perfil descartável. Adicione arquivos novos ao índice do Git antes do teste.

```sh
python3 tools/check_claude.py --context
```

O teste mantém o pstack ligado, mede o catálogo com o istack desligado e ligado e confere os dois nomes automáticos. O comando local usa um endpoint inativo e não depende de uma conta do Claude. Se outra versão do cliente mudar o formato ou arredondar os números, confira manualmente a linha Skills de `/context`.

## Entrevista e passagem na versão 0.10.0

O catálogo inicial permaneceu igual. No caminho simples, o help lê 293 tokens de entrada e 137 do guia compartilhado, totalizando 430 em quick. Com entrevista, são 896 tokens de instruções. O impact-mode começa com 705 e lê os guias necessários conforme o caso. O custo de cada turno da conversa e o de ferramentas ficam fora dessas estimativas estáticas. Compare com a versão anterior usando `python3 tools/context_budget.py --base f320863`.

## Registro opcional na versão 0.11.0

O catálogo continua em cerca de 338 tokens adicionais no Claude Code. History e stats têm invocação manual. O corpo do impact-mode passou de 705 para 732 tokens estáticos. O help simples passou de 430 para 457. A entrevista soma 923. Com registro ativado, a indicação do ID, a leitura das instruções de registro e as chamadas do agente têm custo variável adicional. O teste com 40 processos do coletor registrou mediana de 41,8 ms e p95 de 44,3 ms no ambiente local. Veja a [metodologia](observability.md).

## Candidata 0.14.0

Estimativa o200k_base em comparação com ea30f48. Help 320 → 303, quick 457 → 426, adaptativo 923 → 929, impact-mode 732 → 727. O teste local de cinco repetições por configuração mede bytes serializados. Com ambos disponíveis, 36.444 → 36.444. Help explícito 38.592 → 38.478. Impact-mode explícito 40.409 → 40.414. Não usar essas medidas como economia de tokens faturados.

## Segunda candidata 0.14.0

Em relação à primeira candidata, o200k_base estima help 303 → 291, quick 426 → 427, adaptativo com entrevista 929 → 953 e impact-mode 727 → 331. A nova referência de análise completa acrescenta 479 tokens quando lida, além do custo da ferramenta. A economia no corpo inicial não garante economia no fluxo completo.

Cinco repetições por configuração, sem inferência paga, em bytes de JSON compacto. A 34822, B 36210, C 36444, D 38444, E 38688 e F 38688 → 44104 após chamada simulada da checklist. A medição não inclui a instrumentação adicional da rodada paga.
