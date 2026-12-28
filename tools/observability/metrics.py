"""Pure aggregation of local event metadata. No transcript or network access."""

import csv
import math
import sys
from collections import Counter, defaultdict

PARTS = (
    "input_tokens",
    "output_tokens",
    "cache_read_input_tokens",
    "cache_creation_input_tokens",
)
NUMBERS = (*PARTS, "total_tokens", "duration_ms", "cost_usd", "context_pct")
QUESTIONS = ("resolved", "changed", "unnecessary", "reuse")
ANSWERS = ("yes", "no", "unknown")
ROUTE = {
    "delivery_type": "answer decision diagnosis design implementation verification experiment planning".split(),
    "capability": "native istack pstack external".split(),
    "action": "answer clarify investigate delegate execute stop".split(),
    "evidence_status": "obtained pending unavailable unnecessary".split(),
}
EXTRA = {
    **{k: {"enum": values} for k, values in ROUTE.items()},
    "turn_id": {"type": "string", "pattern": "^[a-f0-9]{32}$"},
    **{k: {"type": "integer", "minimum": 0, "maximum": 10**12} for k in NUMBERS},
    "cost_usd": {"type": "number", "minimum": 0, "maximum": 10**9},
    "context_pct": {"type": "number", "minimum": 0, "maximum": 100},
    "session_key": {"type": "string", "pattern": "^[a-f0-9]{32}$"},
    "resource": {"type": "string", "pattern": "^[a-f0-9]{32}$"},
    **{k: {"enum": list(ANSWERS)} for k in QUESTIONS},
}


def safe(values):
    for name, v in values.items():
        rule = EXTRA[name]
        if "enum" in rule:
            if v not in rule["enum"]:
                raise ValueError(name)
        elif name in {"resource", "session_key", "turn_id"}:
            if (
                not isinstance(v, str)
                or len(v) != 32
                or set(v) - set("0123456789abcdef")
            ):
                raise ValueError(name)
        elif (
            type(v) not in ((int, float) if rule["type"] == "number" else (int,))
            or not 0 <= v <= rule["maximum"]
        ):
            raise ValueError(name)
    return values


def usage(obj):
    u = obj.get("usage") or {}
    if not isinstance(u, dict):
        raise ValueError("usage")
    fields = {k: u[k] for k in PARTS if k in u}
    if len(fields) == 4:
        fields["total_tokens"] = sum(safe(fields).values())
    return safe(fields)


def values(data):
    last = {}
    for row in data:
        if row["event"] == "feedback.recorded":
            last.update({k: row[k] for k in QUESTIONS if k in row})
    return last


def elapsed(data):
    end = next(
        (r for r in reversed(data) if r["event"] in {"run.completed", "turn.ended"}),
        None,
    )
    if not end:
        return None
    return max(0, end["time_ms"] - data[0]["time_ms"])


def result(data):
    turns = {r.get("turn_id"): r for r in data if r["event"] == "usage.result"}
    return {
        k: sum(t[k] for t in turns.values())
        for k in NUMBERS
        if turns and all(k in t for t in turns.values())
    }


def repeats(data):
    ids = [
        r["resource"] for r in data if r["event"] == "guide.loaded" and "resource" in r
    ]
    return len(ids) - len(set(ids)), len(ids)


def spans(data):
    nodes = {}
    for r in data:
        sid = r["span_id"]
        if sid == data[0]["run_id"]:
            continue
        n = nodes.setdefault(
            sid,
            dict(
                parent=r.get("parent_span_id"),
                label=r.get("skill", "agente"),
                events=[],
                duration=None,
            ),
        )
        if r["event"] == "agent.sample" and r.get("parent_span_id"):
            n["parent"] = r["parent_span_id"]
        n["events"].append(r)
        if "duration_ms" in r:
            n["duration"] = r["duration_ms"]
        if r["event"] in {"skill.completed", "skill.failed", "agent.completed"}:
            start = next(
                (
                    v
                    for v in n["events"]
                    if v["event"] in {"skill.started", "agent.started"}
                ),
                None,
            )
            if start and n["duration"] is None:
                n["duration"] = max(0, r["time_ms"] - start["time_ms"])
    return nodes


def tree(data):
    nodes = spans(data)
    root = data[0]["run_id"]
    children = defaultdict(list)
    for sid, node in nodes.items():
        children[node["parent"]].append(sid)
    lines = [
        "",
        "## Execução e delegações",
        "",
        f"- {data[0].get('skill', 'execução')} · {root[:8]}",
    ]
    visited = set()

    def render(sid, depth):
        if sid in visited:
            return
        visited.add(sid)
        n = nodes[sid]
        dur = (
            f"{n['duration']} ms"
            if n["duration"] is not None
            else "duração indisponível"
        )
        events = ", ".join(r["event"] for r in n["events"])
        lines.append("  " * depth + f"- {n['label']} · {sid[:8]} · {events} · {dur}")
        for sub in children[sid]:
            render(sub, depth + 1)

    for sid in children[root]:
        render(sid, 1)
    for sid in nodes:
        if sid not in visited:
            lines.append("- vínculo indisponível")
            render(sid, 1)
    for r in data:
        if r["event"] in {"usage.result", "agent.sample", "context.sample"}:
            label = {
                "usage.result": "Resultado do cliente",
                "agent.sample": "Agente, última requisição",
                "context.sample": "Janela observada",
            }[r["event"]]
            lines.append(
                f"- {label} · {r['span_id'][:8]} · "
                + ", ".join(f"{k}={r[k]}" for k in NUMBERS if k in r)
            )
    if values(data):
        lines.append(
            "- Feedback · " + ", ".join(f"{k}={v}" for k, v in values(data).items())
        )
    return lines + [""]


def percentile(xs, q):
    return sorted(xs)[math.ceil(len(xs) * q) - 1] if xs else "—"


def adaptive(runs):
    counts = Counter()
    for run in runs:
        last = {e["event"]: e.get("reason") for e in run if e["source"] == "reported"}
        depth = last.get("depth.changed", last.get("depth.selected"))
        outcome = last.get("outcome.recorded")
        counts["known"] += bool(depth and outcome)
        counts["direct"] += depth == "direct" and outcome == "resolved"
        counts["clarified"] += (
            "clarification.requested" in last or outcome == "needs_clarification"
        )
        counts["changed"] += "depth.changed" in last
        counts["required"] += outcome == "handoff_required"
        counts["optional"] += outcome == "handoff_optional"
        counts["avoided"] += "work.avoided" in last
        counts["evidence"] += "evidence.recorded" in last
    print(
        "Profundidade e saída declaradas", str(counts["known"]) + "/" + str(len(runs))
    )
    print(
        "Resoluções diretas",
        counts["direct"],
        "· esclarecimentos",
        counts["clarified"],
        "· mudanças de profundidade",
        counts["changed"],
    )
    print(
        "Passagens necessárias",
        counts["required"],
        "· opcionais",
        counts["optional"],
        "· trabalho evitado",
        counts["avoided"],
        "· com evidência",
        counts["evidence"],
    )


def summary(runs, target=None):
    if not target:
        adaptive(runs)
    print("Execuções", len(runs))
    selected = [e for r in runs for e in r if not target or e.get("skill") == target]
    for key, n in sorted(
        Counter(
            (e.get("skill", "—"), e["event"], e["source"]) for e in selected
        ).items()
    ):
        print(*key, n)
    if target:
        durations = [
            n["duration"]
            for r in runs
            for n in spans(r).values()
            if n["label"] == target and n["duration"] is not None
        ]
        print(
            "Duração da capacidade em ms · n",
            len(durations),
            "p50",
            percentile(durations, 0.5),
            "p95",
            percentile(durations, 0.95),
        )
        return
    for name, xs in (
        ("Intervalo em ms", [elapsed(r) for r in runs]),
        ("Tokens do cliente", [result(r).get("total_tokens") for r in runs]),
    ):
        xs = [x for x in xs if x is not None]
        print(
            name,
            "· n",
            len(xs),
            "média",
            round(sum(xs) / len(xs), 2) if xs else "—",
            "p50",
            percentile(xs, 0.5),
            "p95",
            percentile(xs, 0.95),
        )
    for k in (*PARTS, "cost_usd", "total_tokens"):
        xs = [result(r)[k] for r in runs if k in result(r)]
        print(k, round(sum(xs), 8) if xs else "—", "· n", len(xs))
    measured = [e["tokens"] for e in selected if "tokens" in e]
    print("Tokens declarados", sum(measured) if measured else "indisponíveis")
    print(
        "Releituras de guias",
        sum(repeats(r)[0] for r in runs),
        "de",
        sum(repeats(r)[1] for r in runs),
        "leituras identificadas",
    )
    print(
        "Pico observado da janela (%)",
        max((e["context_pct"] for e in selected if "context_pct" in e), default="—"),
    )


def export(runs):
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(
        [
            "run_id",
            "timestamp",
            "skill",
            "elapsed_ms",
            "rereads",
            *PARTS,
            "total_tokens",
            "cost_usd",
            *QUESTIONS,
        ]
    )
    for r in runs:
        writer.writerow(
            [
                r[0]["run_id"],
                r[0]["timestamp"],
                r[0].get("skill"),
                elapsed(r),
                repeats(r)[0],
                *(result(r).get(k) for k in (*PARTS, "total_tokens", "cost_usd")),
                *(values(r).get(k) for k in QUESTIONS),
            ]
        )


def assess(runs):
    """One vote per run. Compare selections by span and outcomes by named skill."""
    total = Counter()
    by_skill = defaultdict(Counter)
    for data in runs:
        fb = values(data)
        total["runs"] += 1
        if fb:
            total["feedback"] += 1
        for k, v in fb.items():
            if v != "unknown":
                total[k + "_known"] += 1
                total[k] += int(v == "yes")
        total["repeat"], total["reads"] = tuple(
            a + b for a, b in zip((total["repeat"], total["reads"]), repeats(data))
        )
        total["revised"] += int(any(e["event"] == "decision.revised" for e in data))
        total["delegated"] += int(any(e["event"] == "agent.started" for e in data))
        total["loop"] += int(
            sum(
                e["event"] == "guide.loaded"
                and e.get("skill") == "istack:diagnose-system"
                for e in data
            )
            > 1
        )
        total["interrupted"] += int(any(e["event"] == "run.interrupted" for e in data))
        if fb.get("resolved") in {"yes", "no"} and "cost_usd" in result(data):
            total["cost"] += result(data)["cost_usd"]
            total["cost_runs"] += 1
            total["cost_success"] += int(fb["resolved"] == "yes")
        aligned = False
        for event in data:
            if event["event"] == "intent.aligned":
                aligned = True
            if (
                event["event"] == "skill.started"
                and event.get("skill") in {"pstack:tdd", "pstack:poteto-mode"}
                and not aligned
            ):
                total["early"] += 1
                break
        names = {e["skill"] for e in data if "skill" in e}
        for name in names:
            events = [e for e in data if e.get("skill") == name]
            kinds = {e["event"] for e in events}
            b = by_skill[name]
            selected = {e["span_id"] for e in events if e["event"] == "skill.selected"}
            started = {e["span_id"] for e in events if e["event"] == "skill.started"}
            b["selected"] += bool(selected)
            b["unmatched"] += len(selected - started)
            b["guide"] += int("guide.loaded" in kinds)
            if started:
                b["started"] += 1
                for event, key in (
                    ("skill.completed", "completed"),
                    ("evidence.recorded", "evidence"),
                    ("decision.revised", "revised"),
                ):
                    b[key] += any(
                        e["event"] == event and e["span_id"] in started for e in events
                    )
            if "skill.failed" in kinds:
                b["failed"] += 1
    return total, by_skill


def insights(runs):
    adaptive(runs)
    c, skills = assess(runs)
    print(
        "Execuções",
        c["runs"],
        "· com feedback",
        c["feedback"],
        "· interrompidas",
        c["interrupted"],
    )
    for k, label in zip(
        QUESTIONS, ("Resolvido", "Decisão mudou", "Etapa dispensável", "Reutilizaria")
    ):
        print(label, f"{c[k]}/{c[k + '_known']}" if c[k + "_known"] else "sem resposta")
    print("Com revisão declarada", c["revised"], "· com delegação", c["delegated"])
    print(
        "Custo por resolução declarada em USD",
        round(c["cost"] / c["cost_success"], 6) if c["cost_success"] else "—",
        "· n",
        c["cost_runs"],
    )
    print(
        "Skill | selecionada | guia | iniciada | concluída | evidência | revisão | falha | seleções sem início vinculado"
    )
    for name, b in sorted(skills.items()):
        print(
            name,
            *(
                b[k]
                for k in (
                    "selected",
                    "guide",
                    "started",
                    "completed",
                    "evidence",
                    "revised",
                    "failed",
                    "unmatched",
                )
            ),
            sep=" | ",
        )
    print(
        "Cobertura parcial. Ausência de evento não comprova abandono. Feedback não demonstra causalidade."
    )
    if not runs:
        return
    if c["repeat"]:
        print(
            f"Investigue {c['repeat']} releituras em {c['reads']} leituras identificadas. Confira se o material mudou."
        )
    if c["early"]:
        print(
            "Execuções com TDD ou poteto-mode antes de alinhamento registrado",
            c["early"],
            "· confira se o pedido já era explícito.",
        )
    if c["loop"]:
        print("Confira o retorno ao diagnóstico em", c["loop"], "execuções.")
    if any(b["unmatched"] for b in skills.values()):
        print(
            "Revise seleções sem início vinculado, inclusive rotas por guia e recusas."
        )
    if any(b["started"] > b["evidence"] for b in skills.values()):
        print("Confira se faltou registrar evidência nas capacidades iniciadas.")
    if c["unnecessary"]:
        print(
            "Compare uma rota mais curta nos mesmos casos, mantendo o critério de aceite."
        )
    for label, subset in (
        ("com delegação observada", True),
        ("sem delegação observada", False),
    ):
        tokens = [
            result(r)["total_tokens"]
            for r in runs
            if "total_tokens" in result(r)
            and any(e["event"] == "agent.started" for e in r) == subset
        ]
        print("Tokens p50", label, percentile(tokens, 0.5), "· n", len(tokens))
    if c["resolved_known"] < 5:
        print(
            "Poucas respostas sobre resolução. Colete mais avaliações antes de alterar o roteamento."
        )


def compare(runs, ids):
    """A control and a candidate for each case, never replace a missing value by zero."""
    index = {r[0]["run_id"]: r for r in runs}
    if not ids or len(ids) % 2 or len(set(ids)) != len(ids) or set(ids) - set(index):
        raise ValueError("Forneça pares distintos e existentes")
    pairs = [(index[a], index[b]) for a, b in zip(ids[::2], ids[1::2])]
    print("Pares", len(pairs), "· diferenças B menos A")
    for name, fn in [
        ("ms", elapsed),
        ("tokens", lambda r: result(r).get("total_tokens")),
        ("USD", lambda r: result(r).get("cost_usd")),
        ("resolução", lambda r: {"yes": 1, "no": 0}.get(values(r).get("resolved"))),
    ]:
        observations = [(fn(a), fn(b)) for a, b in pairs]
        diff = [b - a for a, b in observations if a is not None and b is not None]
        print(
            name,
            "· pares válidos",
            len(diff),
            "· média",
            round(sum(diff) / len(diff), 6) if diff else "—",
        )
    print(
        "Confira equivalência de tarefa, modelo e critério de aceite antes de interpretar diferenças."
    )
