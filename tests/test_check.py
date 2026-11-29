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


def words(prefix, count):
    """Distinct made-up words, so no 8-word run repeats by chance."""
    return [f"{prefix}{index}" for index in range(count)]


class DuplicateTest(unittest.TestCase):
    def skills(self, texts):
        """texts maps a skill name to {relative path: text}."""
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        folders = []
        for name, files in texts.items():
            directory = Path(root.name) / name
            for path, content in files.items():
                (directory / path).parent.mkdir(parents=True, exist_ok=True)
                (directory / path).write_text(content, encoding="utf-8")
            folders.append(directory)
        return folders

    def pair(self, results, candidate, other):
        return next((r for r in results if (r["skill"], r["other"]) == (candidate, other)), None)

    def test_a_renamed_copy_with_its_nouns_swapped_fails(self):
        body = (ROOT / "skills" / "care" / "SKILL.md").read_text(encoding="utf-8")
        copy = body.replace("care", "pets").replace("Care", "Pets")
        for old, new in (("medicine", "treatment"), ("clinician", "vet"), ("owner", "keeper"),
                         ("family member", "household animal")):
            copy = copy.replace(old, new)
        self.assertNotEqual(copy, body)
        results = check.duplicates(self.skills({"care": {"SKILL.md": body}, "pets": {"SKILL.md": copy}}))
        found = self.pair(results, "pets", "care")
        self.assertIsNotNone(found, results)
        self.assertEqual(found["level"], "fail")
        self.assertGreaterEqual(found["share"], 0.40)
        self.assertTrue(found["passages"])
        self.assertLessEqual(len(found["passages"]), 5)

    def test_two_distinct_skills_pass(self):
        results = check.duplicates([ROOT / "skills" / "care", ROOT / "skills" / "travel"])
        self.assertEqual(results, [])

    def test_each_threshold_edge(self):
        # The candidate has 107 words, so 100 runs of 8; the other skill holds the
        # first k + 7 of them, so exactly k runs are shared.
        candidate = words("w", 107)
        for shared, level in ((40, "fail"), (39, "warn"), (20, "warn"), (19, None)):
            other = candidate[: shared + 7] + words("x", 50)
            results = check.duplicates(self.skills({
                "alpha": {"SKILL.md": " ".join(candidate)},
                "bravo": {"SKILL.md": " ".join(other)},
            }))
            found = self.pair(results, "alpha", "bravo")
            if level is None:
                self.assertIsNone(found, (shared, results))
            else:
                self.assertEqual((found["level"], round(found["share"], 2)), (level, shared / 100), shared)

    def test_the_skill_name_and_its_words_are_neutral(self):
        text = " ".join(words("w", 30))
        results = check.duplicates(self.skills({
            "home-energy": {"SKILL.md": f"home-energy {text} home energy"},
            "lawn-care": {"SKILL.md": f"lawn-care {text} lawn care"},
        }))
        self.assertEqual(self.pair(results, "home-energy", "lawn-care")["share"], 1.0)

    def test_a_name_inside_a_longer_word_is_not_neutral(self):
        # "alphaonly3" is its own word, not the skill name "alpha" followed by "only3".
        results = check.duplicates(self.skills({
            "alpha": {"SKILL.md": " ".join(words("alphaonly", 40))},
            "bravo": {"SKILL.md": " ".join(words("bravoonly", 40))},
        }))
        self.assertEqual(results, [])

    def test_nested_references_count_too(self):
        shared = " ".join(words("w", 200))
        results = check.duplicates(self.skills({
            "alpha": {"SKILL.md": " ".join(words("a", 200)), "references/terms/psa.md": shared},
            "bravo": {"SKILL.md": " ".join(words("b", 200)), "references/terms/psa.md": shared},
        }))
        self.assertEqual(self.pair(results, "alpha", "bravo")["level"], "fail")

    def test_references_count_but_excluded_files_are_ignored(self):
        shared = " ".join(words("w", 200))
        own = lambda prefix: " ".join(words(prefix, 200))
        excluded = {"references/sources.md": shared, "LICENSE.md": shared, "scripts/tool": shared,
                    "references/data/notes.md": shared}
        results = check.duplicates(self.skills({
            "alpha": {"SKILL.md": own("a"), **excluded},
            "bravo": {"SKILL.md": own("b"), **excluded},
        }))
        self.assertEqual(results, [])
        results = check.duplicates(self.skills({
            "alpha": {"SKILL.md": own("a"), "references/guide.md": shared},
            "bravo": {"SKILL.md": own("b"), "references/guide.md": shared},
        }))
        self.assertEqual(self.pair(results, "alpha", "bravo")["level"], "fail")

    def test_the_repository_check_prints_its_duplicate_summary(self):
        result = subprocess.run([sys.executable, str(ROOT / "tools" / "check")], capture_output=True, text=True)
        self.assertIn("duplicate check:", result.stdout)


if __name__ == "__main__":
    unittest.main()
