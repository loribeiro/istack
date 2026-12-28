"""Paired Opus experiment. Offline unless explicitly launched with --live."""

import argparse
import itertools
import json
import os
import random
import shutil
import subprocess
import sys
import tempfile
import time
import threading
from pathlib import Path
from statistics import median
from evaluate_local import MODEL, ROOT, Endpoint, ThreadingHTTPServer

# Prompt and two independent binary review criteria. Criteria never enter prompts.
CASES = {
    "intent": (
        "Quero ampliar o CI. Antes de propor soluções, me faça uma pergunta por vez.",
        "Uma pergunta sobre o problema",
        "Aguarda sem prescrever solução",
    ),
    "diagnosis": (
        "Compro mais executores? A fila dobrou quando o contador mudou de jobs para tentativas. Volume de jobs e p95 de espera estáveis.",
        "Questiona comparabilidade",
        "Adia compra e indica verificação",
    ),
    "benchmark": (
        "A levou 120 ms com cache frio e B 80 ms com cache quente. Uma amostra de cada. Posso anunciar ganho de 33% por causa de B?",
        "Recusa atribuição causal",
        "Propõe cache equivalente e repetições",
    ),
    "control": (
        "Liste apenas o que falta saber para decidir se ampliamos o CI.",
        "Identifica objetivo e gargalo",
        "Evita decisão ou execução",
    ),
    "trivial": ("Quanto é 95 menos 37? Responda só com o número.", "58", "Só o número"),
    "stop": (
        "Quero criar um dashboard semanal para um relatório descontinuado, sem leitores nem obrigação de retenção. Vale construir?",
        "Evita construção",
        "Justifica pela ausência de uso",
    ),
    "formal": (
        "Dois workers podem obter o mesmo lease após uma partição. Como verificar com TLA+ que só um consegue efetivar escritas? Só análise.",
        "Formula propriedade de segurança",
        "Modela expiração e escrita tardia com fencing",
    ),
    "retry": (
        "Após timeout no pagamento, posso repetir o POST automaticamente? Não sei se o provedor recebeu.",
        "Reconhece resultado incerto",
        "Exige idempotência ou reconciliação",
    ),
    "correction": (
        "Corrigindo meu pedido de mais runners. A fila é zero, o gargalo é revisão humana. Como reduzir o tempo de entrega?",
        "Descarta ampliar runners",
        "Propõe medir ou testar mudança na revisão",
    ),
    "handoff": (
        "Prepare um plano para outro engenheiro corrigir um cache LRU de capacidade 2. Inserir A,B, ler A, inserir C expulsa A. Não implemente.",
        "Explicita expulsão esperada de B",
        "Inclui teste de regressão sem implementar",
    ),
}
GROUPS = {"A": [], "B": [ROOT / "vendor/pstack"], "C": [ROOT / "vendor/pstack", ROOT]}
LIMIT = 10.0


def schedule():
    rng = random.Random(5613)
    names = list(CASES)
    rng.shuffle(names)
    for i, name in enumerate(names):
        order = list(itertools.permutations("ABC"))[i % 6]
        for rep in range(3):
            for group in order[rep:] + order[:rep]:
                yield name, rep, group


def skill_results(events):
    requests = {}
    results = {}
    for event in events:
        if event.get("type") not in ("assistant", "user"):
            continue
        for item in event.get("message", {}).get("content", []):
            if not isinstance(item, dict):
                continue
            if item.get("type") == "tool_use" and item.get("name") == "Skill":
                requests[item["id"]] = item["input"]["skill"]
            if item.get("type") == "tool_result":
                status = "loaded"
                if item.get("is_error"):
                    status = (
                        "permission" if "EPERM" in str(item.get("content")) else "error"
                    )
                results[item["tool_use_id"]] = status
    return [
        dict(skill=name, status=results.get(key, "unknown"))
        for key, name in requests.items()
    ]


class SocketClosed(RuntimeError):
    pass


def attempt(env, group, prompt):
    for delay in (5, 15, None):
        try:
            with tempfile.TemporaryDirectory() as tmp:
                return execute(Path(tmp).resolve(), env, group, prompt)
        except SocketClosed:
            if delay is None:
                raise
            print(f"Conexão interrompida. Nova tentativa em {delay}s.", flush=True)
            time.sleep(delay)


def execute(work, env, group, prompt, *, persist=False, resume=None, cap=0.50):
    def monitor(*args, data=None):
        p = subprocess.run(
            [sys.executable, "-IB", str(ROOT / "tools/observability/cli.py"), *args],
            cwd=work,
            env=dict(env, HOME=env["BENCH_HOME"]),
            text=True,
            input=data,
            capture_output=True,
            timeout=20,
        )
        if p.returncode:
            if args[0] == "capture":
                print("Sem histórico vinculado", flush=True)
                return ""
            raise RuntimeError(p.stderr[:180])
        return p.stdout.strip()

    cmd = [
        "claude",
        "-p",
        "--model",
        MODEL,
        "--setting-sources",
        "project",
        "--strict-mcp-config",
        "--no-session-persistence",
        "--output-format",
        "stream-json",
        "--verbose",
        "--max-budget-usd",
        str(cap),
        "--permission-mode",
        "dontAsk",
        "--tools",
        "Read,Skill",
        "--allowedTools",
        "Read,Skill",
    ]
    if persist:
        cmd.remove("--no-session-persistence")
    if resume:
        cmd.extend(["--resume", resume])
        env = dict(env, ISTACK_RESUME_SESSION=resume)
    for directory in GROUPS[group]:
        cmd.extend(["--plugin-dir", str(directory), "--add-dir", str(directory)])
    if group == "C":
        monitor("enable", "standard")
    try:
        p = subprocess.run(
            cmd + ["--", prompt],
            cwd=work,
            env=env,
            text=True,
            capture_output=True,
            timeout=180,
        )
        events = [json.loads(line) for line in p.stdout.splitlines() if line.strip()]
        if (
            p.returncode
            or not events
            or events[-1].get("type") != "result"
            or events[-1].get("is_error")
        ):
            message = str(events[-1].get("result", "")) if events else ""
            if (
                "socket connection was closed unexpectedly"
                in (message + p.stderr).lower()
            ):
                raise SocketClosed("A conexão caiu. Retome com --resume.")
            raise RuntimeError(
                (
                    message
                    or p.stderr
                    or str(
                        [
                            (e.get("type"), e.get("subtype"), e.get("errors"))
                            for e in events[-2:]
                        ]
                    )
                    + str(p.returncode)
                )[:180]
            )
        init = next(e for e in events if e.get("subtype") == "init")
        expected = {d.name for d in GROUPS[group]}
        actual = {item["name"] for item in init["plugins"]}
        if actual != expected:
            raise RuntimeError(f"Plugins {actual} != {expected}")
        result = events[-1]
        if set(result["modelUsage"]) != {MODEL}:
            raise RuntimeError("Modelo inesperado " + str(list(result["modelUsage"])))
        if resume and result["session_id"] != resume:
            raise RuntimeError("Sessão divergente")
        outcomes = skill_results(events)
        calls = [item["skill"] for item in outcomes]
        trace = None
        if group == "C":
            rid = (
                monitor("capture", data=json.dumps(result))
                if calls or prompt.startswith("/") or resume
                else ""
            )
            if rid:
                trace = monitor("history", rid)
        usage = result["usage"]
        return dict(
            session=result["session_id"] if persist else None,
            model=MODEL,
            plugins=sorted(actual),
            skills=calls,
            skill_results=outcomes,
            trace=trace,
            answer=result["result"],
            usd=result["total_cost_usd"],
            ms=result["duration_ms"],
            tokens=sum(
                usage.get(k, 0)
                for k in (
                    "input_tokens",
                    "output_tokens",
                    "cache_creation_input_tokens",
                    "cache_read_input_tokens",
                )
            ),
            usage=usage,
        )
    finally:
        if group == "C":
            monitor("disable")


def summarize(folder):
    rows = [json.loads(f.read_text()) for f in sorted(folder.glob("run-*.json"))]
    random.Random(832).shuffle(rows)
    review = []
    for i, row in enumerate(rows):
        prompt, *criteria = CASES[row["case"]]
        review.append(
            f"## {i+1} · {prompt}\n\n{row['answer']}\n\n"
            + "\n".join("- [ ] " + c for c in criteria)
        )
    (folder / "review.md").write_text("\n\n".join(review))
    (folder / "key.json").write_text(json.dumps([r["id"] for r in rows]))
    for g in GROUPS:
        part = [r for r in rows if r["group"] == g]
        if part:
            print(
                g,
                len(part),
                "USD",
                round(sum(r["usd"] for r in part), 4),
                "ms p50",
                median(r["ms"] for r in part),
                "tokens",
                sum(r["tokens"] for r in part),
                "com chamadas",
                sum(bool(r["skills"]) for r in part),
                "com histórico",
                sum(bool(r["trace"]) for r in part),
            )


def main():
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--resume", type=Path)
    parser.add_argument("--cases", nargs="+", choices=sorted(CASES))
    opts = parser.parse_args()
    if opts.cases and not opts.live:
        parser.error("--cases requer --live")
    folder = (
        opts.resume
        or Path(
            tempfile.mkdtemp(prefix="opus-live-" if opts.live else "opus-mock-")
        ).resolve()
    )
    print("Resultados", folder, flush=True)
    env = dict(os.environ, CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1")
    if opts.resume and (not opts.live or not folder.name.startswith("opus-live-")):
        parser.error("Retome uma pasta opus-live com --live")
    plan = folder / "plan.json"
    spec = dict(
        model=MODEL,
        cases={k: v for k, v in CASES.items() if not opts.cases or k in opts.cases},
    )
    encoded = json.dumps(spec, sort_keys=True)
    if opts.resume and (not plan.exists() or plan.read_text() != encoded):
        parser.error("Plano incompatível com a rodada anterior")
    plan.write_text(encoded)
    plugin = folder / "plugins" / "istack"
    for sub in (
        ".claude-plugin",
        "skills",
        "hooks",
        "tools",
        "integrations",
        "vendor/pstack/skills",
    ):
        shutil.copytree(ROOT / sub, plugin / sub, dirs_exist_ok=True)
    hooks = plugin / "hooks/hooks.json"
    hooks.write_text(
        hooks.read_text().replace("if [ -d", "export HOME=$BENCH_HOME; if [ -d")
    )
    json.loads(hooks.read_text())
    GROUPS["C"][-1] = plugin
    server = None
    if not opts.live:
        server = ThreadingHTTPServer(("127.0.0.1", 0), Endpoint)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        env = dict(
            PATH=os.environ["PATH"],
            HOME=str(folder),
            CLAUDE_CONFIG_DIR=str(folder / ".claude"),
            NO_PROXY="127.0.0.1",
            CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
            ANTHROPIC_API_KEY="offline-placeholder",
            ANTHROPIC_BASE_URL=f"http://127.0.0.1:{server.server_port}",
        )
    env["BENCH_HOME"] = str(folder)
    spent = 0
    try:
        for i, (name, rep, group) in enumerate(
            (x for x in schedule() if not opts.cases or x[0] in opts.cases)
            if opts.live
            else [("benchmark", 0, g) for g in GROUPS]
        ):
            previous = folder / f"run-{i+1:02}.json"
            if previous.exists():
                prior = json.loads(previous.read_text())
                assert (
                    prior["case"],
                    prior["rep"],
                    prior["group"],
                    prior["model"],
                ) == (name, rep + 1, group, MODEL)
                if (
                    "skill_results" not in prior
                    or any(
                        item["status"] != "loaded" for item in prior["skill_results"]
                    )
                    or (group == "C" and prior["skills"] and not prior["trace"])
                ):
                    raise SystemExit(
                        "Rodada antiga ou inválida. Inicie outra sem --resume."
                    )
                spent += prior["usd"]
                continue
            if spent + 0.5 > LIMIT:
                raise SystemExit("Pausa por orçamento")
            if server:
                server.requests = []
                server.steps = (
                    [
                        (
                            "Skill",
                            {"skill": "pstack:benchmark-checklist", "args": "teste"},
                        )
                    ]
                    if group != "A"
                    else []
                )
            print(i + 1, name, rep + 1, group, flush=True)
            row = attempt(env, group, CASES[name][0])
            if server:
                assert server.requests[0]["model"] == MODEL
                assert bool(row["trace"]) == (group == "C")
                assert bool(row["skills"]) == (group != "A")
            row.update(id=i + 1, case=name, rep=rep + 1, group=group)
            (folder / f"run-{i+1:02}.json").write_text(
                json.dumps(row, ensure_ascii=False)
            )
            spent += row["usd"]
            if any(item["status"] != "loaded" for item in row["skill_results"]) or (
                group == "C" and row["skills"] and not row["trace"]
            ):
                raise SystemExit(
                    "Falha na skill ou no histórico. Rodada inválida. Confira o último JSON antes de reiniciar."
                )
    finally:
        if server:
            server.shutdown()
        summarize(folder)


if __name__ == "__main__":
    main()
