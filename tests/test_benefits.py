"""Tests for the benefits skill's command. The command reads no network;
every check runs the real command against the shipped data, and the
tracker runs against a real SQLite store in a temporary state directory.

Published values are checked against the official tables they come from:
- HHS poverty guidelines: 91 FR 1797 (2026) and 90 FR 5917 (2025).
- SNAP FY2027: https://www.fna.usda.gov/snap/allotment/cola
- WIC 2026-2027: 91 FR 23050.
- Lifeline 2026: https://www.lifelinesupport.org/how-to-qualify/
- SSI 2026: 90 FR 49047.
- Premium tax credit: Rev. Proc. 2025-25 and Rev. Proc. 2026-26.
"""

import contextlib
import importlib.machinery
import importlib.util
import io
import json
import math
import os
import re
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills" / "benefits"
SCRIPT = SKILL / "scripts" / "benefits"
TODAY = "2026-10-15"


def load():
    sys.dont_write_bytecode = True
    loader = importlib.machinery.SourceFileLoader("benefits_cli", str(SCRIPT))
    spec = importlib.util.spec_from_loader("benefits_cli", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class BenefitsTest(unittest.TestCase):
    def setUp(self):
        self.state = tempfile.TemporaryDirectory()
        self.saved = os.environ.get("XDG_STATE_HOME")
        os.environ["XDG_STATE_HOME"] = self.state.name
        self.cli = load()

    def tearDown(self):
        if self.saved is None:
            os.environ.pop("XDG_STATE_HOME", None)
        else:
            os.environ["XDG_STATE_HOME"] = self.saved
        self.state.cleanup()

    def run_cli(self, *argv, today=TODAY):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.cli.main(["--json", "--today", today, *argv])
        return code, json.loads(out.getvalue())

    def text(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.cli.main([*argv, "--today", TODAY])
        return code, out.getvalue()

    def screen(self, *argv):
        code, out = self.run_cli("screen", *argv)
        self.assertEqual(code, 0, out)
        return out, {r["program"]: r for r in out["programs"]}


class PublishedTables(BenefitsTest):
    def test_poverty_guidelines_match_the_federal_register(self):
        # 91 FR 1797: 2026 guideline $15,960 for 1, $33,000 for 4, +$5,680 each;
        # Alaska $41,250 and Hawaii $37,950 for 4. 90 FR 5917: 2025 $15,650 and $32,150.
        code, out = self.run_cli("fpl", "--household", "4")
        self.assertEqual(code, 0)
        self.assertEqual([r["annual"] for r in out["guidelines"]], [33000, 41250, 37950])
        self.assertEqual(self.run_cli("fpl", "--household", "1")[1]["guidelines"][0]["annual"], 15960)
        self.assertEqual(self.run_cli("fpl", "--household", "10")[1]["guidelines"][0]["annual"], 55720 + 2 * 5680)
        self.assertEqual(self.run_cli("fpl", "--household", "1", "--year", "2025")[1]["guidelines"][0]["annual"], 15650)
        out = self.run_cli("fpl", "--household", "4", "--year", "2025", "--state", "AK")[1]
        self.assertEqual([r["annual"] for r in out["guidelines"]], [40190])
        out = self.run_cli("fpl", "--household", "3", "--percent", "138", "--state", "CO")[1]
        self.assertEqual(out["guidelines"][0]["annual_at_percent"], 37701.6)

    def test_snap_fy2027_limits_match_fna_and_follow_from_the_guidelines(self):
        # FNA FY2027: gross 130% for 3 is $2,960 (Alaska $3,700, Hawaii $3,404); net 100% for 3 is $2,277.
        rules, _ = self.cli.data()
        snap = rules["snap"]["FY2027"]
        self.assertEqual(self.cli.size_value(snap["gross"]["48"], 3), 2960)
        self.assertEqual(self.cli.size_value(snap["gross"]["ak"], 3), 3700)
        self.assertEqual(self.cli.size_value(snap["gross"]["hi"], 3), 3404)
        self.assertEqual(self.cli.size_value(snap["net"]["48"], 3), 2277)
        self.assertEqual(self.cli.size_value(snap["max_allotment"]["48"], 4), 1023)
        for area in ("48", "ak", "hi"):
            for n in range(1, 9):
                fpl = Fraction(rules["fpl"]["2026"][area]["sizes"][n - 1])
                self.assertEqual(snap["gross"][area]["sizes"][n - 1], math.ceil(fpl * 130 / 100 / 12), (area, n))
                self.assertEqual(snap["net"][area]["sizes"][n - 1], math.ceil(fpl / 12), (area, n))
        code, out = self.run_cli("explain", "snap", "--state", "AK")
        self.assertEqual(out["limits"][2]["gross_monthly"], 3700)
        self.assertEqual(out["state"]["categorical_eligibility"], "all households up to 200% gross, no asset test")

    def test_wic_and_lifeline_tables_match_their_notices(self):
        # 91 FR 23050: 185% for 4 is $61,050 a year, $5,088 a month; size 9 is $9,466 a month.
        # lifelinesupport.org: 135% of the 2026 guideline for 4 is $44,550.
        rules, _ = self.cli.data()
        wic = rules["wic"]["2026-2027"]
        self.assertEqual(self.cli.size_value(wic["annual"]["48"], 4), 61050)
        self.assertEqual(wic["monthly"]["48"]["sizes"][3], 5088)
        for area in ("48", "ak", "hi"):
            for n in range(1, 9):
                fpl = Fraction(rules["fpl"]["2026"][area]["sizes"][n - 1])
                annual = math.ceil(fpl * Fraction(185, 100))
                self.assertEqual(wic["annual"][area]["sizes"][n - 1], annual, (area, n))
                self.assertEqual(wic["monthly"][area]["sizes"][n - 1], math.ceil(Fraction(annual, 12)), (area, n))
                self.assertEqual(rules["lifeline"]["2026"]["annual"][area]["sizes"][n - 1],
                                 math.ceil(fpl * Fraction(135, 100)), (area, n))
        for n, published in ((9, 9466), (10, 10342), (11, 11218), (12, 12093)):
            self.assertEqual(math.ceil(Fraction(self.cli.size_value(wic["annual"]["48"], n), 12)), published)
        out, rows = self.screen("--state", "NV", "--household", "4", "--monthly-income", "5000", "--ages", "30,30,3,1")
        self.assertIn("vs $5,088 (185% for 4)", rows["wic"]["numbers"])
        self.assertIn("vs $44,550 (135% for 4)", rows["lifeline"]["numbers"])

    def test_premium_tax_credit_shares_follow_the_irs_tables(self):
        # Rev. Proc. 2025-25: 150-200% runs 4.19 to 6.60, so 175% is 5.40 (rounded to hundredths).
        # Rev. Proc. 2026-26: 250-300% runs 8.66 to 10.22, so 275% is 9.44; 300-400% is 10.22.
        rules, _ = self.cli.data()
        self.assertEqual(self.cli.applicable_pct(rules["aca"]["2026"]["table"], Fraction(175)), 5.4)
        self.assertEqual(self.cli.applicable_pct(rules["aca"]["2026"]["table"], Fraction(120)), 2.1)
        self.assertEqual(self.cli.applicable_pct(rules["aca"]["2027"]["table"], Fraction(275)), 9.44)
        self.assertEqual(self.cli.applicable_pct(rules["aca"]["2027"]["table"], Fraction(400)), 10.22)
        # One adult in Texas at $3,000 a month: 230.0% of the 2025 guideline ($15,650).
        out, rows = self.screen("--state", "TX", "--household", "1", "--monthly-income", "3000", "--ages", "40")
        self.assertEqual(rows["aca"]["status"], "likely")
        self.assertIn("230.0% of the 2025 guideline", rows["aca"]["numbers"])
        self.assertIn("expected share 7.71%", rows["aca"]["numbers"])
        out, rows = self.screen("--state", "TX", "--household", "1", "--monthly-income", "5400", "--ages", "40")
        self.assertEqual(rows["aca"]["status"], "unlikely")
        self.assertIn("400%", rows["aca"]["rule"])


class Screening(BenefitsTest):
    def test_snap_follows_fnas_worked_example_with_the_published_deduction(self):
        # FNA's eligibility page works an example for 4 people: $1,500 earned + $550 Social Security,
        # $362 dependent care, $700 shelter. It subtracts $217, the FY2027 standard deduction for 1 to 3
        # people; the FY2027 table gives $229 for 4, which the command uses:
        # 2,050 - 300 - 229 - 362 = 1,159; shelter 700 - 579.50 = 120.50; net 1,038.50;
        # 30% rounded up is 312; $1,023 - $312 = $711.
        out, rows = self.screen("--state", "MO", "--household", "4", "--monthly-income", "2050", "--earned", "1500",
                                "--dependent-care", "362", "--shelter", "700", "--assets", "500", "--ages", "35,33,8,4")
        snap = rows["snap"]
        self.assertEqual(snap["status"], "likely")
        self.assertIn("estimated benefit $711 a month (maximum $1,023)", snap["numbers"])
        self.assertIn("shelter deduction $120.50", snap["numbers"])
        self.assertTrue(snap["apply"].startswith("https://"))
        # The same household of 3 with FNA's $217 gives FNA's net of $1,056.50 and 30% of $317.
        out, rows = self.screen("--state", "MO", "--household", "3", "--monthly-income", "2050", "--earned", "1500",
                                "--dependent-care", "362", "--shelter", "700", "--assets", "500", "--ages", "35,8,4")
        self.assertIn("shelter deduction $114.50", rows["snap"]["numbers"])
        self.assertIn("estimated benefit $491 a month (maximum $808)", rows["snap"]["numbers"])

    def test_broad_based_categorical_eligibility_lifts_the_gross_limit_by_state(self):
        # 3 people at $3,600 a month: over the $2,960 federal gross limit. Colorado's BBCE goes to 200%;
        # Missouri does not use BBCE (FNA chart, June 2026).
        args = ("--household", "3", "--monthly-income", "3600", "--earned", "3600", "--ages", "40,10,8", "--shelter", "1800")
        _, co = self.screen("--state", "CO", *args)
        _, mo = self.screen("--state", "MO", *args)
        self.assertNotEqual(co["snap"]["status"], "unlikely")
        self.assertIn("broad-based categorical eligibility", co["snap"]["rule"])
        self.assertEqual(mo["snap"]["status"], "unlikely")
        self.assertIn("Gross income is over 130%", mo["snap"]["rule"])
        # Someone 60 or older skips the gross test even without BBCE.
        _, older = self.screen("--state", "MO", "--household", "2", "--monthly-income", "2500", "--ages", "67,65",
                               "--shelter", "1500", "--medical", "300", "--assets", "1000")
        self.assertEqual(older["snap"]["status"], "likely")
        self.assertIn("only the net test applies", older["snap"]["rule"])

    def test_medicaid_follows_expansion_status(self):
        # KFF, 2026-10-01: 41 states including DC expanded; 10 did not.
        _, states = self.cli.data()
        expanded = {c for c, s in states["states"].items() if s["medicaid_expansion"]}
        self.assertEqual(len(states["states"]), 51)
        self.assertEqual(len(expanded), 41)
        self.assertEqual(set(states["states"]) - expanded, {"AL", "FL", "GA", "KS", "MS", "SC", "TN", "TX", "WI", "WY"})
        args = ("--household", "1", "--monthly-income", "1500", "--ages", "45")
        _, co = self.screen("--state", "CO", *args)
        _, tx = self.screen("--state", "TX", *args)
        self.assertEqual(co["medicaid"]["status"], "likely")
        self.assertIn("about $1,836 a month", co["medicaid"]["numbers"])
        self.assertEqual(tx["medicaid"]["status"], "unlikely")
        self.assertEqual(co["aca"]["status"], "unlikely")
        self.assertEqual(tx["aca"]["status"], "likely")
        # Children are covered at 138% in every state, and above it by state choice.
        _, kids = self.screen("--state", "TX", "--household", "3", "--monthly-income", "5000", "--ages", "40,9,7")
        self.assertEqual(kids["medicaid-children"]["status"], "check-state")
        self.assertIn("insurekidsnow", kids["medicaid-children"]["apply"])

    def test_categorical_rules_and_pregnancy(self):
        # Medicaid meets WIC's income test; a pregnancy adds one to the WIC household (91 FR 23050).
        _, rows = self.screen("--state", "OH", "--household", "2", "--monthly-income", "6000", "--ages", "30,2",
                              "--gets", "medicaid")
        self.assertEqual(rows["wic"]["status"], "likely")
        self.assertIn("Getting Medicaid already meets the income test", rows["wic"]["rule"])
        self.assertEqual(rows["lifeline"]["status"], "likely")
        _, rows = self.screen("--state", "OH", "--household", "2", "--monthly-income", "3500", "--ages", "30,31",
                              "--pregnant")
        self.assertIn("vs $4,212 (185% for 3, counting the pregnancy)", rows["wic"]["numbers"])
        self.assertIn("medicaid-pregnancy", rows)
        _, rows = self.screen("--state", "OH", "--household", "2", "--monthly-income", "1500", "--ages", "30,4",
                              "--gets", "tanf")
        self.assertEqual(rows["head-start"]["status"], "likely")
        self.assertNotIn("school-meals", rows)
        self.assertEqual(rows["snap"]["status"], "likely")
        self.assertIn("categorically eligible", rows["snap"]["rule"])
        # With high income the formula gives $0, and a two-person household is left to the agency.
        _, rows = self.screen("--state", "OH", "--household", "2", "--monthly-income", "4000", "--ages", "30,4",
                              "--gets", "tanf")
        self.assertEqual(rows["snap"]["status"], "possibly")
        self.assertIn("minimum benefit $25", rows["snap"]["numbers"])

    def test_ssi_counts_income_the_way_ssa_does(self):
        # 2026 federal benefit rate $994 (90 FR 49047); $20 general and $65-plus-half earned exclusions.
        out, rows = self.screen("--state", "PA", "--household", "1", "--monthly-income", "800", "--ages", "70",
                                "--assets", "1200")
        self.assertEqual(rows["ssi"]["status"], "likely")
        self.assertIn("countable income about $780", rows["ssi"]["numbers"])
        self.assertIn("payment about $214", rows["ssi"]["numbers"])
        out, rows = self.screen("--state", "PA", "--household", "1", "--monthly-income", "1000", "--earned", "1000",
                                "--disabled")
        self.assertEqual(rows["ssi"]["status"], "possibly")
        self.assertIn("countable income about $458", rows["ssi"]["numbers"])
        out, rows = self.screen("--state", "PA", "--household", "1", "--monthly-income", "1100", "--ages", "70")
        self.assertEqual(rows["ssi"]["status"], "unlikely")
        out, rows = self.screen("--state", "PA", "--household", "1", "--monthly-income", "800", "--ages", "70",
                                "--assets", "2500")
        self.assertEqual(rows["ssi"]["status"], "unlikely")

    def test_missing_facts_are_named_not_guessed(self):
        out, rows = self.screen("--state", "WA", "--household", "3", "--monthly-income", "2000")
        needs = {r["program"] for r in out["not_screened"]}
        self.assertEqual(needs, {"medicaid-children", "wic", "school-meals", "head-start", "ssi", "tanf"})
        self.assertIn("ages", rows["medicaid"]["unknown"])
        self.assertEqual(rows["snap"]["status"], "likely")
        out, rows = self.screen("--state", "WA", "--household", "1", "--monthly-income", "2000", "--ages", "30")
        reasons = {r["program"]: r["reason"] for r in out["not_applicable"]}
        self.assertIn("no child under 18", reasons["tanf"])
        self.assertNotIn("not_screened", out)
        # SNAP without asset or shelter figures says what it is missing.
        out, rows = self.screen("--state", "MO", "--household", "1", "--monthly-income", "1700", "--ages", "30")
        self.assertEqual(rows["snap"]["status"], "possibly")
        self.assertTrue(rows["snap"]["unknown"].startswith("shelter costs"))
        statuses = [r["status"] for r in out["programs"]]
        self.assertEqual(statuses, sorted(statuses, key=self.cli.STATUSES.index))


class Refusals(BenefitsTest):
    def test_dates_outside_the_data_are_refused(self):
        for day in ("2026-09-30", "2027-01-05"):
            code, out = self.run_cli("screen", "--state", "CO", "--household", "2", "--monthly-income", "1000",
                                     "--on", day)
            self.assertEqual((code, out["code"]), (1, "out_of_range"))
            self.assertIn("2026-10-01 to 2026-12-31", out["message"])
        code, out = self.run_cli("fpl", "--household", "2", "--year", "2024")
        self.assertEqual((code, out["code"]), (1, "out_of_range"))
        code, out = self.run_cli("fpl", "--household", "2", today="2027-02-01")
        self.assertEqual((code, out["code"]), (1, "out_of_range"))
        code, out = self.run_cli("explain", "medicaid", "--on", "2027-03-01")
        self.assertEqual((code, out["code"]), (1, "out_of_range"))
        # SNAP's own table runs to 2027-09-30, so it still explains.
        self.assertEqual(self.run_cli("explain", "snap", "--on", "2027-03-01")[0], 0)

    def test_places_and_bad_input(self):
        code, out = self.run_cli("screen", "--state", "PR", "--household", "2", "--monthly-income", "1000")
        self.assertEqual((code, out["code"]), (1, "not_covered"))
        code, out = self.run_cli("screen", "--state", "ZZ", "--household", "2", "--monthly-income", "1000")
        self.assertEqual((code, out["code"]), (2, "usage"))
        code, out = self.run_cli("screen", "--state", "CO", "--household", "2", "--monthly-income", "1000",
                                 "--earned", "1500")
        self.assertEqual((code, out["code"]), (2, "usage"))
        self.assertIn("--monthly-income", out["usage"])
        code, out = self.run_cli("screen", "--state", "CO", "--household", "3", "--monthly-income", "1000",
                                 "--ages", "30,2")
        self.assertEqual(code, 2)
        code, out = self.run_cli("screen", "--state", "CO", "--household", "2", "--monthly-income", "1000",
                                 "--gets", "snap,lottery")
        self.assertEqual(code, 2)
        self.assertIn("lottery", out["message"])
        self.assertEqual(self.run_cli("checklist", "unicorns")[0], 2)


class TrackingAndOutput(BenefitsTest):
    def test_track_and_due_apply_the_federal_deadlines(self):
        # 7 CFR 273.2(g): SNAP decides within 30 days. 20 CFR 416.1409/416.1401: 60 days from receipt,
        # assumed 5 days after the notice. 42 CFR 435.912: 90 days when disability is the basis.
        code, out = self.run_cli("due")
        self.assertEqual((code, out["due"]), (0, []))
        self.assertEqual(self.run_cli("track", "snap", "applied", "--on", "2026-10-01")[1]["by"], "2026-10-31")
        self.assertEqual(self.run_cli("track", "ssi", "denied", "--on", "2026-10-01")[1]["by"], "2026-12-05")
        self.assertEqual(self.run_cli("track", "medicaid-disability", "applied", "--on", "2026-10-01")[1]["by"], "2026-12-30")
        self.run_cli("track", "wic", "applied", "--on", "2026-10-02", "--note", "appointment booked")
        code, out = self.run_cli("due", today="2026-11-02")
        self.assertEqual([i["program"] for i in out["due"]], ["snap", "ssi", "medicaid-disability", "wic"])
        self.assertTrue(out["due"][0]["overdue"])
        self.assertIn("1 date already passed", out["summary"])
        self.run_cli("track", "snap", "closed", "--on", "2026-11-03")
        self.assertNotIn("snap", [i["program"] for i in self.run_cli("due")[1]["due"]])
        self.assertTrue((Path(self.state.name) / "comis-benefits" / "benefits.db").exists())
        self.assertEqual(self.run_cli("track", "snap", "lost")[0], 2)

    def test_toon_output_has_counts_help_and_the_screen_disclaimer(self):
        code, text = self.text("screen", "--state", "IL", "--household", "2", "--monthly-income", "1800",
                               "--ages", "29,3")
        self.assertEqual(code, 0)
        self.assertIn("A screen, not a decision", text)
        self.assertRegex(text, r"programs\[\d+\]\{program,status,rule,numbers,unknown,apply\}:")
        self.assertIn("help[3]:", text)
        self.assertIn("benefits explain snap --state IL", text)
        code, text = self.text("checklist", "snap")
        self.assertRegex(text, r"documents\[\d+\]\{item,why\}:")
        code, text = self.text("explain")
        self.assertIn("13 programs the screen knows", text)

    def test_the_skill_ships_cited_data_and_no_network_client(self):
        source = SCRIPT.read_text(encoding="utf-8")
        self.assertNotRegex(source, r"\b(urllib|http\.client|socket|requests)\b")
        rules, states = self.cli.data()
        for group in ("fpl", "snap", "wic", "school_meals", "lifeline", "ssi"):
            for name, table in rules[group].items():
                self.assertTrue(table["source"].startswith("https://"), (group, name))
                self.assertIn("covers", table, (group, name))
        for key, program in rules["programs"].items():
            self.assertTrue(program["sources"] and program["checklist"], key)
            for field in ("what", "who", "income", "other", "noncitizens", "apply", "after", "appeal"):
                self.assertLess(len(program.get(field, "")), 500, (key, field))
        for code, state in states["states"].items():
            self.assertRegex(state["snap"]["apply"] or state["snap"]["website"], r"^https?://", code)
            self.assertRegex(state["tanf"]["url"], r"^https?://", code)
        skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        self.assertLess(len(skill.splitlines()), 150)
        self.assertTrue(re.search(r"never submits an application", skill))


if __name__ == "__main__":
    unittest.main()
