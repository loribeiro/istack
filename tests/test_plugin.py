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
        self.assertEqual(plugins["pstack"]["source"], {
            "source": "github", "repo": "backnotprop/pstack", "sha": pin
        })

    def test_help_covers_each_sibling_and_resolves_commands(self):
        skills = ROOT / "skills"
        help_file = skills / "help/SKILL.md"
        content = help_file.read_text()
        siblings = {file.parent.name for file in skills.glob("*/SKILL.md") if file != help_file}
        routes = re.findall(r"\[([a-z0-9-]+)\]\(\.\./([a-z0-9-]+)/SKILL\.md\)", content)
        self.assertCountEqual(routes, [(name, name) for name in siblings])
        for file in (help_file, ROOT / "README.md", ROOT / "docs/claude-code.md"):
            commands = set(re.findall(r"/istack:([a-z0-9-]+)", file.read_text()))
            self.assertIn("help", commands)
            self.assertFalse(commands - siblings - {"help"}, file)

    def test_portable_skill_tree(self):
        files = list((ROOT / "skills").glob("*/SKILL.md"))
        self.assertEqual(len(files), 14)
        self.assertIn(ROOT / "skills/impact-mode/SKILL.md", files)
        for item in files:
            self.assertFalse(item.parent.is_symlink())
            self.assertTrue(item.resolve().is_relative_to(ROOT))
            self.assertIn(f"name: {item.parent.name}\n", item.read_text())
        for resource in ("tools/setup.py", "integrations/pstack/version.lock",
                         "skills/design-experiment/scripts/bounds.py",
                         "skills/mathematical-modeling/scripts/window.py"):
            self.assertTrue((ROOT / resource).is_file(), resource)
