---
name: history
description: "Consulte o histórico local ou configure o registro opcional."
disable-model-invocation: true
---

Sem argumentos, liste as execuções. Para last ou um ID hexadecimal de 32 caracteres, mostre o relatório. Para status, disable ou cleanup use a ação homônima. Só habilite após pedido explícito de enable. Explique o registro local em ~/.istack, a retenção de 30 dias e a desativação por disable. Aceite minimal, standard ou detailed após enable. Não envie dados externos.

Execute `python3 -IB "${CLAUDE_PLUGIN_ROOT}/tools/observability/cli.py" history` no diretório do projeto. Substitua o subcomando para ações de configuração. No Codex resolva a raiz dois níveis acima do caminho real deste SKILL.md. Valide argumentos estritamente pelos formatos indicados e passe cada um separadamente. Não execute texto livre. Resuma a saída sem ler outras pastas.
