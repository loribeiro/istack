from pathlib import Path
import re
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from examples.exports import Plan, run, table
from tools import setup


class Exports(unittest.TestCase):
    def test_tiny_manual_case(self):
        x = run(Plan(render=1, publish=1), minutes=1, arrivals=2, repeats=1, deadline=2)
        self.assertEqual(x["delivered"], {(0, 0): 1, (0, 1): 3})
        self.assertEqual((x["open"], x["waiting"], x["on_time"]), (1, 2, 1))

    def test_accounting(self):
        x = run(Plan())
        self.assertEqual((x["attempts"], x["waiting"], x["published"], x["open"]),
                         (900, 180, 480, 120))
        self.assertEqual(x["on_time"], 377)
        self.assertEqual(x["p95"], 15)
        self.assertEqual(x["p95_published"], 12)

    def test_identical_effects_under_declared_conditions(self):
        a, b = run(Plan(render=24)), run(Plan(dedupe=True))
        self.assertEqual(a["delivered"], b["delivered"])
        self.assertEqual(a["attempts"] - b["attempts"], 300)
        self.assertEqual(b["ready"], 60)
        self.assertEqual(b["on_time"], 600)

    def test_sustained_demand(self):
        for plan in (Plan(render=24), Plan(dedupe=True)):
            long = run(plan, minutes=180)
            self.assertEqual(long["open"], 180)
            self.assertLess(long["on_time"], 1800)

    def test_invariants(self):
        for arrivals in (0, 2, 7):
            for repeats in range(arrivals + 1):
                for cap in (1, 4, 12):
                    x = run(Plan(render=cap, publish=3), minutes=5,
                            arrivals=arrivals, repeats=repeats)
                    self.assertEqual(x["rendered"], x["published"] + x["ready"])
                    self.assertEqual(x["open"] + x["published"], 5 * arrivals)
                    self.assertEqual(len(x["delivered"]), 5 * arrivals)
                    self.assertLessEqual(x["published"], 15)
                    self.assertEqual(x["attempts"], (arrivals + repeats) * 5)

    def test_invalid_settings(self):
        with self.assertRaises(ValueError):
            run(Plan(publish=0))
        with self.assertRaises(ValueError):
            run(Plan(), repeats=11)

    def test_documented_table(self):
        self.assertIn("\n".join(table()), (setup.ROOT / "examples/README.md").read_text())


class Project(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def test_install_twice_and_read_references(self):
        self.assertEqual(setup.install(self.root), 13)
        self.assertEqual(setup.install(self.root), 0)
        base = self.root / ".agents/skills"
        for file in base.glob("*/SKILL.md"):
            content = file.read_text()
            self.assertEqual(file.parent.name, content.splitlines()[1].removeprefix("name: "))
            for link in re.findall(r"\]\(([^)]+)\)", content):
                self.assertTrue((file.parent / link).is_file(), link)

    def test_collision_does_not_partially_install(self):
        target = self.root / ".agents/skills/verify-impact"
        target.mkdir(parents=True)
        with self.assertRaises(ValueError):
            setup.install(self.root)
        self.assertEqual(list(target.parent.iterdir()), [target])

    def test_refuse_symlinked_parent(self):
        (self.root / ".agents").symlink_to(self.root)
        with self.assertRaises(ValueError):
            setup.install(self.root)

    def test_pin_and_modified_copy(self):
        def git(*args):
            return subprocess.check_output(["git", "-C", str(self.root), *args], text=True).strip()
        git("init", "-q")
        for file in ("poteto-mode/SKILL.md", "poteto-mode/playbooks/investigation.md",
                     "benchmark-checklist/SKILL.md"):
            p = self.root / "skills" / file
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text("example")
        git("add", "skills")
        git("-c", "user.name=Sample", "-c", "user.email=test@example.org",
            "-c", "commit.gpgsign=false", "commit", "-qm", "fixture")
        with self.assertRaises(ValueError):
            setup.check_pstack(self.root)
        with patch.object(setup, "PIN", git("rev-parse", "HEAD")):
            self.assertEqual(setup.check_pstack(self.root), self.root.resolve())
            p.write_text("modified")
            with self.assertRaises(ValueError):
                setup.check_pstack(self.root)


if __name__ == "__main__":
    unittest.main()
