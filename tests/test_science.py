"""Contrasts with independent calculations and boundary cases for both helpers."""
from fractions import Fraction
import importlib.util
import json
from pathlib import Path
from random import Random
import re
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]


def helper(skill, name):
    file = ROOT / "skills" / skill / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, file)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


window = helper("mathematical-modeling", "window")
bounds = helper("design-experiment", "bounds")


class Selection(unittest.TestCase):
    def test_case_and_boundary(self):
        items = [("A", 6, 13), ("B", 5, 10), ("C", 5, 10), ("D", 4, 6)]
        self.assertEqual(window.solve(11, 1, items), {
            "value": 20, "optimal_count": 1, "plans": [{"items": ["B", "C"], "slack": 0}]
        })
        result = window.solve(11, 2, items)
        self.assertEqual(result["value"], 16)
        self.assertEqual(result["optimal_count"], 2)
        self.assertEqual([p["items"] for p in result["plans"]], [["B", "D"], ["C", "D"]])

    def test_no_cleanup_if_idle(self):
        self.assertEqual(window.solve(3, 4, [("X", 1, 5)])["plans"], [{"items": [], "slack": 3}])
        self.assertEqual(window.solve(1, 0, [("X", 1, -1)])["value"], 0)

    def test_ties_are_counted_even_if_not_printed(self):
        result = window.solve(4, 0, [(s, 1, 0) for s in "abcd"])
        self.assertEqual(result["optimal_count"], 16)
        self.assertEqual(len(result["plans"]), 5)

    def test_invalid_inputs(self):
        for items in ([("a", 1, 3), ("a", 1, 2)], [("", 1, 0)], [("a", 0, 1)],
                      [("a", 1, True)], [(str(i), 1, 1) for i in range(19)]):
            with self.subTest(items=items), self.assertRaises(ValueError):
                window.solve(5, 1, items)
        with self.assertRaises(ValueError):
            window.solve(5, -1, [])

    def test_against_dynamic_programming(self):
        rng = Random(873)
        for _ in range(100):
            budget, cleanup = rng.randrange(20), rng.randrange(6)
            items = [(str(i), rng.randint(1, 8), rng.randint(-3, 15))
                     for i in range(rng.randrange(10))]
            available = max(0, budget - cleanup)
            values = [0] * (available + 1)
            for _, duration, value in items:
                for i in range(available, duration - 1, -1):
                    values[i] = max(values[i], values[i - duration] + value)
            self.assertEqual(window.solve(budget, cleanup, items)["value"], values[-1])


class MissingData(unittest.TestCase):
    def test_missing_telemetry(self):
        result = bounds.bounds((1000, 70, 10), (1000, 15, 40), 2)
        self.assertEqual(result["improvement_pp"], [1.5, 6.5])
        self.assertEqual(result["descriptive_status"], "inconclusivo")

    def test_equality_and_just_below(self):
        status = lambda x: bounds.bounds((10, 2, 0), (20, 3, 0), x)["descriptive_status"]
        self.assertTrue(status("5").startswith("atingido"))
        self.assertTrue(status("5.000000000000001").startswith("abaixo"))

    def test_all_completions(self):
        for a, b in [((7, 2, 1), (8, 4, 3)), ((11, 0, 11), (4, 0, 4)), ((9, 0, 0), (7, 7, 0))]:
            possibilities = [100 * (Fraction(a[1]+i, a[0]) - Fraction(b[1]+j, b[0]))
                             for i in range(a[2]+1) for j in range(b[2]+1)]
            self.assertEqual(bounds.bounds(a, b, 0)["improvement_pp"],
                             [float(min(possibilities)), float(max(possibilities))])

    def test_invalid_denominators_and_categories(self):
        for bad in [(0, 0, 0), (9, 8, 2), (3, -1, 1), (False, 0, 0)]:
            with self.assertRaises(ValueError):
                bounds.rate(*bad)
        for bad in ("nan", -1, 101):
            with self.assertRaises(ValueError):
                bounds.bounds((1, 0, 0), (1, 0, 0), bad)


class UserFacingInstructions(unittest.TestCase):
    def test_paths(self):
        for file in ROOT.glob("skills/**/*.md"):
            for link in re.findall(r"\]\(([^)]+)\)", file.read_text()):
                if "://" not in link:
                    self.assertTrue((file.parent / link).is_file(), (file, link))

    def test_documented_runs(self):
        def call(module, *args):
            result = subprocess.check_output([sys.executable, module.__file__, *args], text=True)
            return json.loads(result)
        for cleanup, expected in [("1", 14), ("2", 9)]:
            value = call(window, "9", cleanup, "build=5,9", "lint=4,7", "docs=4,7")
            self.assertEqual(value["value"], expected)
        result = call(bounds, "--baseline", "200", "20", "4", "--candidate",
                      "200", "12", "6", "--minimum-pp", "3")
        self.assertEqual(result["improvement_pp"], [1, 6])


if __name__ == "__main__":
    unittest.main()
