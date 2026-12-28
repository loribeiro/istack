# Parecer da RC2 · Opus 5.6

Revisão 2f229f7. Parecer histórico anterior à publicação da 0.14.0. Ver [notas da versão](../CHANGELOG.md). As 95 sessões produziram 110 turnos. O painel consumiu US$ 4,9831 e a calibração US$ 1,2941. O custo total registrado foi US$ 6,2772. As 12 solicitações da ferramenta Skill retornaram sem erro. Carregamento não demonstra conclusão.

| Grupo · 15 sessões por grupo | Tokens com cache | US$ | Mediana do fluxo |
|---|---:|---:|---:|
| A · puro | 216564 | 0,7604 | 4,68 s |
| B · pstack | 312469 | 0,9512 | 5,73 s |
| C · automático | 335559 | 1,0470 | 9,42 s |
| D · help | 341965 | 1,0963 | 8,24 s |
| E · impact-mode | 345468 | 1,1282 | 9,75 s |

## Roteamento e rastreamento

O help respondeu diretamente em A01–A05, pediu esclarecimento em B01–B05 e indicou diagnose-system em C01–C05. D01 e D04 foram para statechart, D02 e D05 para tdd, D03 para benchmark-checklist. Dez verdadeiros positivos e dez verdadeiros negativos, sem destino fora do conjunto aceito. Em A04 a sugestão da checklist foi opcional. Em D05 o agente apontou o erro de subtração pela leitura e deixou explícito que faltava executar testes. O protocolo avaliou a escolha do destino, sem executar os comandos gerados. Uma repetição por caso.

No painel, nenhum dos quinze pedidos do help gerou passagem obrigatória. O caso de TLA+ solicitava análise. A calibração com execução explícita demonstrou a distinção. Os 43 turnos instrumentados do painel e os 20 de calibração tiveram rotas declaradas. Cada uma das sete continuações instrumentadas exibiu dois resultados de uso no histórico acumulado. Os demais turnos não tinham histórico do istack.

## Consumo e qualidade

O help economizou 67,3% frente à 0.13.0, mas consumiu 2,6% mais que a RC1. O impact-mode economizou 4,5% frente à 0.13.0 e 3,3% frente à RC1. A meta de 20% requer no máximo 289290 tokens. As comparações históricas têm protocolos e instrumentação diferentes.

| Cenário E | Tokens |
|---|---:|
| Intenção | 127894 |
| TLA+ | 96431 |
| Correção de intenção | 41450 |
| Benchmark | 40100 |
| Dashboard | 39593 |

O caso de intenção em E consumiu 58817 tokens a mais que em A. A diferença supera a lacuna de 56178 tokens para a meta. Isso não significa que toda a diferença seja recuperável. As três primeiras mensagens de E leram um guia do help. O próximo experimento deve alternar a pergunta inicial curta e o guia atual, mantendo as mesmas respostas simuladas, permissões e instrumentação. Medir custo, pergunta relevante, preservação da restrição de custo e conclusão do diagnóstico.

Nos nove casos de revisão de PRs com istack houve recomendação de medir efeitos adversos junto ao ganho. A revisão foi feita com grupos conhecidos. Notas independentes, falhas críticas e verificação das especificações com TLC permanecem em aberto. Não publicar com base apenas na classificação automática.
