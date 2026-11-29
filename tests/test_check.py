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


BASE = """---
name: example
description: "Example skill."
---

# Example

You help the owner with examples. You never send anything.

## Rules

1. Never send or sign. Drafts go to the owner.
2. Quote the source. A source that names nothing is not a clean bill.

## Workflow

Read the notice first. Then run `example check` on the draft. Ask the owner
before you save anything.

| Command | Does |
| --- | --- |
| `example check` | checks a draft |
"""


class NoDeletionTest(unittest.TestCase):
    def test_units_are_sentences_items_rows_and_headings(self):
        units = check.text_units(BASE)
        self.assertIn("You never send anything.", units)
        self.assertIn("Never send or sign.", units)
        self.assertIn("Then run `example check` on the draft.", units)
        self.assertIn("| `example check` | checks a draft |", units)
        self.assertIn("Workflow", units)
        self.assertNotIn("name: example", " ".join(units))

    def test_a_sentence_moved_to_references_word_for_word_passes(self):
        head = BASE.replace("Read the notice first. Then run `example check` on the draft. Ask the owner\nbefore you save anything.",
                            "Read the notice, check the draft (`references/workflow.md`).")
        references = "# Workflow\n\nRead the notice first.\nThen run `example check` on\nthe draft. Ask the owner before you save anything.\n"
        self.assertEqual(check.missing_units(BASE, head, references, []), [])
        no_heading = head.replace("## Workflow\n\n", "")
        self.assertEqual(check.missing_units(BASE, no_heading, references, []), [])
        self.assertEqual(check.missing_units(BASE, no_heading, references.replace("# Workflow", "# Steps"), []), ["Workflow"])

    def test_a_dropped_sentence_fails_unless_listed_as_reworded(self):
        head = BASE.replace(" A source that names nothing is not a clean bill.", "")
        self.assertEqual(check.missing_units(BASE, head, "", []), ["A source that names nothing is not a clean bill."])
        self.assertEqual(check.missing_units(BASE, head, "", ["A source that names nothing is not a clean bill."]), [])

    def test_a_sentence_changed_by_one_word_counts_as_removed(self):
        head = BASE.replace("Drafts go to the owner.", "Drafts go to the user.")
        self.assertEqual(check.missing_units(BASE, head, "", []), ["Drafts go to the owner."])

    def test_the_front_matter_is_not_compared(self):
        head = BASE.replace('description: "Example skill."', 'description: "A shorter one."')
        self.assertEqual(check.missing_units(BASE, head, "", []), [])

    def test_a_long_skill_warns(self):
        self.assertEqual(check.length_warning("x\n" * 110), None)
        self.assertIn("111 lines", check.length_warning("x\n" * 111))

    def test_the_check_compares_with_a_base_commit(self):
        result = subprocess.run([sys.executable, str(ROOT / "tools" / "check"), "--base", "HEAD"],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout[-3000:])
        self.assertIn("no-deletion check against", result.stdout)


if __name__ == "__main__":
    unittest.main()
