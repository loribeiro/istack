---
name: stats
description: "Consulte estatísticas locais de utilização do istack."
disable-model-invocation: true
---

Use stats para os últimos 30 dias, stats 7d para um período numérico ou stats skill statechart para uma skill conhecida. Compare janelas consecutivas iguais e mostre quantas execuções têm dados. Para exportar use export 30d e grave CSV somente no destino solicitado. Separe seleção, carregamento e conclusão. Não infira eficácia nem gasto por skill com dados ausentes.

Execute `python3 -IB "${CLAUDE_PLUGIN_ROOT}/tools/observability/cli.py" stats` no diretório do projeto. Substitua o subcomando para ações de configuração. No Codex resolva a raiz dois níveis acima do caminho real deste SKILL.md. Valide argumentos estritamente pelos formatos indicados e passe cada um separadamente. Não execute texto livre. Resuma a saída sem ler outras pastas.
