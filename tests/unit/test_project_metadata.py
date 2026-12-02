import ast
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


class ProjectMetadataTests(unittest.TestCase):
    def test_metadata_and_card_version_match(self):
        metadata = (ROOT / "metadata.yaml").read_text(encoding="utf-8")
        match = re.search(r"^version:\s*(\S+)\s*$", metadata, re.MULTILINE)
        self.assertIsNotNone(match)
        version = match.group(1)
        self.assertTrue(version.endswith("-custom"))

        tree = ast.parse((ROOT / "src" / "plugin" / "steam_status_monitor.py").read_text(encoding="utf-8"))
        values = [
            node.value.value
            for node in ast.walk(tree)
            if isinstance(node, ast.Assign)
            and any(isinstance(target, ast.Attribute) and target.attr == "_plugin_version" for target in node.targets)
            and isinstance(node.value, ast.Constant)
        ]
        self.assertEqual(values, [version])
        self.assertIn(f"`{version}`", (ROOT / "README.md").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()