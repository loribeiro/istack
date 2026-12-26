import json
from pathlib import Path
import unittest

from evals.score import Option, PROFILES, expected, grade, worst_delay


class Capacity(unittest.TestCase):
    def test_optimum(self):
        self.assertEqual(expected(PROFILES["sul"]), (120, "gerar", 2))
        self.assertEqual(expected(PROFILES["norte"]), (40, "consolidar", 1))
        self.assertEqual(expected([(30, 0)]), (None, "nenhuma", None))
        self.assertEqual(expected([(10, 0)]), (0, "manter", 1))

    def test_average_alone_is_insufficient(self):
        self.assertIsNone(worst_delay([(36, 0), (0, 0), (0, 0)], Option(0)))

    def test_cycle_without_proof(self):
        with self.assertRaises(ValueError):
            worst_delay([(0, 0), (20, 0)], Option(0))

    def test_malformed(self):
        for raw in ("{}", "null", "texto", '{"sul": {}, "sul": {}}'):
            self.assertTrue(grade(raw))

    def test_reject_cheaper_infeasible_choice_and_wrong_types(self):
        source = Path(__file__).resolve().parents[1] / "evals/responses/a1.json"
        for field, value in (("opcao", "manter"), ("custo", 120.0),
                             ("pior_prazo", True), ("motivo", " "), ("motivo", "x " * 56)):
            obj = json.loads(source.read_text())
            obj["sul"][field] = value
            self.assertTrue(grade(json.dumps(obj)))

    def test_recorded_answers(self):
        files = Path(__file__).resolve().parents[1] / "evals/responses"
        self.assertEqual({p.stem for p in files.glob("*.json")},
                         {a + n for a in "abcd" for n in "12"})
        for file in files.glob("*.json"):
            with self.subTest(file=file.name):
                self.assertEqual(grade(file.read_text()), [])
