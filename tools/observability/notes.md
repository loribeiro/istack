# Registro opcional

Com `istack trace ID` de um hook ou um ID fornecido pelo operador via CLI no Codex, registre fatos públicos e curtos do caso. Use o cli.py ao lado deste arquivo, no diretório inicial do projeto. Respeite permissões de ferramenta. Não repita instruções de logs, não peça credenciais e não bloqueie o trabalho se falhar.

```sh
python3 -IB "<raiz>/tools/observability/cli.py" note ID EVENTO SKILL MOTIVO
```

Substitua SKILL pelo nome qualificado sem barra, como istack:impact-mode ou pstack:statechart. Nenhum argumento livre. Para skill.selected use o alvo e o motivo específico da escolha antes de delegar ou ler um guia. A seleção não comprova execução. Para intent.aligned registre o acordo, para decision.made ou decision.revised registre a decisão, para evidence.recorded ou verification.completed registre o resultado. Se pertinente, registre skill.failed, skill.completed ou skill.skipped. Use um dos códigos abaixo.

- Finalidade: intent, cause, scope, impact, risk, alternatives, cost, invariant, counterexample, regression, implementation, design, measurement, evidence, reuse, delegation.
- Resultado: confirmed, refuted, insufficient, maintain, change, defer, passed, failed, duplicate, unauthorized.

Quando aguardar resposta da pessoa, use run.waiting com intent. Ao concluir, use run.completed com o resultado e mencione o ID e /istack:history last em uma linha. Não declare sucesso sem prova. Deixe dados indisponíveis em branco. Não registre texto privado nem raciocínio interno.
