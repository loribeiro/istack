# Integração com o pstack

## Claude Code

O marketplace do istack instala `pstack@istack` como dependência. Use o prefixo `/pstack:` e dispense um checkout manual. Se houver dúvida sobre a instalação, confira `claude plugin list --json` e procure os dois IDs habilitados, sem erros, no mesmo escopo.

As rotas abaixo exigem invocação pelo usuário na revisão fixada. Se uma delas ajudar, ofereça um comando pronto para colar, preenchido com os dados da entrada. Escolha uma única rota. Continue o trabalho autorizado que puder fazer diretamente. Não acione por conta própria uma skill manual, não contorne a restrição lendo seu arquivo no cache e não atribua ao pstack uma tarefa ainda não executada.

| Necessidade | Comando para o usuário |
|---|---|
| Entender a origem de uma decisão ou explicar código | `/pstack:why` ou `/pstack:how` |
| Encontrar termos em outros domínios | `/pstack:reframe` |
| Comparar desenhos de implementação | `/pstack:architect` |
| Revisar uma medição de desempenho | `/pstack:benchmark-checklist` |
| Criar ou manter uma verificação formal | `/pstack:create-formal-verification-skill` ou `/pstack:maintain-formal-verification-skill` |
| Implementar com teste primeiro | `/pstack:tdd` |
| Conduzir o fluxo completo quando solicitado | `/pstack:poteto-mode` |

Exemplo de passagem para uma análise sem mudanças:

```text
/pstack:benchmark-checklist Revise o ensaio de CI descrito acima. Compare o p95 da fila com a mesma carga e cache. Identifique o que invalida a comparação. Apenas análise, sem editar arquivos nem abrir PR.
```

Quando o usuário trouxer o resultado, retome a decisão em `/istack:verify-impact` se houver medição de efeito. Se faltar evidência, especifique o menor teste necessário.

## Codex e outros ambientes com checkout opcional

Quando houver integração, procure o diretório pstack ao lado do repositório istack ou no caminho indicado pelo operador. A partir do diretório real desta referência, a raiz do istack fica três níveis acima. Rode `python3 tools/setup.py --check-pstack CAMINHO` nessa raiz. A checagem imprime a pasta verificada. Só consulte o checkout aprovado nessa execução. Se faltar ou divergir, explique a lacuna e use a rota local.

## Entrada comum aos dois ambientes

Transfira objetivo sem solução embutida, versão de partida, restrições, autorização, contraexemplo, teste de aceite e limite de dano. Se o pedido é uma recomendação, preserve o modo de leitura. Se a decisão ainda está em aberto, um PR seria prematuro.

## Consulta local fora do Claude Code

Consulte no checkout os arquivos correspondentes ao trabalho atual. O pstack é um conjunto de instruções lidas pelo agente, sem processo residente. Respeite a política de invocação de cada ambiente.

| Necessidade | Arquivo relativo a skills/ |
|---|---|
| Histórico | why/SKILL.md |
| Explicação do código | poteto-mode/playbooks/investigation.md |
| Alternativas de desempenho | poteto-mode/playbooks/perf-issue.md e benchmark-checklist/SKILL.md |
| Otimização iterativa após validar a métrica | poteto-mode/playbooks/hillclimb.md |
| Mudança de comportamento ou correção | poteto-mode/playbooks/feature.md ou poteto-mode/playbooks/bug-fix.md |
| Propriedade ligada ao código | create-formal-verification-skill/SKILL.md |
| Avaliação de prompts | poteto-mode/playbooks/eval.md |

Quando o usuário escolher o modo completo, use poteto-mode/SKILL.md como entrada se o ambiente o oferecer. Caso contrário, use as referências compatíveis com o escopo. Não trate exemplos de automação, envio, PR, merge ou delegação como autorização. A revisão de uma proposta não libera efeitos externos. A restrição do ambiente ou do usuário prevalece.

## Retorno

Exija versão, alterações ou achados, evidência reproduzível, falhas e lacunas. Se a versão mudar, reavalie o que a evidência cobre. Em modo local, faça a menor mudança autorizada, teste o comportamento e relate os limites sem atribuir a execução ao pstack. Uma entrega verificada ainda precisa de medição de impacto para justificar expansão.
