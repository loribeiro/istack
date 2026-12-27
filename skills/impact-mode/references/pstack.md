# Integração com o pstack

Escolha a menor rota que resolva a incerteza atual. No Claude Code, use a ferramenta Skill com o nome qualificado sem barra, como `pstack:statechart`. Para a pessoa, escreva `/pstack:statechart`. Use somente a distribuição do istack ou outra instalação explicitamente escolhida. Se a ferramenta recusar, faltar a skill ou houver conflito entre versões, indique o comando manual e prossiga com o que puder verificar diretamente. Não leia o cache para contornar uma recusa.

| Necessidade | Rota automática |
|---|---|
| Entender o funcionamento do código | /pstack:how |
| Recuperar a motivação no histórico | /pstack:why |
| Encontrar termos e analogias | /pstack:reframe |
| Comparar desenhos antes de implementar | /pstack:architect |
| Revisar uma medição de desempenho | /pstack:benchmark-checklist |
| Reproduzir um defeito com teste local ou TDD solicitado | /pstack:tdd |
| Criar verificação formal ligada ao código | /pstack:create-formal-verification-skill |
| Reconciliar modelo e código após mudanças | /pstack:maintain-formal-verification-skill |
| Verificar modelo existente com TLC e visualizar contraexemplo | /pstack:statechart |
| Coordenar implementação complexa autorizada | /pstack:poteto-mode |

## Escopo e retorno

Antes de cada chamada, aplique a [passagem](../../help/references/handoff.md) aos argumentos enviados. Reutilize o acordo inicial. Se faltar uma decisão indispensável, retome a [entrevista](../../help/references/grill.md) antes de agir, respeitando o modo escolhido. Deixe o poteto-mode escolher o playbook. Evite recursão, repetição de trabalho e outra delegação sem necessidade. Iniciar uma skill não autoriza instalar ferramentas, criar agentes, editar, publicar, abrir PR, fazer merge ou deploy. Respeite o escopo original em cada etapa. Em análise somente, dispense rotas que exigem mudanças. Não transforme propostas em ações.

Confira a saída real e registre alterações, comandos, resultados, limites e lacunas. Se a versão mudar, reavalie a cobertura. Um teste aprovado demonstra comportamento no cenário testado. Para avaliar efeito em produção, retome o guia de verify-impact quando houver medições. Se a hipótese falhar, volte ao diagnóstico.

## Codex

Com as skills distribuídas instaladas, use o nome local sem prefixo, como `$statechart`. Respeite a política do ambiente. Sem instalação, ofereça a rota manual ou uma verificação local autorizada e explicite o que ficou sem execução.
