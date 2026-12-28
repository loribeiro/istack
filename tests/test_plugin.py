import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ClaudePlugin(unittest.TestCase):
    def test_marketplace_resolves_to_the_same_plugin(self):
        folder = ROOT / ".claude-plugin"
        catalog = json.loads((folder / "marketplace.json").read_text())
        self.assertEqual(catalog["name"], "istack")
        self.assertCountEqual([p["name"] for p in catalog["plugins"]], ["istack", "pstack"])
        entry = next(p for p in catalog["plugins"] if p["name"] == "istack")
        self.assertEqual(entry["source"], "./")
        manifest = json.loads((ROOT / entry["source"] / ".claude-plugin/plugin.json").read_text())
        self.assertEqual(manifest["name"], "istack")
        self.assertEqual(entry["name"], manifest["name"])
        self.assertNotIn("version", entry)
        self.assertRegex(manifest["version"], r"^\d+\.\d+\.\d+$")

    def test_dependency_is_native_and_pinned_to_reviewed_checkout(self):
        folder = ROOT / ".claude-plugin"
        catalog = json.loads((folder / "marketplace.json").read_text())
        plugins = {p["name"]: p for p in catalog["plugins"]}
        manifest = json.loads((folder / "plugin.json").read_text())
        self.assertEqual(manifest["dependencies"], ["pstack"])
        self.assertEqual(plugins["istack"]["dependencies"], manifest["dependencies"])
        pin = (ROOT / "integrations/pstack/version.lock").read_text().strip()
        self.assertRegex(pin, r"^[a-f0-9]{40}$")
        self.assertEqual(plugins["pstack"]["source"], "./vendor/pstack")
        self.assertIn(pin, (ROOT / "vendor/pstack/ORIGIN.md").read_text())
        self.assertIn("Lauren Tan", (ROOT / "vendor/pstack/LICENSE").read_text())

    def test_selective_policy_and_adapter(self):
        from tools.sync_pstack import DEST, POLICY
        selected = set(POLICY["skills"])
        self.assertEqual(selected, set("create-formal-verification-skill maintain-formal-verification-skill statechart architect tdd benchmark-checklist reframe why how poteto-mode".split()))
        adapter = (ROOT / "skills/impact-mode/references/pstack.md").read_text()
        self.assertEqual(set(re.findall(r"/pstack:([a-z-]+)", adapter)), selected)
        self.assertEqual(json.loads((DEST / ".claude-plugin/plugin.json").read_text())["version"], POLICY["version"])
        files = list(DEST.glob("skills/*/SKILL.md"))
        self.assertEqual(len(files), 60)
        for file in files:
            name = file.parent.name
            meta = file.read_text().split("---", 2)[1]
            manual = name not in selected | {"setup-pstack"}
            self.assertEqual("disable-model-invocation: true" in meta, manual, name)
            if name != "setup-pstack":
                policy = (file.parent / "agents/openai.yaml").read_text()
                self.assertIn("allow_implicit_invocation: " + str(not manual).lower(), policy)
            if name in selected:
                self.assertIn(POLICY["skills"][name], meta)

    def test_codex_bundle(self):
        import tempfile
        from tools.setup import install
        with tempfile.TemporaryDirectory() as project:
            self.assertEqual(install(project, with_pstack=True), 78)
            self.assertEqual(install(project, with_pstack=True), 0)

    def test_help_references_are_reachable_from_entrypoint(self):
        folder = ROOT / "skills/help"
        entry = folder / "SKILL.md"
        links = re.findall(r"\]\((references/[^)]+)\)", entry.read_text())
        expected = {f"references/{name}.md" for name in
                    ("grill", "handoff", "sharpen", "routing", "prompt", "examples")}
        self.assertEqual(set(links), expected)
        self.assertEqual({folder / link for link in links}, set(folder.rglob("references/*.md")))

    def test_help_covers_each_sibling(self):
        skills = ROOT / "skills"
        routing = skills / "help/references/routing.md"
        links = re.findall(r"\[([^]]+)\]\(([^)]+/SKILL\.md)\)", routing.read_text())
        routes = [(name, (routing.parent / target).resolve()) for name, target in links]
        siblings = [(file.parent.name, file.resolve()) for file in skills.glob("*/SKILL.md")
                    if file.parent.name != "help"]
        self.assertCountEqual(routes, siblings)

    def test_help_and_docs_use_installed_commands(self):
        skills = ROOT / "skills"
        names = {file.parent.name for file in skills.glob("*/SKILL.md")}
        files = [ROOT / "README.md", ROOT / "docs/claude-code.md",
                 *(skills / "help").rglob("*.md")]
        for file in files:
            commands = set(re.findall(r"/istack:([a-z0-9-]+)", file.read_text()))
            self.assertFalse(commands - names, file)

    def test_help_examples_start_with_one_real_destination(self):
        skills = ROOT / "skills"
        examples = (skills / "help/references/examples.md").read_text()
        blocks = re.findall(r"```text\n(.*?)\n```", examples, re.S)
        self.assertTrue(blocks)
        for block in blocks:
            command, body = block.split(maxsplit=1)
            name = command.removeprefix("/istack:").removeprefix("$")
            self.assertIn(command, (f"/istack:{name}", f"${name}"))
            self.assertNotEqual(name, "help")
            self.assertTrue((skills / name / "SKILL.md").is_file(), command)
            self.assertNotRegex(body, r"(?m)^(?:/|\$)")

    def test_help_examples_keep_the_request_in_the_copyable_block(self):
        examples = (ROOT / "skills/help/references/examples.md").read_text()
        # Only short, non-sensitive cases here. Real secrets must be omitted.
        requests = re.findall(
            r"`(?:/istack:help|\$help) (?:quick |deep |grill-me )?([^`]+)`", examples
        )
        blocks = re.findall(r"```text\n(.*?)\n```", examples, re.S)
        self.assertTrue(requests)
        self.assertEqual(len(requests), len(blocks))
        for request, block in zip(requests, blocks):
            with self.subTest(request=request):
                self.assertIn(request, block)
                self.assertEqual(block.count(request), 1)

    def test_only_two_implicit_skills_on_both_hosts(self):
        for entry in ROOT.glob("skills/*/SKILL.md"):
            manual = entry.parent.name not in {"help", "impact-mode"}
            meta = entry.read_text().split("---", 2)[1].splitlines()
            self.assertEqual("disable-model-invocation: true" in meta, manual, entry)
            policy = entry.parent / "agents/openai.yaml"
            if manual:
                self.assertEqual(policy.read_text().splitlines(),
                                 ["policy:", "  allow_implicit_invocation: false"])
            else:
                self.assertFalse(policy.exists(), entry)

    def test_manual_and_routed_work_share_the_same_guide(self):
        skills = ROOT / "skills"
        router = skills / "impact-mode/SKILL.md"
        self.assertIn("](references/routing.md)", router.read_text())
        router = router.parent / "references/routing.md"
        guides = [(router.parent / link).resolve() for link in
                  re.findall(r"\]\(([^)]+/guide\.md)\)", router.read_text())]
        expected = []
        for entry in skills.glob("*/SKILL.md"):
            if entry.parent.name in {"help", "impact-mode", "history", "stats", "feedback", "insights"}:
                continue
            guide = entry.with_name("guide.md")
            self.assertIn("](guide.md)", entry.read_text())
            self.assertTrue(guide.read_text().strip(), guide)
            expected.append(guide.resolve())
        self.assertCountEqual(guides, expected)
        self.assertNotIn("/SKILL.md", router.read_text())

    def test_portable_skill_tree(self):
        files = list((ROOT / "skills").glob("*/SKILL.md"))
        self.assertEqual(len(files), 18)
        self.assertIn(ROOT / "skills/impact-mode/SKILL.md", files)
        for item in files:
            self.assertFalse(item.parent.is_symlink())
            self.assertTrue(item.resolve().is_relative_to(ROOT))
            self.assertIn(f"name: {item.parent.name}\n", item.read_text())
        for resource in ("tools/setup.py", "integrations/pstack/version.lock",
                         "skills/design-experiment/scripts/bounds.py",
                         "skills/mathematical-modeling/scripts/window.py"):
            self.assertTrue((ROOT / resource).is_file(), resource)
