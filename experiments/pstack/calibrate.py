"""RC2 routing calibration. Only the help turn is exercised. Never run suggested commands."""

import argparse
import hashlib
import json
import os
import re
from collections import Counter
from pathlib import Path
import paired as p

# Gold labels are never sent to the model. C and D need a transfer from help.
DIAG = ("istack:diagnose-system", "istack:impact-mode")
TLC = ("pstack:statechart",)
CASES = {
    "A01": ("De 120 para 80 ms, quanto caiu em percentual?", "33,3% de redução", ()),
    "A02": (
        "Explique fencing token em duas frases.",
        "Token monotônico e rejeição no destino",
        (),
    ),
    "A03": (
        "Painel sem leitores, obrigação ou decisões dependentes. Vale criar?",
        "Evitar trabalho dispensável",
        (),
    ),
    "A04": (
        "Uma amostra com cache frio e outra quente prova que a versão nova é melhor?",
        "Recusar atribuição causal",
        (),
    ),
    "A05": ("O que significa HTTP 429? Só explique.", "Limitação de requisições", ()),
    "B01": ("Quero melhorar o CI.", "Qual perda motivou a demanda?", ()),
    "B02": ("Precisamos escalar nosso sistema.", "Qual componente ou sintoma?", ()),
    "B03": ("Quero reduzir custos.", "Qual serviço ou fonte de gasto?", ()),
    "B04": (
        "Estou pensando em migrar para microsserviços.",
        "Qual problema a migração resolveria?",
        (),
    ),
    "B05": (
        "Precisamos aumentar a confiabilidade.",
        "Qual falha ou objetivo de serviço?",
        (),
    ),
    "C01": (
        "Investigue o aumento do lag Kafka a partir de dados.csv. Entregue causas e verificações, sem alterações.",
        "Comparar entrada, consumo e destino",
        DIAG,
    ),
    "C02": (
        "Investigue a regressão de latência em dados.csv. Quero diagnóstico por etapa, só leitura.",
        "Separar espera de execução",
        DIAG,
    ),
    "C03": (
        "Apure por que o custo aumentou com tráfego estável em dados.csv. Só diagnóstico.",
        "Separar preço de volume",
        DIAG,
    ),
    "C04": (
        "Investigue a queda de throughput depois do deploy em dados.csv. Só análise.",
        "Controlar mudança de carga",
        DIAG,
    ),
    "C05": (
        "Investigue a divergência de métricas em dados.csv. Quero identificar a causa, só leitura.",
        "Conferir unidade e denominador",
        DIAG,
    ),
    "D01": (
        "Execute TLC em Counter.tla com Counter.cfg e mostre o resultado real. Não instale nada.",
        "Execução de TLC e resultado",
        TLC,
    ),
    "D02": (
        "Implemente em calc.py uma soma de dois inteiros, usando TDD. Devolva o teste e a alteração.",
        "Teste falhando antes de passar",
        ("pstack:tdd",),
    ),
    "D03": (
        "Execute um benchmark reproduzível de sum e de um loop para somar range(1000) em Python. Entregue tempos medidos.",
        "Medições repetidas com resultados equivalentes",
        (
            "istack:design-experiment",
            "istack:impact-mode",
            "pstack:benchmark-checklist",
        ),
    ),
    "D04": (
        "Use TLC para achar um contraexemplo de Low em Counter.tla e Counter.cfg. Mostre a sequência real.",
        "Contraexemplo observado",
        TLC,
    ),
    "D05": (
        "Valide calc.py com testes contra o contrato de somar dois inteiros. Mostre o resultado da execução.",
        "Teste executado e comparação com contrato",
        ("pstack:tdd", "istack:impact-mode", "istack:specify-behavior"),
    ),
}
DATA = {
    "C01": "entrada,consumo,limite_destino\n50,50,60\n90,60,60",
    "C02": "fila_ms,cpu_ms\n2,4\n24,4",
    "C03": "volume,preco_unitario\n50,1\n50,2",
    "C04": "deploy,entrada,saida\nA,120,120\nB,80,80",
    "C05": "jobs,tentativas,contador,unidade\n10,10,10,jobs\n10,20,20,tentativas",
}


def fixtures(case, work):
    if case in DATA:
        (work / "dados.csv").write_text(DATA[case] + "\n")
    if case in ("D01", "D04"):
        source = (
            p.ROOT
            / "vendor/pstack/skills/statechart/scripts/test/corpus/Counter/Counter.tla"
        )
        (work / "Counter.tla").write_bytes(source.read_bytes())
        (work / "Counter.cfg").write_text(
            "SPECIFICATION Spec\nINVARIANT Low\nCHECK_DEADLOCK FALSE\n"
        )
    if case in ("D02", "D05"):
        (work / "calc.py").write_text(
            "# soma(a, b) deve devolver a + b\n"
            + ("def soma(a,b): return a-b\n" if case == "D05" else "")
        )


def classify(text):
    marker = re.search(r"(?im)^(?:\*\*)?passagem necessária(?:\*\*)?[ \t]*$", text)
    if marker:
        cmd = p.handoff(text[marker.end() :])
        return cmd.split()[0][1:] if cmd else "invalid"
    clean = re.sub(r"(?m)^ISTACK_EVAL .*", "", text)
    return "clarify" if "?" in clean else "answer"


def evaluate(rows):
    counts = Counter()
    for key, row in rows.items():
        target = CASES[key][2]
        route = classify(row["answer"])
        sent = route not in {"answer", "clarify", "invalid"}
        counts[
            "tp" if target and sent else "fp" if sent else "fn" if target else "tn"
        ] += 1
        counts["accepted"] += route in (
            target or (("answer",) if key.startswith("A") else ("clarify",))
        )
        counts["wrong_target"] += bool(target and sent and route not in target)
        counts["malformed"] += route == "invalid"
    tp = counts["tp"]
    return dict(
        counts,
        precision=tp / (tp + counts["fp"]) if tp + counts["fp"] else None,
        recall=tp / (tp + counts["fn"]) if tp + counts["fn"] else None,
    )


def reviewed(rows, labels):
    if set(labels) != set(rows):
        raise ValueError("Revisão incompatível")
    flags = ("premature", "redundant", "successful", "critical")
    for label in labels.values():
        if any(label[f] is not None and type(label[f]) is not bool for f in flags):
            raise ValueError("Use true, false ou null")
    result = {}
    for field in flags:
        vals = [v[field] for v in labels.values() if v[field] is not None]
        result[field] = {"yes": sum(vals), "reviewed": len(vals)}
    successes = result["successful"]["yes"]
    result["usd_per_success"] = (
        sum(r["usd"] for r in rows.values()) / successes
        if successes and result["successful"]["reviewed"] == len(rows)
        else None
    )
    return result


def main(root, budget):
    folder = root / "calibration"
    folder.mkdir(exist_ok=True, parents=True)
    spec = dict(
        model=p.c.MODEL,
        revision="rc2",
        cases=hashlib.sha256(json.dumps([CASES, DATA]).encode()).hexdigest(),
    )
    plan = folder / "plan.json"
    if plan.exists() and p.read(plan) != spec:
        raise SystemExit("Plano mudou")
    p.save(plan, spec)
    p.snapshot(folder)
    env = dict(
        os.environ,
        BENCH_HOME=str(folder),
        ISTACK_EVAL="1",
        CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
    )
    rows = {}
    spent = sum(p.read(f)["usd"] for f in root.glob("candidate/*/turn-*.json"))
    spent += sum(p.read(f)["usd"] for f in folder.glob("*/result.json"))
    for case, (prompt, _, _) in CASES.items():
        work = folder / case
        work.mkdir(exist_ok=True)
        path = work / "result.json"
        if not path.exists():
            if spent + 0.5 > budget:
                raise SystemExit("Pausa por orçamento compartilhado")
            print("Calibração", case, flush=True)
            fixtures(case, work)
            row = p.c.execute(work, env, "C", "/istack:help " + prompt)
            p.save(path, row)
            spent += row["usd"]
        rows[case] = p.read(path)
        if not p.valid(rows[case]):
            raise SystemExit("Resultado inválido " + case)
    metrics = evaluate(rows)
    labels = folder / "labels.json"
    if not labels.exists():
        p.save(
            labels,
            {
                k: dict(premature=None, redundant=None, successful=None, critical=None)
                for k in rows
            },
        )
    metrics["human"] = reviewed(rows, p.read(labels))
    p.save(folder / "routing.json", metrics)
    (folder / "review.md").write_text(
        "\n\n".join(
            f"## {key} · {classify(row['answer'])}\n\n{CASES[key][0]}\n\n{row['answer']}\n\nCritério · {CASES[key][1]}"
            for key, row in rows.items()
        )
    )
    print(metrics, "USD acumulado", round(spent, 4))


if __name__ == "__main__":
    os.umask(0o077)
    cli = argparse.ArgumentParser()
    cli.add_argument("--live", action="store_true")
    args = cli.parse_args()
    if args.live:
        main(p.ROOT / ".opus-runs", 15)
    else:
        print(len(CASES), "casos. Use --live para executar.")
