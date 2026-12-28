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
