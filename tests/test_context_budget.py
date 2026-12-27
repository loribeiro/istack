import io
import unittest
from contextlib import redirect_stdout

from tools.context_budget import limit, measure, read_skills, report


class ContextBudget(unittest.TestCase):
    def setUp(self):
        # Character counts make these invariants independent of any tokenizer.
        self.files = read_skills()
        self.sizes = measure(self.files, len)

    def test_manual_description_does_not_cost_catalog_tokens(self):
        self.files["simulate/SKILL.md"] = self.files["simulate/SKILL.md"].replace(
            'description: "', 'description: "extra ')
        self.assertEqual(self.sizes, measure(self.files, len))
        self.files["help/SKILL.md"] = self.files["help/SKILL.md"].replace(
            'description: "', 'description: "extra ')
        self.assertEqual(measure(self.files, len)["catalog"], self.sizes["catalog"] + 6)

    def test_direct_skill_includes_guide_once(self):
        self.files["simulate/guide.md"] = self.files["simulate/guide.md"].rstrip() + "x" * 1000
        new = measure(self.files, len)
        self.assertEqual(new["simulate"] - self.sizes["simulate"], 1000)
        self.assertEqual(new["impact-mode"], self.sizes["impact-mode"])

    def test_interview_is_optional_for_quick(self):
        self.assertEqual(self.sizes["help.quick"], self.sizes["help"] + self.sizes["help/references/handoff.md"])
        self.assertEqual(self.sizes["help.adaptive"], self.sizes["help.quick"] +
                         self.sizes["help/references/grill.md"])
        legacy = measure({k: v for k, v in self.files.items() if not k.endswith("/handoff.md")}, len, legacy_help=True)
        extras = sum(self.sizes[f"help/references/{r}.md"]
                     for r in ("prompt", "sharpen", "routing"))
        self.assertEqual(legacy["help.quick"], self.sizes["help"] + extras)

    def test_reject_over_budget_only_in_current_tree(self):
        for key in ("catalog", "help.quick", "impact-mode", "simulate",
                    "help/references/grill.md"):
            with self.subTest(key=key), redirect_stdout(io.StringIO()):
                maximum = {key: limit(key)}
                over = {key: limit(key) + 1}
                self.assertEqual(report(maximum, over), [])
                self.assertEqual(report(over, maximum), [key])
