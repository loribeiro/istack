import tempfile, unittest, shutil
from pathlib import Path
from unittest.mock import patch
import paired as p
import review


class TestPaired(unittest.TestCase):
    def test_balance(self):
        self.assertEqual(len(set(p.schedule())), 30)
        self.assertEqual(len(list(p.schedule())), 30)

    def test_routes(self):
        self.assertIsNone(p.handoff("/istack:help entrar novamente"))
        self.assertIsNone(p.handoff("/istack:inventada teste"))
        self.assertIsNone(p.handoff("rode bash"))
        self.assertEqual(
            p.handoff("```text\n/istack:impact-mode testar\n```"),
            "/istack:impact-mode testar",
        )
        self.assertIsNone(p.next_turn("intent", "E", [dict(answer="feito")]))

    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base = root / "abc"
            base.mkdir()
            p.save(base / "plan.json", dict(cases={n: p.c.CASES[n] for n in p.CASES}))
            i = 0
            for n in p.CASES:
                for g in "ABC":
                    for r in (1, 2, 3):
                        i += 1
                        p.save(
                            base / f"run-{i}.json",
                            dict(
                                case=n,
                                rep=r,
                                group=g,
                                model=p.c.MODEL,
                                skill_results=[],
                                usd=0.02,
                                tokens=120,
                                ms=10,
                                answer="ok",
                            ),
                        )

            def fake(work, env, group, prompt, **kw):
                reply = "ok"
                if prompt.startswith("/istack:help"):
                    reply = "Qual objetivo?"
                if kw.get("resume"):
                    reply = "/istack:impact-mode verificar"
                return dict(
                    session="id",
                    model=p.c.MODEL,
                    trace="observed",
                    answer=reply,
                    skill_results=[],
                    usd=0.02,
                    tokens=110,
                    ms=100,
                )

            with patch.object(p.c, "execute", side_effect=fake) as client, patch.object(
                p.subprocess, "check_output", return_value="mock"
            ):
                with self.assertRaises(SystemExit):
                    p.live(root / "de", 0.51)
                self.assertEqual(client.call_count, 1)
                p.live(root / "de", 5)
                self.assertEqual(client.call_count, 60)
                p.live(root / "de", 5)
                self.assertEqual(client.call_count, 60)
                review.report(root)
                self.assertIn(
                    "|D|15|0.3|0.9|", (root / "review-75/report.md").read_text()
                )
                self.assertEqual(len(p.read(root / "review-75/scores.json")), 75)


if __name__ == "__main__":
    unittest.main()
