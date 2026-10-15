"""Tests for the tax-credits skill's command. Every amount is checked against
the IRS document that publishes it, cited beside the test. The command reads
no network; the template is written to a temporary state directory."""

import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "tax-credits" / "scripts" / "credits"
DATA = ROOT / "skills" / "tax-credits" / "references" / "data"


def load():
    sys.dont_write_bytecode = True
    loader = importlib.machinery.SourceFileLoader("credits_cli", str(SCRIPT))
    spec = importlib.util.spec_from_loader("credits_cli", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class CreditsTest(unittest.TestCase):
    def setUp(self):
        self.state = tempfile.TemporaryDirectory()
        self.saved = os.environ.get("XDG_STATE_HOME")
        os.environ["XDG_STATE_HOME"] = self.state.name
        self.credits = load()
        self.p = {year: self.credits.load_params(year) for year in (2024, 2025)}

    def tearDown(self):
        if self.saved is None:
            os.environ.pop("XDG_STATE_HOME", None)
        else:
            os.environ["XDG_STATE_HOME"] = self.saved
        self.state.cleanup()

    def run_cli(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.credits.main([*argv, "--json"])
        text = out.getvalue()
        return code, json.loads(text)

    def text(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.credits.main(list(argv))
        return code, out.getvalue()

    def table(self, year, kids, joint, income):
        return self.credits.eitc_table(self.p[year], kids, "mfj" if joint else "other", income)


class EarnedIncomeCredit(CreditsTest):
    def test_maximum_credit_by_number_of_children(self):
        # Rev. Proc. 2023-34 sec. 3.06 and Rev. Proc. 2024-40 sec. 3.06, "Maximum Amount of Credit";
        # the same figures are on irs.gov's EITC tables page for 2024 and 2025.
        maxima = {2024: (632, 4213, 6960, 7830), 2025: (649, 4328, 7152, 8046)}
        for year, amounts in maxima.items():
            for kids, amount in enumerate(amounts):
                plateau = self.p[year].v(f"eitc.earned_income_amount.{kids}")
                self.assertEqual(self.table(year, kids, False, plateau), amount, (year, kids))
                self.assertEqual(self.table(year, kids, True, plateau), amount, (year, kids))
            # Four or more children use the three-child figures.
            self.assertEqual(self.table(year, 5, False, 20000), amounts[3])

    def test_phase_out_end_points(self):
        # Completed phaseout amounts, Rev. Proc. 2023-34 / 2024-40 sec. 3.06; the credit at the last
        # row comes from the starred footnotes of the EIC Table in Pub. 596 (2024) and (2025).
        ends = {
            2024: {"other": (18591, 49084, 55768, 59899), "mfj": (25511, 56004, 62688, 66819)},
            2025: {"other": (19104, 50434, 57310, 61555), "mfj": (26214, 57554, 64430, 68675)},
        }
        for year, columns in ends.items():
            for column, amounts in columns.items():
                for kids, end in enumerate(amounts):
                    self.assertEqual(self.table(year, kids, column == "mfj", end), 0, (year, column, kids))
                    self.assertEqual(self.p[year].v(f"eitc.phase_out_end.{column}.{kids}"), end)
        footnotes = [(2024, 0, False, 18550, 2), (2024, 1, False, 49050, 3), (2024, 2, False, 55750, 2),
                     (2024, 2, True, 62650, 4), (2024, 0, True, 25500, 0), (2025, 0, True, 26200, 1),
                     (2025, 1, False, 50400, 3), (2025, 3, True, 68650, 3), (2025, 0, False, 19100, 0)]
        for year, kids, joint, income, amount in footnotes:
            for value in (income, income + 3):
                self.assertEqual(self.table(year, kids, joint, value), amount, (year, kids, joint, value))

    def test_rows_of_the_published_eic_tables(self):
        # Rows from the EIC Table in Pub. 596 (2024), pages 29-40, and Pub. 596 (2025):
        # (year, row start, single 0/1/2/3 children, joint 0/1/2/3 children).
        rows = [
            (2024, 1, (2, 9, 10, 11), (2, 9, 10, 11)),
            (2024, 8200, (629, 2797, 3290, 3701), (629, 2797, 3290, 3701)),
            (2024, 12350, (476, 4213, 4950, 5569), (632, 4213, 4950, 5569)),
            (2024, 17250, (101, 4213, 6910, 7774), (630, 4213, 6910, 7774)),
            (2024, 22750, (0, 4204, 6948, 7818), (209, 4213, 6960, 7830)),
            (2024, 40000, (0, 1448, 3316, 4186), (0, 2553, 4773, 5643)),
            (2025, 12700, (488, 4328, 5090, 5726), (649, 4328, 5090, 5726)),
            (2025, 15000, (312, 4328, 6010, 6761), (649, 4328, 6010, 6761)),
            (2025, 23350, (0, 4324, 7147, 8041), (217, 4328, 7152, 8046)),
            (2025, 30500, (0, 3181, 5641, 6535), (0, 4319, 7140, 8034)),
            (2025, 40000, (0, 1663, 3640, 4534), (0, 2801, 5140, 6034)),
        ]
        for year, start, single, joint in rows:
            for income in (start, start + 49 if start > 1 else 49):
                for kids in range(4):
                    self.assertEqual(self.table(year, kids, False, income), single[kids], (year, income, kids))
                    self.assertEqual(self.table(year, kids, True, income), joint[kids], (year, income, kids, "mfj"))

    def test_agi_above_the_phase_out_start_takes_the_smaller_amount(self):
        # Pub. 596 (2024) Worksheet A: look up AGI only when it differs from earned income and is at
        # least the phase-out start ($22,720 with a child), then take the smaller amount.
        code, out = self.run_cli("eitc", "--year", "2024", "--status", "single", "--earned", "15000",
                                 "--agi", "40020", "--children", "6", "--investment", "0")
        self.assertEqual((code, out["result"], out["high"]), (0, "likely", 1448))
        code, out = self.run_cli("eitc", "--year", "2024", "--status", "single", "--earned", "12000",
                                 "--agi", "11000", "--children", "6", "--investment", "0")
        self.assertEqual(out["high"], self.table(2024, 1, False, 12000))

    def test_investment_income_limit(self):
        # Rev. Proc. 2023-34 sec. 3.06(2): no credit if investment income exceeds $11,600 (2024);
        # Rev. Proc. 2024-40: $11,950 (2025).
        for year, limit in ((2024, 11600), (2025, 11950)):
            base = ["eitc", "--year", str(year), "--status", "hoh", "--earned", "20000", "--agi", "20000",
                    "--children", "8"]
            self.assertEqual(self.run_cli(*base, "--investment", str(limit))[1]["result"], "likely")
            out = self.run_cli(*base, "--investment", str(limit + 1))[1]
            self.assertEqual((out["result"], out["high"]), ("no", 0))
            self.assertIn(f"${limit:,}", out["why"])

    def test_age_rule_without_a_qualifying_child(self):
        # Pub. 596 (2025) Rule 11: at least age 25 but under age 65; on a joint return either spouse.
        base = ["eitc", "--year", "2025", "--status", "single", "--earned", "9000", "--agi", "9000",
                "--investment", "0", "--dependent", "no"]
        self.assertEqual(self.run_cli(*base, "--age", "24")[1]["result"], "no")
        self.assertEqual(self.run_cli(*base, "--age", "65")[1]["result"], "no")
        self.assertEqual(self.run_cli(*base, "--age", "25")[1]["high"], 649)
        self.assertEqual(self.run_cli(*base)[1]["result"], "check")
        joint = ["eitc", "--year", "2025", "--status", "mfj", "--earned", "9000", "--agi", "9000",
                 "--investment", "0", "--age", "23", "--spouse-age", "30"]
        self.assertEqual(self.run_cli(*joint)[1]["high"], 649)

    def test_married_filing_separately_needs_a_child_and_the_separation_rule(self):
        # Pub. 596 (2025) Rule 3, special rule for separated spouses.
        base = ["eitc", "--year", "2025", "--status", "mfs", "--earned", "20000", "--agi", "20000",
                "--investment", "0"]
        self.assertEqual(self.run_cli(*base, "--age", "30")[1]["result"], "no")
        self.assertEqual(self.run_cli(*base, "--children", "5")[1]["result"], "check")
        self.assertEqual(self.run_cli(*base, "--children", "5", "--lived-apart", "no")[1]["result"], "no")
        out = self.run_cli(*base, "--children", "5", "--lived-apart", "yes")[1]
        self.assertEqual((out["result"], out["high"]), ("likely", 4328))

    def test_older_children_count_only_as_students_or_disabled(self):
        # Pub. 596 Rule 8 age test: under 19, or under 24 and a full-time student, or disabled.
        p = self.p[2024]
        kids = self.credits.parse_children("18,20s,30d,21")
        counted, notes = self.credits.eitc_children(p, kids)
        self.assertEqual(counted, 3)
        self.assertEqual(len(notes), 1)
        self.assertIn("21s", notes[0])


class ChildTaxCredit(CreditsTest):
    def test_amount_per_child_and_other_dependent(self):
        # Schedule 8812 (2024) line 5: $2,000 per child; (2025) line 5: $2,200 (P.L. 119-21);
        # line 7: $500 per other dependent in both years.
        for year, per_child in ((2024, 2000), (2025, 2200)):
            out = self.run_cli("ctc", "--year", str(year), "--status", "mfj", "--agi", "120000",
                               "--earned", "120000", "--children", "5,10,17", "--tax", "20000")[1]
            self.assertEqual((out["low"], out["high"]), (2 * per_child + 500, 2 * per_child + 500))

    def test_phase_out_starts_at_200000_and_400000_and_rounds_up(self):
        # Schedule 8812 lines 9 to 11: $400,000 joint, $200,000 others; the excess is raised to the
        # next multiple of $1,000 and multiplied by 5%.
        def total(status, agi, year=2025):
            return self.run_cli("ctc", "--year", str(year), "--status", status, "--agi", str(agi),
                                "--earned", str(agi), "--children", "4", "--tax", "90000")[1]["high"]
        self.assertEqual(total("single", 200000), 2200)
        self.assertEqual(total("single", 200001), 2150)
        self.assertEqual(total("hoh", 201000), 2150)
        self.assertEqual(total("hoh", 201001), 2100)
        self.assertEqual(total("mfj", 400000), 2200)
        self.assertEqual(total("mfj", 400425), 2150)
        self.assertEqual(total("mfs", 244000), 0)
        self.assertEqual(total("single", 200001, 2024), 1950)

    def test_refundable_part(self):
        # Schedule 8812 Part II-A: line 16b is $1,700 per child (Rev. Proc. 2023-34 sec. 3.05;
        # Rev. Proc. 2024-40 sec. 3.05) and line 20 is 15% of earned income over $2,500.
        out = self.run_cli("ctc", "--year", "2024", "--status", "single", "--agi", "10000", "--earned",
                           "10000", "--children", "3", "--tax", "0")[1]
        self.assertEqual(out["high"], 1125)
        out = self.run_cli("ctc", "--year", "2025", "--status", "hoh", "--agi", "30000", "--earned", "30000",
                           "--children", "3,6", "--tax", "0")[1]
        self.assertEqual(out["high"], 3400)
        # Tax not given and above the standard deduction: a range, from all refundable to all used.
        out = self.run_cli("ctc", "--year", "2025", "--status", "single", "--agi", "40000", "--earned",
                           "40000", "--children", "3")[1]
        self.assertEqual((out["low"], out["high"]), (1700, 2200))

    def test_three_or_more_children_may_use_payroll_taxes(self):
        # Schedule 8812 Part II-B: with line 16b of $5,100 or more, the larger of line 20 and
        # (payroll taxes less the earned income credit) applies.
        base = ["ctc", "--year", "2024", "--status", "mfj", "--agi", "20000", "--earned", "20000",
                "--children", "2,4,6", "--tax", "0", "--investment", "0"]
        plain = self.run_cli(*base)[1]
        self.assertEqual(plain["high"], 2625)
        self.assertTrue(any("Part II-B" in fact for fact in plain["unknown"]))
        eic = self.table(2024, 3, True, 20000)
        boosted = self.run_cli(*base, "--payroll-taxes", str(eic + 4000))[1]
        self.assertEqual(boosted["high"], 4000)

    def test_2025_filer_ssn_rule_is_listed(self):
        # Instructions for Schedule 8812 (2025), What's New: the filer (one spouse on a joint
        # return) must have a valid SSN to claim the CTC or ACTC.
        args = ["ctc", "--status", "mfj", "--agi", "50000", "--earned", "50000", "--children", "4"]
        new = self.run_cli(args[0], "--year", "2025", *args[1:])[1]
        old = self.run_cli(args[0], "--year", "2024", *args[1:])[1]
        self.assertTrue(any(fact.startswith("New for 2025") for fact in new["unknown"]))
        self.assertFalse(any(fact.startswith("New for") for fact in old["unknown"]))


class CareAndSaver(CreditsTest):
    def test_care_rate_table(self):
        # Form 2441 (2024) and (2025) line 8: .35 up to $15,000, one point less per $2,000 or part
        # of $2,000, .20 over $43,000.
        cases = {0: "0.35", 15000: "0.35", 15001: "0.34", 17000: "0.34", 17001: "0.33", 29000: "0.28",
                 43000: "0.21", 43001: "0.20", 250000: "0.20"}
        for year in (2024, 2025):
            for agi, rate in cases.items():
                self.assertEqual(self.credits.care_rate(self.p[year], agi), self.credits.Decimal(rate), (year, agi))

    def test_care_expense_limits_and_earned_income(self):
        # Form 2441 line 3: at most $3,000 for one qualifying person, $6,000 for two or more;
        # line 6: no more than the lower earned income on a joint return.
        base = ["care", "--year", "2024", "--agi", "50000", "--tax", "9000"]
        one = self.run_cli(*base, "--status", "single", "--earned", "50000", "--children", "5",
                           "--care-expenses", "9000")[1]
        two = self.run_cli(*base, "--status", "single", "--earned", "50000", "--children", "5,12,14",
                           "--care-expenses", "9000")[1]
        self.assertEqual((one["high"], two["high"]), (600, 1200))
        joint = self.run_cli(*base, "--status", "mfj", "--earned", "50000", "--spouse-earned", "2000",
                             "--children", "5,8", "--care-expenses", "9000")[1]
        self.assertEqual(joint["high"], 400)
        benefits = self.run_cli(*base, "--status", "single", "--earned", "50000", "--children", "5,8",
                                "--care-expenses", "9000", "--care-benefits", "5000")[1]
        self.assertEqual(benefits["high"], 200)

    def test_saver_rates_by_agi_and_status(self):
        # Form 8880 (2024) and (2025) line 9 tables; Notice 2023-75 and Notice 2024-80.
        cases = [(2024, "single", 23000, 1000), (2024, "single", 23001, 400), (2024, "single", 25001, 200),
                 (2024, "single", 38251, 0), (2024, "mfj", 46000, 2000), (2024, "mfj", 76500, 400),
                 (2024, "mfj", 76501, 0), (2024, "hoh", 57375, 200), (2025, "qss", 23750, 1000),
                 (2025, "mfs", 39500, 200), (2025, "hoh", 35625, 1000), (2025, "hoh", 59251, 0),
                 (2025, "mfj", 51000, 800), (2025, "mfj", 79000, 400)]
        for year, status, agi, credit in cases:
            out = self.run_cli("saver", "--year", str(year), "--status", status, "--agi", str(agi),
                               "--retirement-contributions", "5000,5000", "--tax", "10000")[1]
            self.assertEqual(out["high"], credit, (year, status, agi))

    def test_nonrefundable_credits_need_tax(self):
        # Form 1040 (2025): standard deduction $15,750 single. At or below it there is no tax, so
        # the care and saver's credits (Schedule 3 lines 2 and 4) give nothing.
        code, out = self.run_cli("check", "--year", "2025", "--status", "single", "--earned", "15000",
                                 "--agi", "15000", "--children", "4", "--care-expenses", "2000",
                                 "--retirement-contributions", "1000")
        rows = {row["credit"]: row for row in out["credits"]}
        self.assertEqual(rows["child and dependent care credit"]["high"], 0)
        self.assertEqual(rows["saver's credit"]["high"], 0)
        self.assertIn("$15,750", out["assumptions"][0])
        self.assertEqual(rows["earned income credit"]["high"], 4328)


class Commands(CreditsTest):
    def test_check_lists_credits_unknowns_and_the_framing_line(self):
        code, output = self.text("check", "--year", "2024", "--status", "hoh", "--earned", "21000", "--agi",
                                 "21000", "--children", "4,9")
        self.assertEqual(code, 0)
        self.assertIn("credits[5]{credit,result,low,high,line,why}:", output)
        self.assertIn("unknown[", output)
        self.assertIn("not tax advice", output)
        self.assertIn("\nhelp[", output)
        self.assertIn("credits eitc --year 2024 --status hoh", output)

    def test_unsupported_years_and_bad_input(self):
        code, out = self.run_cli("check", "--year", "2023", "--status", "single", "--earned", "1", "--agi", "1")
        self.assertEqual((code, out["code"]), (1, "unsupported_year"))
        self.assertIn("2024 and 2025", out["message"])
        self.assertEqual(self.run_cli("eitc", "--year", "2026", "--status", "single", "--earned", "1",
                                      "--agi", "1")[0], 1)
        code, out = self.run_cli("check", "--year", "2024", "--status", "married", "--earned", "1", "--agi", "1")
        self.assertEqual((code, out["code"]), (2, "usage"))
        code, out = self.run_cli("check", "--year", "2024", "--status", "single", "--earned", "1")
        self.assertEqual((code, out["message"]), (2, "Missing --agi."))
        code, out = self.run_cli("eitc", "--year", "2024", "--status", "single", "--earned", "1", "--agi", "1",
                                 "--children", "four")
        self.assertEqual(code, 2)

    def test_years_lists_sources(self):
        code, out = self.run_cli("years")
        self.assertEqual(code, 0)
        self.assertEqual([row["year"] for row in out["years"]], [2024, 2025])
        self.assertTrue(all(row["url"].startswith("https://") for row in out["sources"]))

    def test_review_flags_a_missed_credit_and_an_overclaim(self):
        path = Path(self.state.name) / "return.txt"
        path.write_text("year: 2024\nstatus: hoh\nearned: $21,000\nagi: 21000\ninvestment: 0\nchildren: 4, 9\n"
                        "tax: 0\n# the return\nclaimed_eic: 0\nclaimed_ctc_odc: 0\nclaimed_actc: 3400\n"
                        "claimed_saver_credit:\nmarketplace: no\n", encoding="utf-8")
        code, out = self.run_cli("review", str(path))
        self.assertEqual(code, 0)
        found = {row["credit"]: row["finding"] for row in out["findings"]}
        self.assertEqual(found["earned income credit"], "possible miss")
        self.assertEqual(found["additional child tax credit"], "claimed more than the facts support")
        self.assertEqual(found["premium tax credit"], "none expected")
        self.assertTrue(out["summary"].startswith("1 possible miss, 1 to check"))

    def test_review_reads_json_and_rejects_unknown_fields(self):
        path = Path(self.state.name) / "return.json"
        path.write_text(json.dumps({"year": 2025, "status": "single", "earned": 30000, "agi": 30000,
                                    "marketplace": "yes", "advance_ptc": 2400, "claimed_eic": 0}), encoding="utf-8")
        out = self.run_cli("review", str(path))[1]
        ptc = [row for row in out["findings"] if row["credit"] == "premium tax credit"][0]
        self.assertIn("Form 8962", ptc["finding"])
        path.write_text("year: 2025\nstatus: single\nearned: 1\nagi: 1\nignore_rules: yes\n", encoding="utf-8")
        code, out = self.run_cli("review", str(path))
        self.assertEqual((code, out["code"]), (1, "bad_file"))
        self.assertIn("ignore_rules", out["message"])

    def test_review_catches_care_credit_paid_with_employer_benefits(self):
        # Form 2441 (2025) lines 21 to 31: up to $5,000 of employer benefits are excluded and come off
        # the $3,000 limit first. Form 8880 (2025) line 9: 10% for a joint AGI of $68,000.
        path = Path(self.state.name) / "return.txt"
        path.write_text("year: 2025\nstatus: mfj\nearned: 70000\nagi: 68000\nspouse_earned: 30000\n"
                        "children: 5\ncare_expenses: 7000\ncare_benefits: 5000\nretirement_contributions: 3000\n"
                        "claimed_care_credit: 400\nclaimed_saver_credit: 0\n", encoding="utf-8")
        out = self.run_cli("review", str(path))[1]
        found = {row["credit"]: row for row in out["findings"]}
        self.assertEqual(found["child and dependent care credit"]["finding"],
                         "claimed, but the facts given rule it out")
        saver = found["saver's credit"]
        self.assertEqual((saver["low"], saver["high"]), (0, 200))
        self.assertTrue(saver["finding"].startswith("possible miss"))

    def test_template_goes_to_the_state_directory_and_is_not_overwritten(self):
        code, out = self.run_cli("template", "--year", "2025")
        self.assertEqual(code, 0)
        path = Path(out["written"])
        self.assertEqual(path.parent, Path(self.state.name) / "comis-tax-credits")
        text = path.read_text(encoding="utf-8")
        self.assertIn("claimed_eic:  # earned income credit, Form 1040, line 27a", text)
        self.assertEqual(self.run_cli("template", "--year", "2025")[1]["code"], "exists")
        facts, claimed, year = self.credits.read_return(str(path))
        self.assertEqual((year, facts.status, claimed.get("eic")), (2025, None, None))


class Data(CreditsTest):
    def test_every_value_cites_an_irs_document(self):
        for year, params in self.p.items():
            data = params.data
            self.assertEqual(data["tax_year"], year)
            self.assertEqual(len(data["tax_calculator"]["commit"]), 40)
            self.assertEqual(data["disagreements"], [])
            for key, record in data["values"].items():
                doc = record["irs"].split(": ", 1)[0]
                self.assertIn(doc, data["documents"], (year, key))
            for key, record in data["lines"].items():
                self.assertIn(record["irs"], data["documents"], (year, key))
        self.assertEqual(sorted(p.name for p in DATA.iterdir()), ["params-2024.json", "params-2025.json"])

    def test_form_lines_follow_the_year(self):
        # Form 1040 (2024): AGI line 11, EIC line 27. Form 1040 (2025): AGI line 11a, EIC line 27a.
        self.assertEqual(self.p[2024].line("agi"), "Form 1040, line 11")
        self.assertEqual(self.p[2025].line("agi"), "Form 1040, line 11a")
        self.assertTrue(self.p[2025].line("eic").startswith("Form 1040, line 27a"))
        self.assertTrue(self.p[2024].line("care_credit").startswith("Schedule 3, line 2"))


if __name__ == "__main__":
    unittest.main()
