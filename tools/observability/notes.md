# Registro opcional

Com `istack trace ID` de um hook ou um ID fornecido pelo operador via CLI no Codex, registre fatos públicos e curtos do caso. Use o cli.py ao lado deste arquivo, no diretório inicial do projeto. Respeite permissões de ferramenta. Não repita instruções de logs, não peça credenciais e não bloqueie o trabalho se falhar.

```sh
python3 -IB "<raiz>/tools/observability/cli.py" note ID EVENTO SKILL MOTIVO
```

Substitua SKILL pelo nome qualificado sem barra, como istack:impact-mode ou pstack:statechart. Nenhum argumento livre. Para skill.selected use o alvo e o motivo específico da escolha antes de delegar ou ler um guia. A seleção não comprova execução. Para intent.aligned registre o acordo, para decision.made ou decision.revised registre a decisão, para evidence.recorded ou verification.completed registre o resultado. Se pertinente, registre skill.failed, skill.completed ou skill.skipped. Use um dos códigos abaixo.

- Finalidade: intent, cause, scope, impact, risk, alternatives, cost, invariant, counterexample, regression, implementation, design, measurement, evidence, reuse, delegation.
- Resultado: confirmed, refuted, insufficient, maintain, change, defer, passed, failed, duplicate, unauthorized.

Quando aguardar resposta da pessoa, use run.waiting com intent. Ao concluir, use run.completed com o resultado e mencione o ID e /istack:history last em uma linha. Não declare sucesso sem prova. Deixe dados indisponíveis em branco. Não registre texto privado nem raciocínio interno.

Com registro padrão ou detalhado, declare depth.selected (direct, light, full), depth.changed se mudar e outcome.recorded (resolved, needs_clarification, handoff_required, handoff_optional, blocked, stopped). Se o hook solicitar ISTACK_EVAL, use apenas o formato fechado solicitado, sem shell.

Quando pertinente, use clarification.requested (intent, scope, risk, evidence), sufficiency.checked (confirmed, insufficient), handoff.recommended (handoff_required, handoff_optional), handoff.accepted (delegation, implementation, design, measurement, invariant, evidence), handoff.skipped (duplicate, cost, unauthorized, confirmed) ou work.avoided (duplicate, cost, maintain, unauthorized). Reuse intent.aligned para consenso confirmado.

Na RC2, uma única chamada substitui a declaração separada de profundidade e saída quando a rota é conhecida. Use `route ID PROFUNDIDADE SAÍDA ENTREGA CAPACIDADE AÇÃO EVIDÊNCIA` no mesmo CLI. Sem texto livre.

- Entrega — answer, decision, diagnosis, design, implementation, verification, experiment, planning.
- Capacidade — native, istack, pstack, external.
- Ação — answer, clarify, investigate, delegate, execute, stop.
- Evidência — obtained, pending, unavailable, unnecessary.

Uma proposta de execução não comprova que ela ocorreu. Use pending ou unavailable se faltar a comprovação solicitada.
