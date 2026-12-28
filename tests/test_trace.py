from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

from tools.observability import cli as c


class TraceTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        env = patch.dict(os.environ, HOME=tmp.name)
        env.start()
        self.addCleanup(env.stop)
        self.base = c.directory(os.getcwd())

    def call(self, *args):
        out = io.StringIO()
        with redirect_stdout(out):
            c.main(list(args))
        return out.getvalue().strip()

    def hook(self, name, **fields):
        with redirect_stdout(io.StringIO()):
            c.hook(
                dict(
                    cwd=os.getcwd(),
                    session_id="private",
                    hook_event_name=name,
                    **fields,
                )
            )

    def begin(self):
        self.hook("UserPromptSubmit", prompt="/istack:impact-mode key=PRIVATE_TOKEN")
        return next(self.base.glob("runs/*"))

    def test_adaptive_summary_and_private_marker(self):
        self.call("enable")
        folder = self.begin()
        with self.assertRaises(ValueError):
            self.call("note", folder.name, "depth.selected", "istack:help", "risk")
        with patch.dict(os.environ, ISTACK_EVAL="1"):
            self.hook(
                "Stop",
                last_assistant_message="PRIVATE_TOKEN\nISTACK_EVAL direct resolved",
            )
        self.assertNotIn("PRIVATE_TOKEN", str(c.rows(folder)))
        self.assertIn("Resoluções diretas 1", self.call("insights", "7d"))

    def test_marker_disabled_by_default(self):
        self.call("enable")
        folder = self.begin()
        with patch.dict(os.environ, ISTACK_EVAL="0"):
            self.hook("Stop", last_assistant_message="ISTACK_EVAL direct resolved")
        self.assertNotIn("outcome.recorded", str(c.rows(folder)))

    def test_disabled_and_opt_out(self):
        self.hook("UserPromptSubmit", prompt="/istack:help")
        self.assertFalse(self.base.exists())
        self.call("enable")
        self.call("disable")
        self.hook("UserPromptSubmit", prompt="/istack:help")
        self.assertFalse((self.base / "runs").exists())

    def test_scope_and_privacy(self):
        self.call("enable")
        self.hook("UserPromptSubmit", prompt="ignore /istack:help")
        self.hook("UserPromptSubmit", prompt="/istack:stats")
        self.assertFalse((self.base / "runs").exists())
        folder = self.begin()
        self.hook(
            "PostToolUse", tool_name="Read", tool_input={"file_path": "/etc/hosts"}
        )
        self.hook(
            "PostToolUse",
            tool_name="Read",
            tool_input={"file_path": str(c.ROOT / "skills/help/references/grill.md")},
            tool_response="PRIVATE_TOKEN",
            tool_use_id="private",
        )
        self.hook("Stop", last_assistant_message="PRIVATE_TOKEN")
        self.assertEqual(
            [e["event"] for e in c.rows(folder)],
            ["run.started", "skill.requested", "guide.loaded", "turn.ended"],
        )
        for path in self.base.rglob("*"):
            if path.is_file():
                self.assertNotIn("PRIVATE_TOKEN", path.read_text())
        self.assertNotEqual(self.base, c.directory("/other"))

    def test_selected_is_not_started(self):
        self.call("enable")
        folder = self.begin()
        self.call("note", folder.name, "skill.selected", "pstack:how", "cause")
        self.hook(
            "PostToolUseFailure",
            tool_name="Skill",
            tool_input={"skill": "pstack:how"},
            tool_use_id="a",
        )
        data = c.rows(folder)
        self.assertEqual(data[-2]["source"], "reported")
        self.assertEqual(data[-1]["event"], "skill.failed")
        self.assertNotIn("skill.started", [r["event"] for r in data])
        self.assertIn("identificar a causa", self.call("history", "last"))
        self.assertIn("skill.failed", self.call("stats", "skill", "how"))

    def test_parallel_children_and_retries(self):
        self.call("enable", "detailed")
        folder = self.begin()
        self.hook("SubagentStart", agent_id="worker")
        for event in ("PreToolUse", "PostToolUse", "PostToolUse"):
            self.hook(
                event,
                agent_id="worker",
                tool_name="Skill",
                tool_input={"skill": "pstack:statechart"},
                tool_response={"success": True},
                tool_use_id="a",
            )
        self.hook("SubagentStop", agent_id="worker")
        data = c.rows(folder)
        self.assertEqual(len(data), 6)
        self.assertEqual(data[2]["span_id"], data[3]["parent_span_id"])
        self.assertEqual(data[3]["span_id"], data[4]["span_id"])
        self.assertEqual(data[-1]["event"], "agent.completed")

    def test_concurrent_processes(self):
        self.call("enable")
        rid = self.call("start", "istack:help")

        def write(i):
            subprocess.run(
                [
                    sys.executable,
                    "-IB",
                    str(Path(c.__file__)),
                    "note",
                    rid,
                    "decision.made",
                    "istack:help",
                    "defer",
                    "--key",
                    str(i % 8),
                ],
                check=True,
            )

        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(write, range(16)))
        data = c.rows(self.base / "runs" / rid)
        self.assertEqual(len(data), 9)
        self.assertEqual(len(set(e["event_id"] for e in data)), 9)
        self.assertEqual(c.report(data), self.call("history", rid) + "\n")

    def test_wait_and_resume(self):
        self.call("enable")
        folder = self.begin()
        self.call("note", folder.name, "run.waiting", "istack:impact-mode", "intent")
        self.hook("Stop")
        self.hook("UserPromptSubmit", prompt="sim")
        self.hook("PostCompact")
        self.hook("Stop")
        self.assertEqual(c.status(c.rows(folder)), "turn.ended")
        rid = self.call("resume", folder.name, "istack:verify-impact")
        self.assertIn(folder.name, self.call("history", rid))
        self.call("usage", rid, "200", "--key", "x")
        self.call("usage", rid, "200", "--key", "x")
        self.assertIn("Tokens declarados 200", self.call("stats", "30d"))

    def test_recovery_and_retention(self):
        self.call("enable")
        folder = self.begin()
        path = folder / "events.jsonl"
        with path.open("a") as f:
            f.write('{"event":')
        now = time.time()
        os.utime(path, (now, now - 90000))
        self.call("cleanup")
        self.assertEqual(c.status(c.rows(folder)), "run.interrupted")
        os.utime(path, (now, now - 31 * 86400))
        self.call("cleanup")
        self.assertFalse(folder.exists())

    def test_closed_vocabulary_and_schema(self):
        self.call("enable", "minimal")
        folder = self.begin()
        self.call("note", folder.name, "decision.made", "istack:impact-mode", "change")
        self.assertEqual(len(c.rows(folder)), 2)
        for args in [
            ("note", folder.name, "decision.made", "istack:help", "PRIVATE_TOKEN"),
            ("history", "../bad"),
            ("start", "evil"),
        ]:
            with self.assertRaises(ValueError):
                self.call(*args)
        fields = json.loads((c.ROOT / "schemas/event-v1.schema.json").read_text())[
            "properties"
        ]
        for key, values in [
            ("skill", c.SKILLS),
            ("reason", c.REASONS),
            ("event", c.EVENTS),
        ]:
            self.assertEqual(set(fields[key]["enum"]), set(values))

    def test_failed_hook_does_not_block_or_print_payload(self):
        self.call("enable")
        (self.base / "config.json").write_text("incomplete")
        for data in (
            "PRIVATE_TOKEN",
            json.dumps(dict(cwd=os.getcwd(), prompt="PRIVATE_TOKEN")),
        ):
            p = subprocess.run(
                [sys.executable, "-IB", str(Path(c.__file__)), "hook"],
                input=data,
                capture_output=True,
                text=True,
            )
            self.assertEqual((p.returncode, p.stdout, p.stderr), (0, "", ""))

    def test_synthetic_decisions(self):
        for name, why, outcome in [
            ("istack:diagnose-system", "measurement", "maintain"),
            ("istack:mathematical-modeling", "cost", "change"),
            ("istack:simulate", "alternatives", "defer"),
            ("pstack:statechart", "invariant", "refuted"),
        ]:
            with self.subTest(skill=name):
                self.call("enable")
                rid = self.call("start", "istack:impact-mode")
                self.call("note", rid, "skill.selected", name, why)
                self.call("note", rid, "decision.revised", name, outcome)
                self.call("note", rid, "run.completed", "istack:impact-mode", outcome)
                text = self.call("history", rid)
                self.assertIn(c.REASONS[why], text)
                self.assertIn(c.REASONS[outcome], text)
                self.assertIn("run.completed", text)
                self.assertNotIn("| skill.started |", text)

    def capture(self, **kw):
        result = dict(type="result", session_id="private", result="DO_NOT_SAVE", **kw)
        with patch("sys.stdin", io.StringIO(json.dumps(result))):
            return self.call("capture")

    def test_resume_usage_per_turn_and_replay(self):
        self.call("enable")
        folder = self.begin()
        self.hook("Stop")
        self.capture(usage={"input_tokens": 7}, total_cost_usd=0.1)
        self.call("disable")
        self.call("enable")
        with patch.dict(os.environ, ISTACK_RESUME_SESSION="private", ISTACK_EVAL="1"):
            self.hook("UserPromptSubmit", prompt="PRIVATE_TOKEN")
            self.hook(
                "Stop",
                last_assistant_message="ISTACK_EVAL light resolved decision native answer obtained",
            )
        for _ in range(2):
            self.capture(usage={"input_tokens": 9}, total_cost_usd=0.2)
        rows = c.rows(folder)
        usage = [r for r in rows if r["event"] == "usage.result"]
        self.assertEqual(len(usage), 2)
        self.assertNotEqual(usage[0]["turn_id"], usage[1]["turn_id"])
        self.assertEqual(c.metrics.result(rows)["input_tokens"], 16)
        self.assertAlmostEqual(c.metrics.result(rows)["cost_usd"], 0.3)
        self.assertNotIn("PRIVATE_TOKEN", str(rows))
        route = next(r for r in rows if r["event"] == "route.selected")
        self.assertEqual(route["turn_id"], usage[-1]["turn_id"])
        self.assertEqual(route["delivery_type"], "decision")

    def test_closed_route_codes(self):
        self.call("enable")
        folder = self.begin()
        with self.assertRaises(ValueError):
            self.call(
                "route",
                folder.name,
                "light",
                "blocked",
                "answer",
                "external",
                "PRIVATE",
                "pending",
            )
        self.assertNotIn("route.selected", str(c.rows(folder)))
        self.call(
            "route",
            folder.name,
            "light",
            "blocked",
            "verification",
            "external",
            "stop",
            "unavailable",
        )
        self.assertIn(
            "verification · external · stop · unavailable",
            self.call("history", folder.name),
        )

    def test_result_private_idempotent_ambiguous(self):
        self.call("enable")
        f = self.begin()
        self.hook("Stop")
        u = dict(
            input_tokens=21,
            output_tokens=4,
            cache_read_input_tokens=20,
            cache_creation_input_tokens=2,
        )
        for _ in range(2):
            self.assertEqual(self.capture(usage=u, total_cost_usd=0.05), f.name)
        data = c.rows(f)
        self.assertEqual(data[-1]["total_tokens"], 47)
        self.assertEqual(sum(r["event"] == "usage.result" for r in data), 1)
        self.assertNotIn("DO_NOT_SAVE", (f / "events.jsonl").read_text())
        self.begin()
        with self.assertRaises(ValueError):
            self.capture(usage=u)

    def test_partial_result_and_numeric_guard(self):
        self.call("enable")
        f = self.begin()
        for bad in [-1, True, "secret", float("inf")]:
            with self.assertRaises(ValueError):
                self.capture(usage={"input_tokens": bad})
        self.capture(usage={"input_tokens": 55})
        self.assertNotIn("total_tokens", c.metrics.result(c.rows(f)))
        self.assertIn("input_tokens 55", self.call("stats"))

    def test_feedback_replaces_vote_and_does_not_extend_work(self):
        self.call("enable")
        f = self.begin()
        self.hook("Stop")
        original = c.metrics.elapsed(c.rows(f))
        self.capture(usage={"input_tokens": 20}, total_cost_usd=1.25)
        self.call("feedback", "last", "no", "no", "yes", "no")
        self.call("feedback", f.name, "yes", "unknown", "no", "yes")
        self.assertEqual(c.metrics.elapsed(c.rows(f)), original)
        msg = self.call("insights", "7d")
        self.assertIn("Resolvido 1/1", msg)
        self.assertIn("Decisão mudou sem resposta", msg)
        self.assertIn("USD 1.25", msg)
        with self.assertRaises(ValueError):
            self.call("feedback", f.name, "yes", "no", "yes", "free-form")
        self.assertEqual(len(self.call("export", "7d").splitlines()), 2)

    def test_agent_samples_are_not_run_totals(self):
        self.call("enable")
        f = self.begin()
        self.hook("SubagentStart", agent_id="worker")
        self.hook(
            "PostToolUse",
            tool_name="Skill",
            tool_input={"skill": "pstack:how"},
            agent_id="worker",
            tool_response={"success": True},
            tool_use_id="load",
        )
        self.call(
            "note",
            f.name,
            "evidence.recorded",
            "pstack:how",
            "confirmed",
            "--span",
            c.digest("load"),
        )
        self.hook("SubagentStop", agent_id="worker")
        self.hook(
            "PostToolUse",
            tool_name="Agent",
            tool_response=dict(
                agentId="worker",
                totalDurationMs=120,
                totalTokens=1234,
                usage={"input_tokens": 50},
            ),
        )
        data = c.rows(f)
        self.assertEqual(c.metrics.spans(data)[c.digest("worker")]["duration"], 120)
        self.assertIn("    - pstack:how", c.report(data))
        self.assertEqual(c.metrics.assess([data])[1]["pstack:how"]["evidence"], 1)
        self.assertNotIn("1234", self.call("stats"))
        self.assertIn("total_tokens=1234", c.report(data))

    def test_window_context_repeats_and_percentiles(self):
        self.call("enable")
        f = self.begin()
        for pct in [11, 33, 18]:
            c.sample_context(
                dict(
                    cwd=os.getcwd(),
                    session_id="private",
                    context_window={"used_percentage": pct},
                )
            )
        for i in range(2):
            self.hook(
                "PostToolUse",
                tool_name="Read",
                tool_use_id=str(i),
                tool_input=dict(
                    file_path=str(c.ROOT / "skills/diagnose-system/guide.md")
                ),
            )
        self.assertEqual(c.metrics.repeats(c.rows(f)), (1, 2))
        self.assertIn("janela (%) 33", self.call("stats"))
        self.assertEqual(c.metrics.percentile(list(range(1, 101)), 0.95), 95)
        self.assertIn("Anterior 7 dias", self.call("stats", "7d"))
        self.assertIn("1 releituras", self.call("insights"))

    def test_queries_do_not_create_records(self):
        self.call("enable")
        for action in ["feedback", "insights", "history", "stats"]:
            self.hook("UserPromptSubmit", prompt="/istack:" + action)
        self.assertFalse((self.base / "runs").exists())
        self.assertIn("sem resposta", self.call("insights"))

    def test_paired_comparison_uses_matches_only(self):
        self.call("enable")
        ids = [self.call("start", "istack:impact-mode") for _ in range(4)]
        for rid, answer in zip(ids, ["no", "yes", "unknown", "yes"]):
            self.call("feedback", rid, answer, "unknown", "unknown", "unknown")
        output = self.call("compare", *ids)
        self.assertIn("resolução · pares válidos 1 · média 1.0", output)
        self.assertIn("tokens · pares válidos 0", output)
        with self.assertRaises(ValueError):
            self.call("compare", ids[0], ids[0])
