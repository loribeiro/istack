"""Regression checks on published conversations and handoffs, without model calls."""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
HELP = SKILLS / "help/references"
EXAMPLES = (HELP / "examples.md").read_text()


class Handoff(unittest.TestCase):
    def test_shared_guides(self):
        for entry in ("help/SKILL.md", "impact-mode/SKILL.md",
                      "impact-mode/references/pstack.md", "optimize-orchestration/guide.md",
                      "help/references/prompt.md"):
            path = SKILLS / entry
            targets = {(path.parent / link).resolve() for link in
                       re.findall(r"\]\(([^)]+)\)", path.read_text())}
            self.assertIn(HELP / "handoff.md", targets, entry)
            if entry.endswith(("SKILL.md", "pstack.md")):
                self.assertIn(HELP / "grill.md", targets, entry)

    def test_grill_waits_and_applies_correction(self):
        case = EXAMPLES.split("## Grill-me com correção")[1]
        interview, prompt = case.split("```text\n")
        confirmations = interview.split("É isso que você quer?")
        self.assertEqual(len(confirmations), 3)
        self.assertIn("Na verdade", confirmations[1])
        self.assertIn("primeira falha", confirmations[1])
        self.assertIn("**Pessoa** — Sim.", confirmations[2])
        self.assertNotIn("/istack:impact-mode", interview)
        self.assertTrue(prompt.startswith("/istack:impact-mode\n"))
        for phrase in ("Acordo confirmado", "p95 até a primeira falha",
                       "sem alterações", "Mostre", "p95 da fila subiu"):
            self.assertIn(phrase, prompt)
        self.assertNotIn("reduz o p95 da fila", prompt)
        self.assertNotIn("grill-me", prompt)

    def test_quick_preserves_unknowns_and_required_method(self):
        quick = EXAMPLES.split("## Quick")[1].split("## Deep")[0]
        self.assertEqual(quick.count("**Pessoa**"), 1)
        self.assertIn("ainda não estão claros", quick)
        chosen = EXAMPLES.split("## Método escolhido")[1].split("```text")[1]
        for phrase in ("/istack:simulate", "mesma carga", "Não faça deploy", "Mostre"):
            self.assertIn(phrase, chosen)

    def test_pstack_examples_preserve_acceptance_and_scope(self):
        docs = (ROOT / "docs/claude-code.md").read_text()
        for command in ("benchmark-checklist", "poteto-mode"):
            example = docs.split("<!-- handoff-" + command + " -->")[1].split("```text\n")[1].split("```")[0]
            self.assertTrue(example.startswith("/pstack:" + command))
            self.assertEqual(example.count("/pstack:"), 1)
            for phrase in ("duas reservas", "uma confirmação", "Mostre", "Não faça deploy"):
                self.assertIn(phrase, example)
            for phrase in ("Redis", "mutex", "use locks", "causa provável"):
                self.assertNotIn(phrase, example)
