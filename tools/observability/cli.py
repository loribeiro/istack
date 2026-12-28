"""Local, opt-in istack traces. Never serialize raw hook payloads."""

import argparse
from collections import Counter
from contextlib import contextmanager
import datetime as dt
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import sys
import tempfile
import time
import uuid

if __package__:
    from . import metrics
else:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import metrics

ROOT = Path(__file__).resolve().parents[2]
VERSION = json.loads((ROOT / ".claude-plugin/plugin.json").read_text())["version"]
SKILLS = {
    prefix + ":" + p.parent.name
    for prefix, folder in (("istack", ROOT), ("pstack", ROOT / "vendor/pstack"))
    for p in (folder / "skills").glob("*/SKILL.md")
}
QUERIES = {"istack:history", "istack:stats", "istack:feedback", "istack:insights"}
REASONS = {
    "intent": "alinhar intenção",
    "cause": "identificar a causa",
    "scope": "delimitar escopo",
    "impact": "avaliar impacto",
    "risk": "avaliar risco",
    "alternatives": "comparar alternativas",
    "cost": "avaliar custo",
    "invariant": "verificar invariante",
    "counterexample": "buscar contraexemplo",
    "regression": "testar regressão",
    "implementation": "implementar mudança autorizada",
    "design": "avaliar desenho",
    "measurement": "validar medição",
    "evidence": "conferir evidência",
    "insufficient": "evidência insuficiente",
    "confirmed": "hipótese confirmada",
    "refuted": "hipótese refutada",
    "maintain": "manter situação atual",
    "change": "recomendar mudança",
    "defer": "adiar decisão",
    "passed": "verificação passou",
    "failed": "verificação falhou",
    "duplicate": "trabalho redundante",
    "unauthorized": "fora da autorização",
    "reuse": "reutilizar aprendizado",
    "delegation": "dividir trabalho autorizado",
}
DEPTH = {
    "direct": "direta",
    "light": "leve",
    "full": "completa",
    "specialized": "especializada",
}
OUTCOMES = {
    "resolved": "resolvido",
    "needs_clarification": "aguarda informação",
    "handoff_required": "passagem necessária",
    "handoff_optional": "passagem opcional",
    "blocked": "bloqueado",
    "stopped": "encerrado sem prosseguir",
}
ADAPTIVE = {
    "depth.selected": DEPTH,
    "depth.changed": DEPTH,
    "outcome.recorded": OUTCOMES,
    "clarification.requested": {"intent", "scope", "risk", "evidence"},
    "sufficiency.checked": {"confirmed", "insufficient"},
    "handoff.recommended": {"handoff_required", "handoff_optional"},
    "handoff.accepted": {
        "delegation",
        "implementation",
        "design",
        "measurement",
        "invariant",
        "evidence",
    },
    "handoff.skipped": {"duplicate", "cost", "unauthorized", "confirmed"},
    "work.avoided": {"duplicate", "cost", "maintain", "unauthorized"},
}
REASONS.update(DEPTH)
REASONS.update(OUTCOMES)
NOTES = set(ADAPTIVE) | {
    "intent.aligned",
    "skill.selected",
    "skill.skipped",
    "skill.completed",
    "skill.failed",
    "decision.made",
    "decision.revised",
    "evidence.recorded",
    "verification.completed",
    "handoff.created",
    "run.completed",
    "run.waiting",
}
EVENTS = NOTES | {
    "run.started",
    "route.selected",
    "run.interrupted",
    "turn.ended",
    "skill.requested",
    "skill.started",
    "guide.loaded",
    "agent.started",
    "agent.completed",
    "handoff.resumed",
    "context.compacted",
    "usage.recorded",
    "turn.resumed",
    "feedback.recorded",
    "agent.sample",
    "usage.result",
    "context.sample",
}
ID = re.compile(r"[0-9a-f]{32}")
MODES = {"minimal", "standard", "detailed"}


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()[:32]


def new_id():
    return uuid.uuid4().hex


def atomic(path, text):
    with tempfile.NamedTemporaryFile(
        dir=path.parent, mode="w", encoding="utf-8", delete=False
    ) as f:
        f.write(text)
    os.replace(f.name, path)


def read(path, default):
    return json.loads(path.read_text()) if path.exists() else default


def directory(cwd):
    return Path.home() / ".istack/projects" / digest(str(Path(cwd).resolve()))


@contextmanager
def locked(base):
    base.mkdir(mode=0o700, parents=True, exist_ok=True)
    with (base / "lock").open("a") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        yield


def rows(folder):
    result = []
    file = folder / "events.jsonl"
    if file.exists():
        for line in file.read_bytes().splitlines():
            try:
                row = json.loads(line)
                if (
                    row.get("schema_version") == 1
                    and row["event"] in EVENTS
                    and row.get("run_id") == folder.name
                    and isinstance(row.get("time_ms"), int)
                    and all(
                        isinstance(row.get(k), str)
                        for k in (
                            "timestamp",
                            "runtime",
                            "version",
                            "event_id",
                            "span_id",
                            "source",
                        )
                    )
                ):
                    result.append(row)
            except (ValueError, KeyError, AttributeError, TypeError):
                continue
    return result


def eval_hint():
    return (
        "Avaliação sem shell. Termine com uma linha ISTACK_EVAL seguida de seis códigos separados por espaços, na ordem: "
        + " ".join(
            "/".join(options)
            for options in (
                ("direct", "light", "full"),
                OUTCOMES,
                *metrics.ROUTE.values(),
            )
        )
    )


def route(t, skill, codes):
    if (
        len(codes) != 6
        or codes[0] not in ("direct", "light", "full")
        or codes[1] not in OUTCOMES
    ):
        raise ValueError("Rota inválida")
    fields = metrics.safe(dict(zip(metrics.ROUTE, codes[2:])))
    if t.level == "minimal":
        return
    t.emit("route.selected", "reported", skill, extra=fields)
    t.emit("depth.selected", "reported", skill, codes[0])
    t.emit("outcome.recorded", "reported", skill, codes[1])


def status(data):
    for e in reversed(data):
        if e["event"] == "turn.resumed":
            return "run.started"
        if e["event"] in {
            "run.completed",
            "run.interrupted",
            "run.waiting",
            "turn.ended",
        }:
            return e["event"]
    return "run.started"


def report(data):
    first = data[0]
    elapsed = metrics.elapsed(data)
    if elapsed is None:
        elapsed = "—"
    counts = Counter(e["event"] for e in data)
    lines = [
        f"# istack · {first['run_id']}",
        "",
        f"{first['timestamp']} · {first['runtime']} · v{first['version']} · {status(data)}",
        f"Intervalo registrado em ms · {elapsed}",
        "",
        f"{counts['skill.started']} carregamentos via Skill · {counts['guide.loaded']} leituras · "
        f"{counts['decision.revised']} decisões revistas · {counts['evidence.recorded']} evidências",
        "",
        "| ms | Evento | Capacidade | Origem | Motivo ou resultado | Vínculo |",
        "|---:|---|---|---|---|---|",
    ]
    for row in data:
        reason = REASONS.get(row.get("reason"), "—")
        if "tokens" in row:
            reason = f"{row['tokens']} tokens"
        if "related_run" in row:
            reason = row["related_run"]
        if row["event"] == "route.selected":
            reason = " · ".join(row.get(k, "—") for k in metrics.ROUTE)
        link = row["span_id"][:8]
        if "turn_id" in row:
            link += " / " + row["turn_id"][:8]
        if row.get("parent_span_id"):
            link = row["parent_span_id"][:8] + " → " + link
        lines.append(
            f"| {row['time_ms'] - first['time_ms']} | {row['event']} | "
            f"{row.get('skill', '—')} | {row['source']} | {reason} | {link} |"
        )
    lines += [
        "",
        "A seleção é declarada. skill.started confirma o carregamento via Skill. "
        "turn.ended indica o fim da resposta. A conclusão da tarefa exige evidência própria.",
        "Traços sem motivo declarado ficam em branco. O intervalo pode incluir espera humana.",
        "",
    ]
    return "\n".join(lines + metrics.tree(data))


class Trace:
    def __init__(self, base, rid, runtime="claude-code", level="standard"):
        if not ID.fullmatch(rid):
            raise ValueError("ID inválido")
        self.rid = rid
        self.folder = base / "runs" / rid
        self.data = rows(self.folder)
        self.runtime = runtime
        self.level = level

    def emit(
        self,
        event,
        source,
        skill=None,
        reason=None,
        span=None,
        parent=None,
        key=None,
        related=None,
        tokens=None,
        extra=None,
    ):
        if event not in EVENTS or source not in {"observed", "reported", "derived"}:
            raise ValueError("Evento inválido")
        if skill and skill not in SKILLS or reason and reason not in REASONS:
            raise ValueError("Use apenas nomes e códigos conhecidos")
        if event in ADAPTIVE and reason not in ADAPTIVE[event]:
            raise ValueError("Motivo incompatível")
        if self.level == "minimal" and event in NOTES - {
            "skill.completed",
            "skill.failed",
            "run.completed",
            "run.waiting",
        }:
            return
        if event == "skill.skipped" and self.level != "detailed":
            return
        now = dt.datetime.now(dt.timezone.utc)
        eid = digest(self.rid + event + key) if key else new_id()
        if any(e["event_id"] == eid for e in self.data):
            return
        row = dict(
            schema_version=1,
            event_id=eid,
            run_id=self.rid,
            event=event,
            timestamp=now.isoformat(),
            time_ms=int(now.timestamp() * 1000),
            runtime=self.runtime,
            version=VERSION,
            source=source,
            span_id=span or self.rid,
        )
        if extra:
            row.update(metrics.safe(extra))
        row["turn_id"] = (
            eid
            if event in {"run.started", "turn.resumed"}
            else self.data[-1].get("turn_id", self.rid) if self.data else self.rid
        )
        if parent and self.level != "minimal":
            row["parent_span_id"] = parent
        if skill:
            row["skill"] = skill
        if reason and self.level != "minimal":
            row["reason"] = reason
        if related:
            row["related_run"] = related
        if tokens is not None:
            if not 0 <= tokens <= 10**12:
                raise ValueError("Contagem inválida")
            row["tokens"] = tokens
        self.folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        path = self.folder / "events.jsonl"
        with path.open("a+b") as f:
            if f.tell():
                f.seek(-1, 2)
                if f.read(1) != b"\n":
                    f.write(b"\n")
            f.write((json.dumps(row) + "\n").encode())
        self.data.append(row)
        atomic(self.folder / "report.md", report(self.data))


def cleanup(base, days):
    now = time.time()
    for file in base.glob("runs/*/events.jsonl"):
        if not ID.fullmatch(file.parent.name) or file.parent.is_symlink():
            continue
        age = now - file.stat().st_mtime
        if age > days * 86400:
            shutil.rmtree(file.parent)
        elif age > 86400:
            t = Trace(base, file.parent.name)
            if t.data and status(t.data) in {"run.started", "run.waiting"}:
                t.emit("run.interrupted", "derived")
                os.utime(file, (now, now - age))
    for path in base.glob("sessions/*"):
        if now - path.stat().st_mtime > days * 86400:
            path.unlink()


def guide(path):
    p = Path(path).resolve()
    cache = (
        Path(os.environ.get("CLAUDE_CONFIG_DIR", Path.home() / ".claude"))
        / "plugins/cache/istack"
    )
    dep = json.loads((ROOT / "integrations/pstack/invocation-policy.json").read_text())[
        "version"
    ]
    for prefix, root in (
        ("istack", ROOT),
        ("pstack", ROOT / "vendor/pstack"),
        ("istack", (cache / "istack" / VERSION).resolve()),
        ("pstack", (cache / "pstack" / dep).resolve()),
    ):
        if p.is_relative_to(root / "skills"):
            parts = p.relative_to(root / "skills").parts
            if len(parts) >= 2 and p.suffix == ".md" and p.is_file():
                name = prefix + ":" + parts[0]
                if name in SKILLS - QUERIES:
                    return name
    return None


def hook(msg):
    base = directory(msg["cwd"])
    config = base / "config.json"
    if not config.is_file() or not read(config, {}).get("enabled"):
        return
    with locked(base):
        cfg = read(config, {})
        if not cfg.get("enabled"):
            return
        session = base / "sessions" / digest(msg["session_id"])
        event = msg["hook_event_name"]
        tool = msg.get("tool_name")
        args = msg.get("tool_input") or {}
        skill = args.get("skill", "").lstrip("/") if tool == "Skill" else None
        if event == "UserPromptSubmit":
            skill = (msg.get("prompt", "").split(maxsplit=1) or [""])[0]
            skill = skill[1:] if skill.startswith("/") else None
        if skill in QUERIES:
            if event == "UserPromptSubmit":
                session.unlink(missing_ok=True)
            return
        rid = read(session, "")
        if rid and not (base / "runs" / rid / "events.jsonl").is_file():
            rid = ""
        explicit = event == "UserPromptSubmit" and skill in SKILLS
        automatic = event == "PreToolUse" and tool == "Skill" and skill in SKILLS
        if (
            not rid
            and event == "UserPromptSubmit"
            and not explicit
            and os.environ.get("ISTACK_RESUME_SESSION") == msg["session_id"]
        ):
            matches = [
                data
                for path in base.glob("runs/*/events.jsonl")
                if (data := rows(path.parent))
                and data[0].get("session_key") == digest(msg["session_id"])
            ]
            if len(matches) == 1 and status(matches[0]) in {
                "turn.ended",
                "run.waiting",
            }:
                rid = matches[0][0]["run_id"]
                session.parent.mkdir(exist_ok=True)
                atomic(session, json.dumps(rid))
        if explicit and rid:
            prior = Trace(base, rid, level=cfg["level"])
            if status(prior.data) != "run.completed":
                prior.emit("run.interrupted", "derived")
        if explicit or (not rid and automatic):
            cleanup(base, cfg["retention_days"])
            rid = new_id()
            session.parent.mkdir(exist_ok=True)
            atomic(session, json.dumps(rid))
            t = Trace(base, rid, level=cfg["level"])
            t.emit(
                "run.started",
                "observed",
                skill,
                extra={"session_key": digest(msg["session_id"])},
            )
            if explicit:
                t.emit("skill.requested", "observed", skill)
            if cfg["level"] != "minimal":
                hint = (
                    f"istack trace {rid}. Para registrar justificativas e resultados, consulte "
                    f"{ROOT}/tools/observability/notes.md. Nunca registre texto livre."
                )
                if os.environ.get("ISTACK_EVAL") == "1":
                    hint = eval_hint()
                print(
                    json.dumps(
                        {
                            "hookSpecificOutput": {
                                "hookEventName": event,
                                "additionalContext": hint,
                            }
                        }
                    )
                )
        if not rid:
            return
        t = Trace(base, rid, level=cfg["level"])
        key = msg.get("tool_use_id")
        agent = digest(msg["agent_id"]) if msg.get("agent_id") else None
        span = digest(key) if key else new_id()
        if tool == "Skill" and skill in SKILLS:
            last = next(
                (
                    e
                    for e in reversed(t.data)
                    if e.get("skill") == skill
                    and e["event"]
                    in {
                        "skill.selected",
                        "skill.requested",
                        "skill.started",
                        "skill.failed",
                    }
                ),
                None,
            )
            if last and (
                last["event"] == "skill.selected"
                or (
                    last["event"] == "skill.requested"
                    and key
                    and last["event_id"] == digest(rid + "skill.requested" + key)
                )
            ):
                span = last["span_id"]
        if event == "UserPromptSubmit" and not explicit:
            t.emit("turn.resumed", "observed")
            if t.level != "minimal":
                print(
                    json.dumps(
                        {
                            "hookSpecificOutput": {
                                "hookEventName": event,
                                "additionalContext": (
                                    eval_hint()
                                    if os.environ.get("ISTACK_EVAL") == "1"
                                    else f"istack trace {rid}. Continue o mesmo registro."
                                ),
                            }
                        }
                    )
                )
        elif event in {"Stop", "SessionEnd"}:
            if msg.get("agent_id"):
                return
            if status(t.data) not in {"run.completed", "run.interrupted", "turn.ended"}:
                if (
                    event == "Stop"
                    and os.environ.get("ISTACK_EVAL") == "1"
                    and t.level != "minimal"
                ):
                    lines = (
                        (msg.get("last_assistant_message") or "").strip().splitlines()
                    )
                    parts = lines[-1].split() if lines else []
                    if len(parts) == 7 and parts[0] == "ISTACK_EVAL":
                        try:
                            route(t, t.data[0]["skill"], parts[1:])
                        except ValueError:
                            pass
                    elif (
                        len(parts) == 3
                        and parts[0] == "ISTACK_EVAL"
                        and parts[1] in DEPTH
                        and parts[2] in OUTCOMES
                    ):
                        origin = t.data[0]["skill"]
                        t.emit("depth.selected", "reported", origin, parts[1])
                        t.emit("outcome.recorded", "reported", origin, parts[2])
                if event == "SessionEnd":
                    t.emit("run.interrupted", "observed")
                elif (
                    next(
                        (
                            e["event"]
                            for e in reversed(t.data)
                            if e["event"] in {"run.waiting", "turn.resumed"}
                        ),
                        None,
                    )
                    != "run.waiting"
                ):
                    t.emit("turn.ended", "observed")
            if event == "SessionEnd" or status(t.data) != "run.waiting":
                session.unlink(missing_ok=True)
        elif tool in {"Agent", "Task"} and event == "PostToolUse":
            reply = msg.get("tool_response") or {}
            child = reply.get("agentId")
            if child and reply.get("status") != "async_launched":
                fields = metrics.usage(reply)
                if "totalDurationMs" in reply:
                    fields["duration_ms"] = reply["totalDurationMs"]
                if "totalTokens" in reply:
                    fields["total_tokens"] = reply["totalTokens"]
                if fields:
                    t.emit(
                        "agent.sample",
                        "observed",
                        span=digest(child),
                        parent=agent or rid,
                        key=key,
                        extra=fields,
                    )
        elif event in {"SubagentStart", "SubagentStop"} and agent:
            t.emit(
                "agent.started" if event == "SubagentStart" else "agent.completed",
                "observed",
                span=agent,
                parent=rid,
                key=agent,
            )
        elif event == "PostCompact":
            t.emit("context.compacted", "observed")
        elif tool == "Skill" and skill in SKILLS:
            if event == "PreToolUse":
                kind = "skill.requested"
            elif (
                event == "PostToolUse"
                and (msg.get("tool_response") or {}).get("success") is True
            ):
                kind = "skill.started"
            else:
                kind = "skill.failed" if event == "PostToolUseFailure" else None
            if kind:
                t.emit(kind, "observed", skill, span=span, parent=agent or rid, key=key)
        elif tool == "Read" and event == "PostToolUse":
            name = guide(args.get("file_path", ""))
            if name:
                t.emit(
                    "guide.loaded",
                    "observed",
                    extra={"resource": digest(str(Path(args["file_path"]).resolve()))},
                    skill=name,
                    span=span,
                    parent=agent or rid,
                    key=key,
                )


def sample_context(msg):
    base = directory(msg["cwd"])
    cfg = read(base / "config.json", {})
    if not cfg.get("enabled"):
        return
    with locked(base):
        if not read(base / "config.json", {}).get("enabled"):
            return
        rid = read(base / "sessions" / digest(msg["session_id"]), "")
        pct = msg["context_window"].get("used_percentage")
        if rid and pct is not None:
            t = Trace(base, rid, level=cfg["level"])
            if t.data and pct > max(
                (r.get("context_pct", -1) for r in t.data), default=-1
            ):
                t.emit("context.sample", "observed", extra={"context_pct": pct})


def main(argv):
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "action",
        choices=[
            "enable",
            "disable",
            "status",
            "start",
            "note",
            "route",
            "resume",
            "history",
            "stats",
            "usage",
            "cleanup",
            "capture",
            "feedback",
            "export",
            "compare",
            "insights",
        ],
    )
    parser.add_argument("args", nargs="*")
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--runtime", choices=["codex", "claude-code"], default="codex")
    parser.add_argument("--key")
    parser.add_argument("--span")
    opts = parser.parse_args(argv)
    action, args = opts.action, opts.args
    base = directory(os.getcwd())
    config = base / "config.json"
    if action != "enable" and not config.exists():
        print("Observabilidade desativada neste diretório.")
        return
    with locked(base):
        cfg = read(config, {})
        if action == "enable":
            level = args[0] if args else "standard"
            if level not in MODES or not 1 <= opts.days <= 3650:
                raise ValueError("Nível ou retenção inválidos")
            cfg = dict(enabled=True, level=level, retention_days=opts.days)
            atomic(config, json.dumps(cfg))
        if action == "disable":
            cfg["enabled"] = False
            atomic(config, json.dumps(cfg))
            for f in base.glob("sessions/*"):
                f.unlink()
        if (
            cfg.get("enabled") and action not in {"note", "usage"}
        ) or action == "cleanup":
            cleanup(base, cfg["retention_days"])
        if action in {"enable", "disable", "status", "cleanup"}:
            print(json.dumps(cfg))
            return
        if action in {
            "history",
            "stats",
            "feedback",
            "export",
            "compare",
            "insights",
            "capture",
        }:
            runs = [rows(f.parent) for f in base.glob("runs/*/events.jsonl")]
            runs = sorted(
                filter(bool, runs), key=lambda r: r[0]["time_ms"], reverse=True
            )
            if action == "compare":
                metrics.compare(runs, args)
                return
            if action in {"feedback", "capture"}:
                if not cfg.get("enabled"):
                    raise ValueError("Registro desativado")
                if action == "capture":
                    obj = json.load(sys.stdin)
                    if (
                        not isinstance(obj, dict)
                        or obj.get("type") != "result"
                        or not isinstance(obj.get("session_id"), str)
                        or not obj["session_id"]
                    ):
                        raise ValueError("Resultado ausente")
                    matches = [
                        r
                        for r in runs
                        if r[0].get("session_key") == digest(obj["session_id"])
                    ]
                    if len(matches) != 1:
                        raise ValueError("Sessão ambígua")
                    data = matches[0]
                    fields = metrics.usage(obj)
                    if "total_cost_usd" in obj:
                        fields["cost_usd"] = obj["total_cost_usd"]
                    if not fields:
                        raise ValueError("Sem consumo")
                    Trace(base, data[0]["run_id"], level=cfg["level"]).emit(
                        "usage.result",
                        "observed",
                        key=data[-1].get("turn_id", "result"),
                        extra=fields,
                    )
                else:
                    if len(args) != 5 or not runs:
                        raise ValueError("Faltam respostas")
                    data = runs[0] if args[0] == "last" else Trace(base, args[0]).data
                    if not data:
                        raise ValueError("Sem execução")
                    fields = dict(zip(metrics.QUESTIONS, args[1:]))
                    Trace(
                        base, data[0]["run_id"], data[0]["runtime"], cfg["level"]
                    ).emit("feedback.recorded", "reported", extra=fields)
                print(data[0]["run_id"])
                return
            if action == "history":
                if not args:
                    for data in runs[:20]:
                        start = data[0]
                        print(
                            start["timestamp"],
                            start["run_id"],
                            start.get("skill", "—"),
                            status(data),
                        )
                elif runs:
                    data = runs[0] if args[0] == "last" else Trace(base, args[0]).data
                    if not data:
                        raise ValueError("Execução ausente")
                    print(report(data))
                if not runs:
                    print("Sem execuções.")
                return
            target = None
            if args and args[0] == "skill" and action == "stats":
                target = args[1]
                if ":" not in target:
                    target = next((s for s in SKILLS if s.endswith(":" + target)), "")
                if target not in SKILLS:
                    raise ValueError("Skill desconhecida")
            elif args:
                opts.days = int(args[0].removesuffix("d"))
            if not 1 <= opts.days <= 3650:
                raise ValueError("Período inválido")
            now = time.time() * 1000
            period = opts.days * 86400000

            def window(index):
                return [
                    r
                    for r in runs
                    if now - (index + 1) * period
                    <= r[0]["time_ms"]
                    < now - index * period
                    and (not target or any(e.get("skill") == target for e in r))
                ]

            if action == "stats" and opts.days * 2 > cfg["retention_days"]:
                print("A retenção configurada pode cortar a janela anterior.")
            if action == "export":
                metrics.export(window(0))
            elif action == "insights":
                metrics.insights(window(0))
            else:
                for i in (0, 1):
                    print(("Atual", "Anterior")[i], opts.days, "dias")
                    metrics.summary(window(i), target)
            return
        if not cfg.get("enabled"):
            return
        if action in {"start", "resume"}:
            previous = None
            if action == "resume":
                previous = Trace(base, args[0], opts.runtime, cfg["level"])
                if not previous.data:
                    raise ValueError("Execução ausente")
            name = args[-1]
            if name not in SKILLS - QUERIES:
                raise ValueError("Skill inválida")
            t = Trace(base, new_id(), opts.runtime, cfg["level"])
            t.emit("run.started", "reported", name)
            if previous:
                previous.runtime = previous.data[0]["runtime"]
                previous.emit("handoff.created", "reported", related=t.rid)
                t.emit("handoff.resumed", "reported", related=previous.rid)
            print(t.rid)
            return
        t = Trace(base, args[0], level=cfg["level"])
        if not t.data:
            raise ValueError("Execução ausente")
        t.runtime = t.data[0]["runtime"]
        key = digest(opts.key) if opts.key else None
        if action == "route":
            route(t, t.data[0]["skill"], args[1:])
        elif action == "usage":
            if not key:
                raise ValueError("Use --key para identificar a medição incremental")
            t.emit("usage.recorded", "reported", tokens=int(args[1]), key=key)
        else:
            if args[1] not in NOTES or len(args) != 4 or not args[2] or not args[3]:
                raise ValueError("Use note ID EVENTO SKILL MOTIVO")
            span = None
            if opts.span:
                if args[1] == "skill.selected" or not any(
                    e["span_id"] == opts.span and e.get("skill") == args[2]
                    for e in t.data
                ):
                    raise ValueError("Vínculo incompatível")
                span = opts.span
            elif args[1] == "skill.selected":
                span = new_id()
            elif args[1] in {
                "skill.completed",
                "skill.failed",
                "decision.revised",
                "evidence.recorded",
                "verification.completed",
            }:
                span = next(
                    (
                        e["span_id"]
                        for e in reversed(t.data)
                        if e.get("skill") == args[2]
                        and e["event"]
                        in {"skill.started", "skill.selected", "guide.loaded"}
                    ),
                    None,
                )
            t.emit(
                args[1],
                "reported",
                args[2],
                args[3],
                key=key,
                span=span,
                parent=t.rid if span and span != t.rid else None,
            )


if __name__ == "__main__":
    os.umask(0o077)
    if sys.argv[1:] in (["hook"], ["context"]):
        try:
            (hook if sys.argv[1] == "hook" else sample_context)(json.load(sys.stdin))
        except Exception:
            # Fail open. Raw payloads and exception messages must never reach logs.
            pass
    else:
        try:
            main(sys.argv[1:])
        except (OSError, ValueError, KeyError, IndexError, TypeError):
            sys.exit(
                "Operação indisponível. Confira argumentos, acesso e configuração."
            )
