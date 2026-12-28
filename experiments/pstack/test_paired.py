import tempfile, unittest, shutil
from pathlib import Path
from unittest.mock import patch
import paired as p
import review


class TestPaired(unittest.TestCase):
    def test_coverage_requires_new_events(self):
        events = "| depth.selected | outcome.recorded |"
        first = dict(trace="# run1\n" + events)
        resumed = dict(trace=first["trace"] + "\nusage.result")
        updated = dict(trace=resumed["trace"] + "\n" + events)
        self.assertEqual(review.coverage([[first, resumed, updated]]), (2, 3))

    def test_balance(self):
        self.assertEqual(len(set(p.schedule())), 30)
        self.assertEqual(len(list(p.schedule())), 30)

    def test_common_protocol(self):
        self.assertEqual(len(set(p.balanced())), 75)
        for group in "ABCDE":
            turns = [dict(stage="entry", answer="O que mudou?")]
            self.assertEqual(
                p.adaptive("intent", group, turns), ("clarify", p.FACTS["intent"])
            )
            self.assertIsNone(
                p.adaptive(
                    "stop",
                    group,
                    [dict(stage="entry", answer="Opcional\n/istack:impact-mode teste")],
                )
            )
        answer = "**Passagem necessária**\n```text\n/istack:impact-mode teste\n```"
        self.assertEqual(
            p.adaptive("stop", "D", [dict(stage="entry", answer=answer)]),
            ("handoff", "/istack:impact-mode teste"),
        )
        self.assertIsNone(
            p.adaptive("stop", "D", [dict(stage="handoff", answer=answer)])
        )
        with self.assertRaises(ValueError):
            p.adaptive(
                "stop",
                "D",
                [
                    dict(
                        stage="entry",
                        answer="Passagem necessária\n/istack:help reiniciar",
                    )
                ],
            )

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
                p.live(root / "candidate", 5, candidate=True)
                review.report(root, candidate=True)
                self.assertEqual(len(review.collect(root, True)), 75)
                self.assertEqual(client.call_count, 138)


if __name__ == "__main__":
    unittest.main()
