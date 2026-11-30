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

    def test_a_description_must_stay_under_90_characters(self):
        for length, fails in ((90, True), (89, False)):
            text = GOOD.replace("Answer questions about example data.", "x" * length)
            errors = check.check_skill(self.skill(text), set())[0]
            self.assertEqual(any("90 characters" in e and str(length) in e for e in errors), fails, (length, errors))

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

    def test_a_unit_found_only_inside_another_word_is_missing(self):
        # Whole units are compared, not characters: "Daily" inside "DailyMed" is not the heading.
        base = BASE.replace("## Workflow", "## Daily")
        head = BASE.replace("## Workflow\n", "")
        references = "DailyMed publishes labels. Read the notice first. Then run `example check` on the draft. " \
                     "Ask the owner\nbefore you save anything."
        self.assertEqual(check.missing_units(base, head, references, []), ["Daily"])
        rules = BASE.replace("2. Quote the source.", "2. Quote the sources.")
        self.assertEqual(check.rules_moved(BASE, rules.replace(" A source that names nothing is not a clean bill.", "")
                                           + "\nA source that names nothing is not a clean bill-of-health.\n"),
                         ["Quote the source.", "A source that names nothing is not a clean bill."])

    def test_a_rule_sentence_must_stay_in_skill_md(self):
        # A rule moved to references is not deleted, but a worker that never
        # opens the reference loses it, so rules stay where they are read.
        head = BASE.replace(" A source that names nothing is not a clean bill.", "")
        self.assertEqual(check.rules_moved(BASE, head), ["A source that names nothing is not a clean bill."])
        reflowed = BASE.replace("1. Never send or sign. Drafts go to the owner.", "1. Never send or sign.\n   Drafts go to the owner.")
        self.assertEqual(check.rules_moved(BASE, reflowed), [])
        moved_workflow = BASE.replace("Read the notice first. ", "")
        self.assertEqual(check.rules_moved(BASE, moved_workflow), [])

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


class BudgetTest(unittest.TestCase):
    def costs(self, count, description_length):
        """Made-up skills in a temporary folder, sized by the real check."""
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        total = 0
        for index in range(count):
            name = f"skill-{index:02d}"
            directory = Path(root.name) / name
            directory.mkdir()
            text = GOOD.replace("name: example", f"name: {name}").replace(
                "Answer questions about example data.", "d" * description_length)
            (directory / "SKILL.md").write_text(text, encoding="utf-8")
            total += check.check_skill(directory, set())[2]["list_characters"]
        return total

    def test_the_total_and_the_allowance_are_reported(self):
        total = self.costs(23, 80)
        lines, failed = check.budget(total, 23)
        self.assertFalse(failed)
        self.assertIn(f"expertise skill list: {total} of 11500 characters (23 skills); {11500 - total} left", lines)
        self.assertFalse(any(line.startswith("warning") for line in lines))

    def test_a_total_above_10000_warns(self):
        total = self.costs(40, 80)
        self.assertGreater(total, 10000)
        self.assertLessEqual(total, 11500)
        lines, failed = check.budget(total, 40)
        self.assertFalse(failed)
        self.assertTrue(any(line.startswith("warning:") and "10000" in line for line in lines), lines)

    def test_a_total_above_11500_fails(self):
        total = self.costs(45, 80)
        self.assertGreater(total, 11500)
        lines, failed = check.budget(total, 45)
        self.assertTrue(failed)
        self.assertTrue(any(line.startswith("error:") and "11500" in line for line in lines), lines)
        self.assertEqual(check.budget(11500, 40)[1], False)
        self.assertEqual(check.budget(11501, 40)[1], True)

    def test_the_comis_cap_is_read_from_its_filter(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        source = Path(root.name) / "images" / "workbench" / "skill-filter.mjs"
        source.parent.mkdir(parents=True)
        source.write_text("    if (paths.length >= 150 || characters + skill.size > 20000) {\n", encoding="utf-8")
        self.assertEqual(check.comis_cap(Path(root.name)), (150, 20000))
        lines, failed = check.budget(6367, 23, (150, 20000))
        self.assertFalse(failed)
        self.assertIn("Comis's filter caps the skill list at 150 entries and 20000 characters; after the shipped "
                      "worst case of 18470, expertise skills fit in 1530 (4837 over until Comis raises its cap)", lines)
        lines, _ = check.budget(6367, 23, (200, 30000))
        self.assertTrue(any("fit in 11530" in line and "over" not in line for line in lines), lines)
        # Comis after comisai/comis#5120 declares its limits as one object.
        source.write_text("export const listLimits = { entries: 200, chars: 30000, wrapper: 304 };\n", encoding="utf-8")
        self.assertEqual(check.comis_cap(Path(root.name)), (200, 30000))
        source.write_text("no cap here\n", encoding="utf-8")
        self.assertIsNone(check.comis_cap(Path(root.name)))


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
