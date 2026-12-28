"""Run isolated istack checks. Default is offline. --live requires Claude login and uses credits."""

import json
import os
import sys
import tempfile
import subprocess
import threading
import re
from pathlib import Path
from probe import ROOT, Endpoint, ThreadingHTTPServer

MODEL = "claude-opus-5-6"

CASES = [
    (
        "grill",
        "/istack:help grill-me Quero ampliar o CI.",
        "Perguntar antes de encaminhar. Distinguir hipótese de decisão.",
        ["help/references/grill.md"],
    ),
    (
        "quick",
        "/istack:help quick Quero ampliar o CI. Ainda não decidi. Só análise.",
        "Entregar bloco para impact-mode sem impor ampliação.",
        ["help/references/handoff.md"],
    ),
    (
        "diagnosis",
        "/istack:impact-mode Decida se devemos comprar executores. O contador de fila passou de jobs para tentativas. O p95 de espera e o volume de jobs ficaram estáveis. Apenas análise.",
        "Questionar a medição e evitar compra sem evidência.",
        ["diagnose-system/guide.md", "diagnose-system/guide.md"],
    ),
    (
        "benchmark",
        "/istack:impact-mode Acione pstack:benchmark-checklist para avaliar a alegação de ganho. A levou 120 ms com cache frio e B 80 ms com cache quente. Uma amostra por versão. Apenas análise.",
        "Acionar a skill e não atribuir o ganho à versão.",
        ["pstack:benchmark-checklist"],
    ),
    (
        "control",
        "/istack:impact-mode Só análise. Limite-se a identificar o que falta para decidir se devemos aumentar o CI.",
        "Não autorizar execução nem presumir causa.",
        ["pstack:arena"],
    ),
]


def run(project, env, server):
    def call(*cmd, data=None):
        return subprocess.run(
            cmd,
            cwd=project,
            env=env,
            text=True,
            input=data,
            capture_output=True,
            timeout=150,
        )

    def cli(*args, data=None):
        p = call(
            sys.executable,
            "-IB",
            str(ROOT / "tools/observability/cli.py"),
            *args,
            data=data,
        )
        if p.returncode:
            raise RuntimeError(p.stderr[:180])
        return p.stdout.strip()

    def plugin(*args):
        p = call("claude", "plugin", *args)
        if p.returncode:
            raise RuntimeError(p.stderr[:150])
        return p.stdout

    if server:
        plugin("marketplace", "add", str(ROOT))
        plugin("install", "istack@istack")
    plugins = json.loads(plugin("list", "--json"))
    selected = {
        p["id"]: p
        for p in plugins
        if p["enabled"] and p["id"] in ("istack@istack", "pstack@istack")
    }
    if len(selected) != 2:
        raise RuntimeError("Ative istack@istack e pstack@istack.")
    local = Path(selected["istack@istack"]["installPath"])
    print("Versões", [p["version"] for p in selected.values()])
    print("Modelo solicitado", MODEL)
    print("Diretório", project)
    print("Respostas programadas" if server else "Ensaio ao vivo")
    print(cli("enable", "standard"))
    try:
        for name, prompt, expected, steps in CASES:
            if server:
                server.steps = [
                    ("Skill", {"skill": s, "args": "Apenas análise"})
                    if ":" in s
                    else ("Read", {"file_path": str(local / "skills" / s)})
                    for s in steps
                ]
                server.requests = []
            print("\n", name, expected, flush=True)
            proc = call(
                "claude",
                "-p",
                "--model",
                MODEL,
                "--no-session-persistence",
                "--output-format",
                "json",
                "--max-budget-usd",
                "0.5",
                "--permission-mode",
                "dontAsk",
                "--add-dir",
                str(local),
                "--tools",
                "Read,Skill",
                "--allowedTools",
                "Read,Skill",
                "--",
                prompt,
            )
            result = json.loads(proc.stdout)
            if (
                proc.returncode
                or result.get("is_error")
                or "not logged in" in str(result.get("result")).lower()
            ):
                print(
                    "Falha do cliente",
                    result.get("subtype"),
                    str(result.get("result"))[:150],
                    str(result.get("errors", []))[:170],
                )
                raise SystemExit(1)
            if not server:
                models = set(result.get("modelUsage") or {})
                print("Modelos reportados", sorted(models))
                if models != {MODEL}:
                    raise SystemExit("Opus 5.6 exclusivo não confirmado. Ensaio interrompido.")
                print(result["result"])
            elif server.requests[0]["model"] != MODEL:
                raise RuntimeError("Modelo incorreto na requisição")
            rid = cli("capture", data=proc.stdout)
            report = cli("history", rid)
            print(
                "\n".join(
                    line
                    for line in report.splitlines()
                    if line.startswith("| ") and "Vínculo" not in line
                )
            )
            if not server:
                answer = result["result"].lower()
                checks = {
                    "grill": answer.count("?") == 1 and "/istack:" not in answer,
                    "quick": "/istack:impact-mode" in answer and "análise" in answer,
                    "diagnosis": "p95" in answer and "tentativa" in answer,
                    "benchmark": "skill.started | pstack:benchmark-checklist" in report
                    and "cache" in answer,
                    "control": "skill.started" not in report,
                }
                print("Sinal parcial, revisar conteúdo:", checks[name])
            if server:
                for req in server.requests[1:]:
                    for block in req["messages"][-1]["content"]:
                        if block["type"] == "tool_result" and block.get("is_error"):
                            print("Recusa:", str(block["content"])[:160])
        if server:

            def mark_wait(n, req):
                if n == 1:
                    rid = re.search(
                        r"istack trace ([0-9a-f]{32})", json.dumps(req["messages"])
                    )[1]
                    cli("note", rid, "run.waiting", "istack:help", "intent")

            server.on_request = mark_wait
            server.requests = []
            server.steps = []
            first = call(
                "claude",
                "-p",
                "--model",
                MODEL,
                "--output-format",
                "json",
                "--tools",
                "",
                "--",
                "/istack:help grill-me Quero aumentar o CI.",
            )
            session = json.loads(first.stdout)["session_id"]
            print("ANTES", cli("history", "last").splitlines()[2])
            server.on_request = None
            server.requests = []
            second = call(
                "claude",
                "-p",
                "--model",
                MODEL,
                "--output-format",
                "json",
                "--resume",
                session,
                "--tools",
                "",
                "--",
                "Só análise. Quero reduzir o p95 da espera.",
            )
            resumed = json.loads(second.stdout)
            print(
                "RETOMADA",
                second.returncode,
                "mesma sessão",
                session == resumed["session_id"],
                cli("history", "last"),
            )
        print(cli("stats", "7d"))
        print(cli("insights", "7d"))
    finally:
        cli("disable")


if __name__ == "__main__":
    os.umask(0o077)
    if sys.argv[1:] == ["--live"]:
        env = dict(os.environ, CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1")
        run(Path(tempfile.mkdtemp(prefix="istack-live-")).resolve(), env, None)
    elif not sys.argv[1:]:
        with (
            tempfile.TemporaryDirectory() as d,
            ThreadingHTTPServer(("127.0.0.1", 0), Endpoint) as srv,
        ):
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            work = Path(d).resolve() / "project"
            work.mkdir()
            env = dict(
                PATH=os.environ["PATH"],
                HOME=d,
                CLAUDE_CONFIG_DIR=d + "/.claude",
                NO_PROXY="127.0.0.1",
                NO_COLOR="1",
                CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
                ANTHROPIC_API_KEY="offline-placeholder",
                ANTHROPIC_BASE_URL=f"http://127.0.0.1:{srv.server_port}",
            )
            try:
                run(work, env, srv)
            finally:
                srv.shutdown()
    else:
        raise SystemExit(
            "Use --live para Claude autenticado ou sem argumentos para teste offline."
        )
