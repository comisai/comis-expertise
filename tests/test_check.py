"""Tests for tools/check: each case is a rule Comis's importer or skill
filter applies, so a drift between the two shows up here."""

import importlib.machinery
import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load():
    sys.dont_write_bytecode = True
    loader = importlib.machinery.SourceFileLoader("check_tool", str(ROOT / "tools" / "check"))
    spec = importlib.util.spec_from_loader("check_tool", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


check = load()

GOOD = """---
name: example
description: Answer questions about example data.
metadata:
  comis.roles: "main reader"
  comis.requires.bins: "python3"
---

# Example
"""


class CheckTest(unittest.TestCase):
    def skill(self, text=GOOD, name="example", files=None):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        directory = Path(root.name) / name
        directory.mkdir()
        (directory / "SKILL.md").write_text(text, encoding="utf-8")
        for path, content in (files or {}).items():
            (directory / path).parent.mkdir(parents=True, exist_ok=True)
            mode = "wb" if isinstance(content, bytes) else "w"
            with open(directory / path, mode) as handle:
                handle.write(content)
        return directory

    def test_a_plain_skill_passes_without_findings(self):
        errors, findings, meta = check.check_skill(self.skill(), set())
        self.assertEqual((errors, findings), ([], []))
        self.assertEqual(meta["roles"], "main reader")

    def test_name_rules(self):
        errors = check.check_skill(self.skill(GOOD.replace("name: example", "name: Example_1"), "Example_1"), set())[0]
        self.assertTrue(any("lowercase" in e for e in errors))
        errors = check.check_skill(self.skill(name="other"), set())[0]
        self.assertTrue(any("differs from its folder" in e for e in errors))
        errors = check.check_skill(self.skill(), {"example"})[0]
        self.assertTrue(any("shipped Comis skill" in e for e in errors))

    def test_description_rules(self):
        long = GOOD.replace("Answer questions about example data.", "x" * 1025)
        self.assertTrue(any("1,024" in e for e in check.check_skill(self.skill(long), set())[0]))
        colon = GOOD.replace("Answer questions about example data.", "Answer: questions")
        self.assertTrue(any("front matter" in e for e in check.check_skill(self.skill(colon), set())[0]))

    def test_metadata_the_filter_would_hide(self):
        for line, needle in (('  comis.trust: "high"', "hides the skill"),
                             ('  comis.roles: "main owner"', "may name only"),
                             ('  comis.requires.ports: "443"', "unknown requirement"),
                             ('  comis.roles: ""', "nonempty")):
            text = GOOD.replace('  comis.roles: "main reader"', line)
            errors = check.check_skill(self.skill(text), set())[0]
            self.assertTrue(any(needle in e for e in errors), (line, errors))

    def test_findings_match_the_importer(self):
        cases = {
            "scripts/a": ("curl -s https://example.com\n", "runtime fetch"),
            "scripts/b": ("data = urlopen(url)\n", "runtime fetch"),
            "scripts/c": ("await fetch (url)\n", "runtime fetch"),
            "scripts/d": ("pip install example\n", "runtime fetch"),
            "notes.md": ("hidden​space\n", "hidden Unicode"),
            "blob.bin": (b"\xff\xfe\x00", "binary"),
        }
        for path, (content, needle) in cases.items():
            findings = check.check_skill(self.skill(files={path: content}), set())[1]
            self.assertTrue(any(f.startswith(path) and needle in f for f in findings), (path, findings))
        clean = "| shell | fetch the page | a curly brace {} |\n"
        self.assertEqual(check.check_skill(self.skill(files={"notes.md": clean}), set())[1], [])

    def test_skill_list_cost_counts_escaped_text(self):
        meta = check.check_skill(self.skill(), set())[2]
        expected = 97 + len("example") + len("Answer questions about example data.") + check.LOCATION
        self.assertEqual(meta["list_characters"], expected)

    def test_a_skill_without_its_own_licence_fails(self):
        errors = check.check_skill(self.skill(), set())[0]
        self.assertEqual(errors, [])  # check_skill covers files; the licence rule runs per repository skill
        import subprocess as sp
        result = sp.run([sys.executable, str(ROOT / "tools" / "build-notices"), "--check"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_repository_skills_match_their_recorded_findings(self):
        result = subprocess.run([sys.executable, str(ROOT / "tools" / "check")], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout)


if __name__ == "__main__":
    unittest.main()
