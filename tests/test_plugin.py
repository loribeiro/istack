import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ClaudePlugin(unittest.TestCase):
    def test_marketplace_resolves_to_the_same_plugin(self):
        folder = ROOT / ".claude-plugin"
        catalog = json.loads((folder / "marketplace.json").read_text())
        self.assertEqual(catalog["name"], "istack")
        entry, = catalog["plugins"]
        self.assertEqual(entry["source"], "./")
        manifest = json.loads((ROOT / entry["source"] / ".claude-plugin/plugin.json").read_text())
        self.assertEqual(manifest["name"], "istack")
        self.assertEqual(entry["name"], manifest["name"])
        self.assertNotIn("version", entry)
        self.assertRegex(manifest["version"], r"^\d+\.\d+\.\d+$")

    def test_portable_skill_tree(self):
        files = list((ROOT / "skills").glob("*/SKILL.md"))
        self.assertEqual(len(files), 13)
        self.assertIn(ROOT / "skills/impact-mode/SKILL.md", files)
        for item in files:
            self.assertFalse(item.parent.is_symlink())
            self.assertTrue(item.resolve().is_relative_to(ROOT))
            self.assertIn(f"name: {item.parent.name}\n", item.read_text())
        for resource in ("tools/setup.py", "integrations/pstack/version.lock",
                         "skills/design-experiment/scripts/bounds.py",
                         "skills/mathematical-modeling/scripts/window.py"):
            self.assertTrue((ROOT / resource).is_file(), resource)
