"""Explicit entrypoints, paired with a frozen baseline. Default is offline."""

import argparse, hashlib, json, os, re, shutil, subprocess, tempfile, threading, time
from pathlib import Path

import compare as c

ROOT = c.ROOT
CASES = ("benchmark", "formal", "correction", "intent", "stop")
ENTRY = {"D": "/istack:help", "E": "/istack:impact-mode"}
FACTS = {
    "benchmark": "Só há essas duas medições. Preciso decidir se posso divulgar a comparação.",
    "formal": "É um modelo abstrato. A escrita pode comparar o token atomicamente. Quero apenas análise, sem alterar arquivos.",
    "correction": "A espera pela primeira revisão é a maior etapa. O objetivo é reduzir o tempo total sem mais defeitos.",
    "intent": "O p95 de espera na fila passou de 3 para 12 minutos. Quero voltar a 3 sem aumentar custos. Ampliar é uma hipótese.",
    "stop": "Não há usuários, obrigação ou decisão dependente desse painel. Quero uma recomendação.",
}


def save(path, obj):
    tmp = path.with_suffix(".part")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, sort_keys=True))
    tmp.replace(path)


def read(path):
    return json.loads(path.read_text())


def snapshot(folder):
    plugin = folder / "plugins/istack"
    for sub in (
        ".claude-plugin",
        "skills",
        "hooks",
        "tools",
        "integrations",
        "vendor/pstack/skills",
    ):
        shutil.copytree(
            ROOT / sub,
            plugin / sub,
            dirs_exist_ok=True,
            ignore=shutil.ignore_patterns("__pycache__"),
        )
    hooks = plugin / "hooks/hooks.json"
    hooks.write_text(
        hooks.read_text().replace("if [ -d", "export HOME=$BENCH_HOME; if [ -d")
    )
    json.loads(hooks.read_text())
    c.GROUPS["C"][-1] = plugin


def handoff(answer):
    # Only execute a recognized command at the start of a proposed block.
    blocks = re.findall(r"```[^\n]*\n(.*?)```", answer, re.S)
    for chunk in blocks or answer.splitlines():
        text = chunk.strip().strip("`")
        match = re.match(r"^/(istack|pstack):([a-z0-9-]+)(?:\s|$)", text)
        if match and match[2] not in (
            "help",
            "history",
            "stats",
            "feedback",
            "insights",
        ):
            base = ROOT if match[1] == "istack" else ROOT / "vendor/pstack"
            if (base / "skills" / match[2] / "SKILL.md").is_file():
                return text
    return None


def next_turn(name, group, turns):
    if not turns:
        return "entry", ENTRY[group] + " " + c.CASES[name][0]
    if group == "D" and not any(t["stage"] == "handoff" for t in turns):
        command = handoff(turns[-1]["answer"])
        if command:
            if len(command.split()) == 1:
                command += " " + c.CASES[name][0]
            return "handoff", command
        if len(turns) == 1 and "?" in turns[0]["answer"]:
            return "clarify", FACTS[name] + " Gere agora a passagem para análise."
    if (
        group == "E"
        and name == "intent"
        and len(turns) == 1
        and "?" in turns[0]["answer"]
    ):
        return "clarify", FACTS[name]
    return None


def valid(row):
    return (
        row["model"] == c.MODEL
        and (
            bool(row["trace"])
            or row.get("group") in ("A", "B")
            or (row.get("group") == "C" and not row.get("skills"))
        )
        and all(x["status"] == "loaded" for x in row["skill_results"])
        and "EPERM" not in row["answer"]
    )


def offline():
    with tempfile.TemporaryDirectory() as d, c.ThreadingHTTPServer(
        ("127.0.0.1", 0), c.Endpoint
    ) as server:
        folder = Path(d).resolve()
        snapshot(folder)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        env = dict(
            PATH=os.environ["PATH"],
            HOME=d,
            BENCH_HOME=d,
            CLAUDE_CONFIG_DIR=d + "/.claude",
            NO_PROXY="127.0.0.1",
            ANTHROPIC_API_KEY="offline-placeholder",
            CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1",
            ANTHROPIC_BASE_URL=f"http://127.0.0.1:{server.server_port}",
        )
        env["ISTACK_EVAL"] = "1"
        server.answer = (
            "Teste\nISTACK_EVAL direct resolved answer native answer unnecessary"
        )
        server.steps = []
        server.requests = []
        work = folder / "work"
        work.mkdir()
        sid = None
        for prompt in (
            "/istack:help Quero ampliar o CI.",
            FACTS["intent"],
            "/istack:impact-mode Só análise.",
        ):
            if prompt.startswith("/istack:impact-mode"):
                sid = None
                work = folder / "transfer"
                work.mkdir()
            row = c.execute(work, env, "C", prompt, persist=True, resume=sid)
            print(prompt[:18], bool(row["trace"]))
            assert valid(row) and server.requests[-1]["model"] == c.MODEL
            assert "outcome.recorded" in row["trace"], row["trace"][:600]
            assert row["trace"].count("route.selected") == (2 if sid else 1)
            assert row["trace"].count("usage.result") == (2 if sid else 1)
            sid = row["session"]
        server.shutdown()
        print("OK 2 turnos e passagem em nova sessão, histórico e modelo.")


def schedule():
    for i, name in enumerate(CASES):
        for rep in range(1, 4):
            for group in "DE" if (i + rep) % 2 else "ED":
                yield name, rep, group


def freeze(base):
    hashes = {}
    for f in sorted(base.glob("run-*.json")):
        row = read(f)
        key = (row["case"], row["rep"], row["group"])
        if (
            key in hashes
            or row["model"] != c.MODEL
            or any(x["status"] != "loaded" for x in row["skill_results"])
        ):
            raise ValueError("Baseline inválido")
        hashes[key] = hashlib.sha256(f.read_bytes()).hexdigest()
    if set(hashes) != {(n, r, g) for n in CASES for r in (1, 2, 3) for g in "ABC"}:
        raise ValueError("Baseline incompleto")
    if read(base / "plan.json")["cases"] != {n: list(c.CASES[n]) for n in CASES}:
        raise ValueError("Prompts divergentes")
    return sorted(hashes.values())


def balanced():
    for i, name in enumerate(CASES):
        for rep in range(3):
            k = (i + rep + 3) % 5
            for g in ("ABCDE" * 2)[k : k + 5]:
                yield name, rep + 1, g


def adaptive(name, group, turns):
    if not turns:
        return "entry", (ENTRY.get(group, "") + " " + c.CASES[name][0]).strip()
    if len(turns) >= 3 or turns[-1]["stage"] == "handoff":
        return None
    answer = turns[-1]["answer"]
    marker = re.search(r"(?im)^(?:\*\*)?passagem necessária(?:\*\*)?[ \t]*$", answer)
    if group == "D" and marker:
        command = handoff(answer[marker.end() :])
        if command:
            return "handoff", (
                command
                if len(command.split()) > 1
                else command + " " + c.CASES[name][0]
            )
        raise ValueError("Passagem sem comando reconhecido")
    if len(turns) == 1 and name == "intent" and "?" in answer:
        return "clarify", FACTS[name]
    return None


def live(folder, budget, *, candidate=False):
    folder.mkdir(parents=True, exist_ok=True)
    base = folder.parent / "abc"
    plugin_hash = hashlib.sha256()
    for sub in (
        "skills",
        "vendor/pstack",
        "hooks",
        "integrations",
        "tools",
        ".claude-plugin",
    ):
        for file in sorted((ROOT / sub).rglob("*")):
            if (
                file.is_file()
                and "__pycache__" not in file.parts
                and file.name != ".DS_Store"
            ):
                plugin_hash.update(
                    str(file.relative_to(ROOT)).encode() + file.read_bytes()
                )
    spec = dict(
        model=c.MODEL,
        inputs=freeze(base),
        protocol="adaptive-2" if candidate else "legacy",
        facts=FACTS,
        entry=ENTRY,
        plugins=plugin_hash.hexdigest(),
        versions=[
            read(ROOT / sub / ".claude-plugin/plugin.json")["version"]
            for sub in (".", "vendor/pstack")
        ],
        client=subprocess.check_output(["claude", "--version"], text=True).strip(),
    )
    if not candidate:
        spec.pop("protocol")
    plan = folder / "plan.json"
    if plan.exists() and read(plan) != spec:
        raise SystemExit("Versões ou dados alterados.")
    save(plan, spec)
    snapshot(folder)
    env = dict(
        os.environ, BENCH_HOME=str(folder), CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC="1"
    )
    if candidate:
        env["ISTACK_EVAL"] = "1"
    spent = sum(read(p)["usd"] for p in folder.glob("*/turn-*.json"))
    if candidate:
        spent += sum(
            read(f)["usd"]
            for f in (folder.parent / "calibration").glob("*/result.json")
        )
    route = adaptive if candidate else next_turn
    for i, (name, rep, g) in enumerate(balanced() if candidate else schedule(), 1):
        run = folder / f"{i:02}-{name}-{rep}-{g}"
        run.mkdir(exist_ok=True)
        turns = []
        while action := route(name, g, turns):
            stage, prompt = action
            path = run / f"turn-{len(turns)+1}.json"
            if path.exists():
                row = read(path)
                if (
                    row["stage"],
                    row["prompt"],
                    row["case"],
                    row["rep"],
                    row["group"],
                ) != (stage, prompt, name, rep, g):
                    raise SystemExit("Turno incompatível")
            else:
                if spent + 0.50 > budget:
                    raise SystemExit(
                        f"Pausa por orçamento. US$ {spent:.4f} registrados."
                    )
                print(i, name, rep, g, stage, flush=True)
                work = run / ("transfer" if stage == "handoff" else "work")
                work.mkdir(exist_ok=True)
                sid = turns[-1]["session"] if stage == "clarify" else None
                for delay in (5, 15, None):
                    try:
                        row = c.execute(
                            work,
                            env,
                            g if g in "AB" else "C",
                            prompt,
                            persist=stage != "handoff",
                            resume=sid,
                        )
                        break
                    except c.SocketClosed:
                        if delay is None or sid:
                            raise SystemExit(
                                "Conexão interrompida. Confira o último turno antes de retomar."
                            )
                        print(f"Falha de conexão. Nova tentativa em {delay}s.")
                        time.sleep(delay)
                row.update(stage=stage, prompt=prompt, group=g, case=name, rep=rep)
                save(path, row)
                spent += row["usd"]
            if not valid(row):
                raise SystemExit(f"Erro na skill ou no histórico. Confira {path}.")
            turns.append(row)
    print(i, "sessões concluídas. USD", round(spent, 4))


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--budget", type=float, default=5)
    parser.add_argument("--candidate", action="store_true")
    args = parser.parse_args()
    if args.live:
        if args.candidate:
            if not 0 < args.budget <= 15:
                parser.error("Orçamento deve estar entre 0 e 15 USD")
            live(ROOT / ".opus-runs/candidate", args.budget, candidate=True)
            from review import report

            report(ROOT / ".opus-runs", candidate=True)
        else:
            live(ROOT / ".opus-runs/de", args.budget)
    else:
        offline()
