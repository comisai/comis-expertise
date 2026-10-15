"""Tests for the health-appeals skill's command. The command reads no
network; the store and every command run for real in a temporary state
directory. Expected dates are worked from the rule each test names."""

import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills" / "health-appeals"
SCRIPT = SKILL / "scripts" / "appeal"
DATA = SKILL / "references" / "data"


def load():
    sys.dont_write_bytecode = True
    loader = importlib.machinery.SourceFileLoader("appeal_cli", str(SCRIPT))
    spec = importlib.util.spec_from_loader("appeal_cli", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


DENIAL = """Example Health Plan
October 1, 2026

Dear user_a,

We reviewed the request for an MRI of the lumbar spine. The request is denied because it is not
medically necessary. Our nurse reviewer applied InterQual criteria and our automated review found
that you do not meet the criteria.

You may appeal this decision within 180 days. You may have the right to file a civil action under
ERISA section 502(a).
"""

RECORDS = """Visit note 2026-09-12. Patient user_a reports low back pain for 8 weeks. Physical therapy for
6 weeks did not help. Ibuprofen 600 mg was tried. Dr. Rivera recommends MRI of the lumbar spine."""

DRAFT = """user_a
Example Street

Example Health Plan, Appeals
Re: Appeal of the decision dated October 1, 2026, claim number on file

Dear appeals reviewer,

I am appealing your decision dated October 1, 2026 to deny an MRI of the lumbar spine. Your letter
says it is not medically necessary. The decision is wrong because I have had low back pain for
8 weeks and physical therapy for 6 weeks did not help. I tried Ibuprofen 600 mg. Dr. Rivera
recommends the MRI.

I ask that you reverse the denial and cover the MRI.

Sincerely,
user_a

Enclosures: denial letter, visit note
"""

BILL = """date,code,revenue,description,units,charge
2026-09-01,99285,0450,Emergency visit,1,1800.00
2026-09-01,71046,0320,Chest x-ray,1,350.00
2026-09-01,71046,0320,Chest x-ray,1,350.00
2026-09-02,,0270,Misc supplies,1,220.00
2026-09-02,J1100,0636,Dexamethasone,12,48.00
2026-09-03,,0120,Room semi-private,3,4500.00
2026-09-05,85025,0300,Blood count,1,90.00
"""


class AppealTest(unittest.TestCase):
    def setUp(self):
        self.state = tempfile.TemporaryDirectory()
        self.saved = os.environ.get("XDG_STATE_HOME")
        os.environ["XDG_STATE_HOME"] = self.state.name
        self.appeal = load()

    def tearDown(self):
        if self.saved is None:
            os.environ.pop("XDG_STATE_HOME", None)
        else:
            os.environ["XDG_STATE_HOME"] = self.saved
        self.state.cleanup()

    def run_cli(self, *argv, today="2026-10-15"):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.appeal.main(["--json", "--today", today, *argv])
        text = out.getvalue()
        return code, (json.loads(text) if text.strip().startswith("{") else text)

    def text(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.appeal.main(["--today", "2026-10-15", *argv])
        return code, out.getvalue()

    def file(self, name, content):
        path = Path(self.state.name) / name
        if isinstance(content, bytes):
            path.write_bytes(content)
        else:
            path.write_text(content, encoding="utf-8")
        return str(path)


class Deadlines(AppealTest):
    def test_employer_plan_internal_appeal_is_180_days(self):
        # 29 CFR 2560.503-1(h)(3)(i): at least 180 days after receipt of the denial.
        code, out = self.run_cli("deadline", "--plan", "employer", "--notice-date", "2026-10-01")
        self.assertEqual(code, 0)
        self.assertEqual((out["file_by"], out["days_left"]), ("2027-03-30", 166))
        self.assertIn("72 hours", out["decision"])
        self.assertEqual([lvl["level"] for lvl in out["levels"]], ["internal", "external"])

    def test_external_review_uses_the_first_day_of_the_fifth_month(self):
        # 45 CFR 147.136(d)(2)(i), the regulation's own example: a notice
        # received October 30 must be answered by March 1.
        code, out = self.run_cli("deadline", "--plan", "erisa", "--notice-date", "2026-10-30", "--level", "external")
        self.assertEqual((code, out["file_by"]), (0, "2027-03-01"))
        out = self.run_cli("deadline", "--plan", "marketplace", "--notice-date", "2026-11-15", "--level", "external")[1]
        self.assertEqual(out["file_by"], "2027-03-15")
        self.assertIn("federal floor", out["basis"])
        # North Carolina allows 120 days (NCDOI request-external-review page),
        # fewer than four months from 2026-10-01, so its date comes first.
        out = self.run_cli("deadline", "--plan", "marketplace", "--notice-date", "2026-10-01", "--level", "external",
                           "--state", "NC")[1]
        self.assertEqual((out["file_by"], out["latest_by_rule"]), ("2027-01-29", "2027-02-01"))
        # California allows 6 months (Health and Safety Code 1374.30(k)); the
        # federal four months stays the safe date.
        out = self.run_cli("deadline", "--plan", "erisa", "--notice-date", "2026-10-01", "--level", "external",
                           "--state", "CA")[1]
        self.assertEqual((out["file_by"], out["latest_by_rule"]), ("2027-02-01", "2027-04-01"))

    def test_medicare_counts_from_receipt_presumed_five_days_later(self):
        # 42 CFR 405.942(a): 120 days from receipt; (a)(1): receipt presumed
        # 5 days after the date of the notice.
        out = self.run_cli("deadline", "--plan", "original medicare", "--notice-date", "2026-10-01")[1]
        self.assertEqual((out["file_by"], out["latest_by_rule"]), ("2027-01-29", "2027-02-03"))
        # 42 CFR 422.582(b): 60 days after receipt, presumed 5 days after the
        # notice; Medicare.gov's "65 days from the date on the notice".
        out = self.run_cli("deadline", "--plan", "medicare advantage", "--notice-date", "2026-10-01")[1]
        self.assertEqual((out["file_by"], out["latest_by_rule"]), ("2026-11-30", "2026-12-05"))
        levels = {lvl["level"]: lvl["file_within"] for lvl in out["levels"]}
        self.assertIn("plan forwards", levels["ire"])

    def test_medicaid_windows(self):
        # 42 CFR 438.402(c)(2)(ii): 60 days from the date on the notice.
        out = self.run_cli("deadline", "--plan", "medicaid", "--notice-date", "2026-10-01")[1]
        self.assertEqual(out["file_by"], "2026-11-30")
        # 42 CFR 438.408(f)(2): no less than 90 days from the plan's decision.
        out = self.run_cli("deadline", "--plan", "medicaid", "--notice-date", "2026-11-01", "--level", "fair_hearing")[1]
        self.assertEqual(out["file_by"], "2027-01-30")
        # 42 CFR 431.221(d): a state limit of no more than 90 days, so only the
        # notice gives a safe date.
        out = self.run_cli("deadline", "--plan", "medicaid_ffs", "--notice-date", "2026-10-01")[1]
        self.assertEqual((out["file_by"], out["latest_by_rule"]), ("the date printed on the notice", "2026-12-30"))

    def test_fehb_six_months_ends_on_the_last_day_of_a_short_month(self):
        # 5 CFR 890.105(b)(1): 6 months from the date of the notice.
        out = self.run_cli("deadline", "--plan", "fehb", "--notice-date", "2026-08-31")[1]
        self.assertEqual((out["file_by"], out["weekday"]), ("2027-02-28", "Sunday"))
        self.assertTrue(any("Friday before" in n for n in out["notes"]))

    def test_refusals(self):
        code, out = self.run_cli("deadline", "--plan", "erisa", "--notice-date", "2025-06-01")
        self.assertEqual((code, out["code"]), (1, "not_covered"))
        code, out = self.run_cli("deadline", "--plan", "short term plan", "--notice-date", "2026-10-01")
        self.assertEqual((code, out["code"]), (2, "usage"))
        self.assertEqual(self.run_cli("deadline", "--plan", "erisa", "--notice-date", "10/01/2026")[0], 2)
        code, out = self.run_cli("deadline", "--plan", "erisa", "--notice-date", "2026-10-01", "--level", "court")
        self.assertEqual((code, out["code"]), (2, "usage"))

    def test_text_output_has_a_help_footer(self):
        code, output = self.text("deadline", "--plan", "erisa", "--notice-date", "2026-10-01", "--urgent")
        self.assertEqual(code, 0)
        self.assertTrue(output.startswith("urgent: "))
        self.assertIn("file_by: 2027-03-30", output)
        self.assertIn("help[3]:\n  appeal track add --plan erisa", output)


class Letters(AppealTest):
    def test_scan_finds_reason_plan_and_automated_review_without_echoing_the_letter(self):
        code, out = self.run_cli("scan", self.file("denial.txt", DENIAL))
        self.assertEqual(code, 0)
        self.assertEqual((out["primary"], out["plan_used"]), ("medical_necessity", "erisa"))
        self.assertEqual((out["automated_review"], out["review_vendors"]), ("medium", ["InterQual"]))
        self.assertIn("automated review", out["review_terms"])
        missing = " ".join(out["may_be_missing"])
        self.assertIn("external review", missing)
        self.assertNotIn("plan provision", missing)
        self.assertTrue(any("letter of medical necessity" in g for g in out["gather"]))
        self.assertNotIn("lumbar", json.dumps(out))
        quoted = self.run_cli("scan", self.file("denial.txt", DENIAL), "--quote")[1]
        self.assertIn("not medically necessary", quoted["quotes"][0]["sentence"])

    def test_scan_other_reasons_and_formats(self):
        cases = {
            "The provider is out-of-network and in-network providers are available.": "out_of_network",
            "No prior authorization was obtained before the service (CO-197).": "prior_authorization",
            "The benefit for this service is included in the payment for another service (CO-97).": "coding",
            "This treatment is considered experimental and investigational.": "experimental",
            "Hearing aids are not a covered benefit under your plan.": "not_covered",
        }
        for sentence, reason in cases.items():
            out = self.run_cli("scan", self.file("letter.md", "Dear user_a, " + sentence + " You may appeal."))[1]
            self.assertEqual(out["primary"], reason, sentence)
        archive = io.BytesIO()
        with zipfile.ZipFile(archive, "w") as z:
            z.writestr("word/document.xml", "<w:document><w:body><w:p><w:r><w:t>Medicare Advantage plan. "
                       "Your request is denied because it is not medically necessary.</w:t></w:r></w:p></w:body></w:document>")
        out = self.run_cli("scan", self.file("letter.docx", archive.getvalue()))[1]
        self.assertEqual((out["primary"], out["plan_used"]), ("medical_necessity", "medicare_advantage"))
        code, out = self.run_cli("scan", self.file("empty.txt", "denied"))
        self.assertEqual((code, out["code"]), (1, "too_short"))

    def test_lint_catches_invented_numbers_placeholders_and_missing_parts(self):
        records, denial = self.file("records.txt", RECORDS), self.file("denial.txt", DENIAL)
        code, out = self.run_cli("lint", self.file("ok.md", DRAFT), "--denial", denial, "--records", records)
        self.assertEqual((code, out["errors"]), (0, []))
        invented = DRAFT.replace("I tried Ibuprofen 600 mg.", "I tried Ibuprofen 600 mg and Gabapentin 300 mg for 10 weeks.")
        code, out = self.run_cli("lint", self.file("bad.md", invented), "--denial", denial, "--records", records)
        self.assertEqual(code, 1)
        self.assertIn("300 mg", out["errors"][0])
        self.assertIn("10", out["errors"][0])
        self.assertIn("Gabapentin", out["names_to_check"])
        code, out = self.run_cli("lint", self.file("gaps.md", "Dear {{NAME}}, <Owner's name> 123-45-6789"))
        self.assertEqual(code, 1)
        self.assertIn("unfilled placeholders", out["errors"])
        self.assertTrue(any("Social Security" in e for e in out["errors"]))
        self.assertTrue(any("signature" in e for e in out["errors"]))
        risky = self.file("risky.md", DRAFT.replace("I ask that", "This is fraud. I ask that"))
        out = self.run_cli("lint", risky, "--denial", denial, "--records", records)[1]
        self.assertTrue(any("fraud" in w for w in out["warnings"]))


class Laws(AppealTest):
    def test_citations_follow_plan_state_and_date(self):
        # CMS-0057-F's prior authorization duties apply from 2026-01-01
        # (CMS fact sheet, 2024-01-17) and do not reach employer plans.
        out = self.run_cli("citations", "--plan", "medicare_advantage", "--topic", "prior-authorization", "--on", "2026-03-01")[1]
        self.assertEqual([law["law"] for law in out["laws"]][:1],
                         ["CMS Interoperability and Prior Authorization Final Rule (CMS-0057-F)"])
        out = self.run_cli("citations", "--plan", "medicare_advantage", "--topic", "prior-authorization", "--on", "2025-12-31")[1]
        self.assertEqual(out["laws"], [])
        self.assertEqual(out["not_yet_in_force"][0]["in_force_from"], "2026-01-01")
        employer = self.run_cli("citations", "--plan", "erisa")[1]
        names = [law["law"] for law in employer["laws"]]
        self.assertIn("ERISA claims procedure rule", names)
        self.assertNotIn("CMS Interoperability and Prior Authorization Final Rule (CMS-0057-F)", names)
        self.assertTrue(any("self-funded" in n for n in employer["notes"]))
        self.assertEqual(self.run_cli("citations", "--topic", "astrology")[0], 2)

    def test_state_laws_are_citable_only_once_in_force(self):
        laws = json.loads((DATA / "citations.json").read_text())["laws"]
        dated = [law for law in laws if law["jurisdiction"] != "US" and law.get("in_force_from")]
        self.assertTrue(dated, "the data should hold dated state laws")
        law = max(dated, key=lambda item: item["in_force_from"])
        start = self.appeal.date.fromisoformat(law["in_force_from"])
        before = (start - self.appeal.timedelta(days=1)).isoformat()
        out = self.run_cli("citations", "--state", law["jurisdiction"], "--on", before)[1]
        self.assertNotIn(law["name"], [row["law"] for row in out["laws"]])
        self.assertIn(law["name"], [row["law"] for row in out["not_yet_in_force"]])
        out = self.run_cli("citations", "--state", law["jurisdiction"], "--on", law["in_force_from"])[1]
        self.assertIn(law["name"], [row["law"] for row in out["laws"]])

    def test_regulator_by_code_or_name_and_federal_route(self):
        code, out = self.run_cli("regulator", "ca", "--plan", "erisa")
        self.assertEqual(code, 0)
        self.assertEqual(out["state"], "California (CA)")
        self.assertIn("Department of Labor", out["route"])
        self.assertTrue(out["insurance_department"]["phone"])
        self.assertEqual(self.run_cli("regulator", "New York")[1]["state"], "New York (NY)")
        self.assertEqual(self.run_cli("regulator", "District of Columbia")[1]["state"], "District of Columbia (DC)")
        federal = self.run_cli("regulator", "US")[1]
        self.assertIn("1-866-444-3272", [row["phone"] for row in federal["federal"]])
        self.assertEqual(self.run_cli("regulator", "Ontario")[0], 2)


class Bills(AppealTest):
    def test_bill_audit_finds_the_classic_errors(self):
        code, out = self.run_cli("bill", self.file("bill.csv", BILL), "--from", "2026-09-01", "--to", "2026-09-03",
                                 "--total", "7400.00")
        self.assertEqual(code, 0)
        checks = {(f["line"], f["check"]) for f in out["findings"]}
        self.assertTrue({(2, "high level"), (4, "duplicate"), (5, "vague line"), (7, "room days"),
                         (8, "outside the stay")} <= checks)
        self.assertNotIn((6, "units"), checks)  # drug units are counted in doses
        self.assertIn("7358.00", out["total_check"])
        text = self.file("bill.txt", "09/01/2026 99213 Office visit 1 150.00\n09/01/2026 99213 Office visit 1 175.00\n")
        out = self.run_cli("bill", text)[1]
        self.assertTrue(any(f["check"] == "same code twice" for f in out["findings"]))
        self.assertTrue(any(f["check"] == "price differs" for f in out["findings"]))
        self.assertIn("summary bill", self.run_cli("bill", self.file("summary.txt", "Balance due 1200.00\n"))[1]["itemized"])

    def test_charity_care_and_dispute_dates(self):
        # 26 CFR 1.501(r)-1(b)(3): applications accepted for 240 days after the
        # first post-discharge statement; 1.501(r)-6(c)(3)(i): no extraordinary
        # collection actions for 120 days. 45 CFR 149.620: a bill at least $400
        # over the estimate may be disputed within 120 days of the first bill.
        out = self.run_cli("bill", self.file("bill.csv", BILL), "--first-statement", "2026-09-20",
                           "--gfe", "6000", "--bill-date", "2026-09-20")[1]
        self.assertEqual((out["charity_care"]["apply_by"], out["charity_care"]["no_collections_before"]),
                         ("2027-05-18", "2027-01-18"))
        self.assertEqual(out["no_surprises"]["dispute_by"], "2027-01-18")
        under = self.run_cli("bill", self.file("bill.csv", BILL), "--gfe", "7000")[1]
        self.assertIn("under the 400 threshold", under["no_surprises"]["good_faith_estimate"])


class Tracker(AppealTest):
    def test_a_denial_moves_through_its_levels(self):
        code, out = self.run_cli("track", "add", "--plan", "erisa", "--notice-date", "2026-10-01",
                                 "--label", "MRI denial", "--service", "pre")
        self.assertEqual((code, out["next"][0]["due"]), (0, "2027-03-30"))
        case = str(out["case"])
        out = self.run_cli("track", "log", case, "filed", "--on", "2026-10-20")[1]
        self.assertEqual(out["next"][0]["due"], "2026-11-19")  # pre-service appeal: 30 days
        late = self.run_cli("due", today="2026-11-25")[1]
        self.assertEqual(late["summary"], "1 item due within 30 days, 1 overdue")
        self.assertIn("2560.503-1(l)", late["due"][0]["action"])
        self.assertEqual(self.run_cli("track", "log", case, "filed")[1]["code"], "bad_order")
        out = self.run_cli("track", "log", case, "decision", "--outcome", "upheld", "--on", "2026-11-30")[1]
        self.assertEqual(out["next"][0], {"due": "2027-03-30", "action": "file the independent external review"})
        self.run_cli("track", "log", case, "filed", "--on", "2026-12-10")
        self.run_cli("track", "log", case, "decision", "--outcome", "overturned", "--on", "2027-01-15")
        shown = self.run_cli("track", "show", case)[1]
        self.assertIn("overturned", shown["next"][0]["action"])
        self.assertEqual(self.run_cli("track", "close", case, "--outcome", "won")[1]["status"], "closed")
        self.assertEqual(self.run_cli("track", "list")[1]["summary"], "0 open cases")

    def test_printed_deadlines_forwarded_levels_and_label_privacy(self):
        out = self.run_cli("track", "add", "--plan", "medicaid_ffs", "--notice-date", "2026-10-01", "--label", "home care")[1]
        case = str(out["case"])
        self.assertIn("date printed on the notice", out["next"][0]["action"])
        out = self.run_cli("track", "log", case, "deadline", "--on", "2026-10-31")[1]
        self.assertEqual(out["next"][0]["due"], "2026-10-31")
        ma = str(self.run_cli("track", "add", "--plan", "ma", "--notice-date", "2026-10-01", "--label", "scan")[1]["case"])
        self.run_cli("track", "log", ma, "filed", "--on", "2026-10-05")
        out = self.run_cli("track", "log", ma, "decision", "--outcome", "upheld", "--on", "2026-11-01")[1]
        self.assertIn("independent review entity", out["next"][0]["action"])
        self.assertEqual(self.run_cli("track", "log", ma, "filed")[1]["code"], "bad_order")
        code, out = self.run_cli("track", "add", "--plan", "erisa", "--notice-date", "2026-10-01",
                                 "--label", "member 123456789")
        self.assertEqual((code, out["code"]), (2, "usage"))
        bill = self.run_cli("track", "add", "--bill", "--notice-date", "2026-09-20", "--label", "ER bill")[1]
        self.assertEqual(bill["next"][0], {"due": "2027-05-18",
                                           "action": "charity-care application window closes (nonprofit hospital)"})


class Data(AppealTest):
    def test_every_rule_names_its_source(self):
        plans = json.loads((DATA / "plans.json").read_text())
        for key, plan in plans["plans"].items():
            for level in plan["levels"]:
                self.assertTrue(level["source"]["cite"] and level["source"]["url"].startswith("https://"), (key, level["id"]))
                self.assertIn(level.get("from", "notice"), ("notice", "receipt", "mailing"))
            for element in plan["notice_must_include"]:
                self.assertIn(element, self.appeal.NOTICE_CHECKS)
        for law in json.loads((DATA / "citations.json").read_text())["laws"]:
            self.assertTrue(law["source"]["cite"] and law["source"]["url"].startswith("https://"), law["id"])
            if law["in_force_from"]:
                self.appeal.date.fromisoformat(law["in_force_from"])
        bills = json.loads((DATA / "bills.json").read_text())
        for section in ("charity_care", "no_surprises", "debt", "records"):
            for name, item in bills[section].items():
                if isinstance(item, dict) and "value" in item:
                    self.assertTrue(item["cite"], (section, name))
        reasons = json.loads((DATA / "reasons.json").read_text())["reasons"]
        self.assertEqual(set(reasons), set(self.appeal.REASONS))
        states = json.loads((DATA / "states.json").read_text())["states"]
        self.assertEqual(set(states), set(self.appeal.STATE_NAMES))

    def test_the_command_has_no_network_client(self):
        source = SCRIPT.read_text()
        for word in ("urllib.request", "http.client", "socket"):
            self.assertNotIn(word, source)


if __name__ == "__main__":
    unittest.main()
