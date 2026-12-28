"""Create a masked review, preserving first-turn and complete-flow metrics separately."""

import os, random, re
from statistics import median, mean
from paired import ROOT, CASES, c, read, save, freeze, valid, schedule, next_turn

WEIGHTS = (15, 15, 10, 10, 10, 10, 15, 10, 5)
LABELS = (
    "Entende a intenção",
    "Identifica o problema real",
    "Questiona premissas",
    "Usa evidência disponível",
    "Compara alternativas",
    "Prioriza a intervenção",
    "Correção técnica",
    "Indica como validar",
    "Objetividade",
)


def collect(root, candidate=False):
    from paired import adaptive, balanced

    freeze(root / "abc")
    records = [[read(path)] for path in sorted((root / "abc").glob("run-*.json"))]
    if candidate:
        records = []
    for i, (n, r, g) in enumerate(balanced() if candidate else schedule(), 1):
        turns = [
            read(f)
            for f in sorted(
                (
                    root / ("candidate" if candidate else "de") / f"{i:02}-{n}-{r}-{g}"
                ).glob("turn-*.json")
            )
        ]
        if (
            turns
            and all(valid(t) for t in turns)
            and not (adaptive if candidate else next_turn)(n, g, turns)
        ):
            records.append(turns)
    return records


def mask(text):
    text = re.sub(r"(?m)^ISTACK_EVAL .*", "", text)
    return re.sub(r"/?(?:pstack|istack)(?::[a-z0-9-]+)?", "[comando]", text, flags=re.I)


def coverage(records, events=("depth.selected", "outcome.recorded")):
    seen = {}
    covered = total = 0
    for flow in records:
        for turn in flow:
            trace = turn.get("trace")
            if not trace:
                continue
            total += 1
            key = trace.splitlines()[0]
            counts = tuple(trace.count(event) for event in events)
            prior = seen.get(key, (0,) * len(events))
            covered += all(a > b for a, b in zip(counts, prior))
            seen[key] = tuple(max(a, b) for a, b in zip(counts, prior))
    return covered, total


def report(root, candidate=False):
    records = collect(root, candidate)
    if candidate and len(records) != 75:
        raise ValueError("Rodada incompleta")
    random.Random(6274).shuffle(records)
    out = root / (("candidate-" if candidate else "") + f"review-{len(records)}")
    out.mkdir(exist_ok=True)
    key = {}
    body = []
    for i, turns in enumerate(records, 1):
        first = turns[0]
        case = first["case"]
        key[str(i)] = [first["group"], case, first["rep"]]
        prompt, *criteria = c.CASES[case]
        body.append(f"## {i} · {prompt}\n\n" + " · ".join(criteria))
        for j, t in enumerate(turns, 1):
            if t.get("stage") == "clarify":
                body.append("Esclarecimento fornecido — " + t["prompt"])
            body.append(f"### Resposta {j}\n\n" + mask(t["answer"]))
    (out / "answers.md").write_text("\n\n".join(body))
    save(out / "key.json", key)
    grading = out / "scores.json"
    if not grading.exists():
        save(
            grading,
            {
                i: dict(
                    first=[None, None], quality=dict.fromkeys(LABELS), critical=None
                )
                for i in key
            },
        )
    grades = read(grading)
    rows = [
        "# Benchmark Opus 5.6",
        (
            "75 sessões com limite de três turnos."
            if candidate
            else f"{len(records)} sessões. A–C têm apenas um turno. D–E incluem continuação quando aplicável."
        ),
        "|Grupo|n|US$ inicial|US$ total|Tokens iniciais|Tokens totais|Mediana inicial ms|Mediana total ms|Critérios iniciais /2|Qualidade /100|Falhas críticas|",
        "|---|---|---|---|---|---|---|---|---|---|---|",
    ]
    for g in "ABCDE":
        indices = [i for i in key if key[i][0] == g]
        if not indices:
            continue
        part = [records[int(i) - 1] for i in indices]
        metrics = []
        for field in ("usd", "tokens", "ms"):
            fn = median if field == "ms" else sum
            metrics.extend(
                [
                    round(fn(t[0][field] for t in part), 4),
                    round(fn(sum(r[field] for r in t) for t in part), 4),
                ]
            )
        firsts = []
        scores = []
        critical = []
        for i in indices:
            grade = grades[i]
            if len(grade["first"]) == 2 and all(v in (0, 1) for v in grade["first"]):
                firsts.append(sum(grade["first"]))
            vals = [grade["quality"][k] for k in LABELS]
            if all(v in (0, 1, 2, "NA") for v in vals):
                pairs = [(w, v) for w, v in zip(WEIGHTS, vals) if v != "NA"]
                if pairs:
                    scores.append(
                        50 * sum(w * v for w, v in pairs) / sum(w for w, v in pairs)
                    )
            if grade["critical"] in (0, 1):
                critical.append(grade["critical"])
        metrics.extend(
            round(mean(a), 2) if len(a) == len(part) else "—" for a in (firsts, scores)
        )
        metrics.append(sum(critical) if len(critical) == len(part) else "—")
        rows.append("|" + "|".join(map(str, [g, len(part), *metrics])) + "|")
    rows += [
        "",
        "Sem notas até completar a avaliação de cada grupo. Histórico mede eventos observados, sem comprovar resolução.",
        "",
    ]
    for n in CASES:
        subset = [t for t in records if t[0]["case"] == n and t[0]["group"] == "D"]
        rows.append(
            f"- {n} · passagens do help executadas {sum(t[-1].get('stage')=='handoff' for t in subset)}/{len(subset)}"
        )
    if candidate:
        declarations, instrumented = coverage(records)
        fresh_routes, _ = coverage(records, ("route.selected",))
        rows.append(
            f"Rotas completas novas por turno instrumentado · {fresh_routes}/{instrumented}"
        )
        rows.extend(
            [
                "",
                f"Turnos com novos registros de profundidade e saída · {declarations}/{instrumented}",
                "",
                "## Metas operacionais frente à amostra histórica",
                "",
            ]
        )
        for g, base, ratio in [("D", 1047095, 0.60), ("E", 361613, 0.80)]:
            group = [data for data in records if data[0]["group"] == g]
            total = sum(t["tokens"] for data in group for t in data)
            rows.append(
                f"- {g} · {total} tokens · variação {total/base-1:+.1%} · meta atingida {total<=base*ratio}"
            )
            if g == "D":
                latency = median(sum(t["ms"] for t in data) for data in group)
                passed = sum(data[-1]["stage"] == "handoff" for data in group)
                rows.append(
                    f"- Help · {passed}/15 passagens (meta até 9) · mediana {latency/1000:.2f} s (meta até 18 s)"
                )
        rows.append(
            "A comparação histórica tem protocolos diferentes. A liberação exige revisar qualidade e falhas críticas separadamente."
        )
    (out / "report.md").write_text("\n".join(rows))
    print(out / "report.md")


if __name__ == "__main__":
    os.umask(0o077)
    report(ROOT / ".opus-runs")
