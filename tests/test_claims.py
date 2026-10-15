"""Tests for the claims skill's command. Network reads are replaced by
fakes; the store and every command run for real in a temporary state
directory. Expected dates are worked by hand from the rule each test names."""

import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills" / "claims"
SCRIPT = SKILL / "scripts" / "claim"
DATA = SKILL / "references" / "data"


def load():
    sys.dont_write_bytecode = True
    loader = importlib.machinery.SourceFileLoader("claim_cli", str(SCRIPT))
    spec = importlib.util.spec_from_loader("claim_cli", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


def declaration(number, county_code, area, declared, ih=True, last=None, kind="DR", state="FL"):
    return {"femaDeclarationString": f"{kind}-{number}-{state}", "disasterNumber": number, "declarationType": kind,
            "declarationDate": f"{declared}T00:00:00.000Z", "incidentType": "Hurricane",
            "declarationTitle": "HURRICANE EXAMPLE", "ihProgramDeclared": ih, "iaProgramDeclared": False,
            "designatedArea": area, "fipsCountyCode": county_code, "incidentBeginDate": None,
            "incidentEndDate": None, "lastIAFilingDate": f"{last}T00:00:00.000Z" if last else None}


class ClaimTest(unittest.TestCase):
    def setUp(self):
        self.state = tempfile.TemporaryDirectory()
        self.saved = os.environ.get("XDG_STATE_HOME")
        os.environ["XDG_STATE_HOME"] = self.state.name
        self.claim = load()
        self.requests = []
        self.answer = {}
        self.claim.get_json = self.fake_get_json

    def tearDown(self):
        if self.saved is None:
            os.environ.pop("XDG_STATE_HOME", None)
        else:
            os.environ["XDG_STATE_HOME"] = self.saved
        self.state.cleanup()

    def fake_get_json(self, url, timeout=30.0, headers=None):
        self.requests.append((url, headers or {}))
        return self.answer

    def run_cli(self, *argv, today="2026-10-15"):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.claim.main(["--json", "--today", today, *argv])
        text = out.getvalue()
        return code, (json.loads(text) if text.strip().startswith("{") else text)

    def text(self, *argv, today="2026-10-15"):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.claim.main(["--today", today, *argv])
        return code, out.getvalue()

    def path(self, name, content=None):
        path = Path(self.state.name) / name
        if content is not None:
            path.write_text(content, encoding="utf-8")
        return str(path)

    def clocks(self, out):
        return {row["rule"]: row for row in out["clocks"]}


class Clocks(ClaimTest):
    def test_california_acknowledge_and_decide(self):
        # 10 CCR 2695.5(e): 15 calendar days after notice; 2695.7(b): 40
        # calendar days after proof of claim.
        code, out = self.run_cli("clock", "--state", "CA", "--notice", "2026-09-01", "--proof", "2026-09-20")
        self.assertEqual(code, 0)
        rows = self.clocks(out)
        self.assertEqual((rows["ca-acknowledge"]["due"], rows["ca-acknowledge"]["status"]), ("2026-09-16", "overdue"))
        self.assertEqual((rows["ca-decide"]["due"], rows["ca-decide"]["status"]), ("2026-10-30", "open"))
        self.assertEqual(rows["ca-decide"]["cite"], "10 CCR 2695.7(b), (b)(1) and (c)(1)")

    def test_texas_business_days_skip_texas_holidays(self):
        # Tex. Ins. Code 542.056(a): 15th business day; 542.051(1) excludes
        # holidays recognized by Texas, and Gov't Code 662.003(b)(6) makes the
        # Friday after Thanksgiving (2026-11-27) one, so the count reaches
        # December 15, not the federal-holiday answer of December 14.
        code, out = self.run_cli("clock", "--state", "TX", "--notice", "2026-11-18", "--proof", "2026-11-20",
                                 today="2026-12-16")
        rows = self.clocks(out)
        self.assertEqual(rows["tx-decide"]["due"], "2026-12-15")
        self.assertEqual(rows["tx-acknowledge"]["due"], "2026-12-03")  # 542.055(a): the 15th day
        # 542.059(b): a declared catastrophe adds 15 days to each deadline.
        out = self.run_cli("clock", "--state", "TX", "--proof", "2026-11-20", "--emergency", today="2026-12-16")[1]
        self.assertEqual(self.clocks(out)["tx-decide"]["due"], "2026-12-30")
        # 542.056(d): after a timely more-time notice, decide by the 45th day.
        out = self.run_cli("clock", "--state", "TX", "--proof", "2026-11-20", "--more-time", "2026-12-01",
                           today="2026-12-02")[1]
        rows = self.clocks(out)
        self.assertEqual(rows["tx-decide"]["status"], "extended")
        self.assertEqual(rows["tx-decide-extended"]["due"], "2027-01-15")

    def test_new_york_business_days_skip_election_and_veterans_day(self):
        # 11 NYCRR 216.4(a): 15 business days; 216.1(d) and General
        # Construction Law 24: general election day 2026-11-03 and Veterans
        # Day 2026-11-11 are not business days.
        out = self.run_cli("clock", "--state", "NY", "--notice", "2026-10-30", today="2026-11-02")[1]
        self.assertEqual(self.clocks(out)["ny-acknowledge"]["due"], "2026-11-24")
        # 216.6(c): more-time letters every 90 days from the first one.
        out = self.run_cli("clock", "--state", "NY", "--proof", "2026-11-20", "--more-time", "2026-12-01",
                           today="2026-12-02")[1]
        self.assertEqual(self.clocks(out)["ny-status"]["due"], "2027-03-01")

    def test_florida_owner_and_insurer_deadlines(self):
        # Fla. Stat. 627.70131(1)(a): 7 days; (7)(a): 60 days from notice;
        # 627.70132(2): notice within 1 year of the loss, supplements in 18 months.
        out = self.run_cli("clock", "--state", "FL", "--loss", "2026-08-10", "--notice", "2026-08-11")[1]
        rows = self.clocks(out)
        self.assertEqual(rows["fl-acknowledge"]["due"], "2026-08-18")
        self.assertEqual(rows["fl-pay-or-deny"]["due"], "2026-10-10")
        self.assertEqual((rows["fl-notice"]["due"], rows["fl-notice"]["status"]), ("2027-08-10", "met"))
        self.assertEqual(rows["fl-supplement"]["due"], "2028-02-10")
        self.assertEqual(rows["fl-suit"]["due"], "2031-08-10")  # 95.11(2)(e): five years

    def test_uncovered_state_and_uncovered_dates_are_refused(self):
        code, out = self.run_cli("clock", "--state", "OH", "--notice", "2026-10-01")
        self.assertEqual((code, out["code"]), (1, "state_not_covered"))
        self.assertIn("insurance department", out["message"])
        self.assertIn("content.naic.org", out["message"])
        code, out = self.run_cli("clock", "--state", "CA", "--notice", "2024-03-01")
        self.assertEqual((code, out["code"]), (1, "unsupported_date"))
        code, out = self.run_cli("clock", "--notice", "2026-10-01")
        self.assertEqual((code, out["code"]), (2, "usage"))
        # The clock plans ahead (2695.5(e): 15 days), but the diary takes no future events.
        self.assertEqual(self.clocks(self.run_cli("clock", "--state", "CA", "--notice", "2026-10-20")[1])
                         ["ca-acknowledge"]["due"], "2026-11-04")
        n = str(self.run_cli("open", "--label", "a", "--state", "CA", "--loss-date", "2026-10-01")[1]["claim"])
        code, out = self.run_cli("log", n, "notice", "--on", "2026-10-20")
        self.assertEqual((code, out["code"]), (2, "usage"))

    def test_california_state_of_emergency_rules(self):
        # Ins. Code 2051.5(b)(3) (from 2026-01-01): no proof of loss before 100
        # days; 2071: suit within 24 months; 10103.7(b): 60 percent of the
        # contents limit, capped at $350,000.
        out = self.run_cli("clock", "--state", "CA", "--loss", "2026-01-08", "--notice", "2026-01-10",
                           "--emergency", "--contents-limit", "200000")[1]
        rows = self.clocks(out)
        self.assertNotIn("ca-proof-of-loss", rows)
        self.assertEqual(rows["ca-proof-of-loss-emergency"]["due"], "2026-04-18")
        self.assertEqual(rows["ca-suit-emergency"]["due"], "2028-01-08")
        self.assertEqual(rows["ca-ale-emergency"]["due"], "2028-01-08")
        advance = {a["rule"]: a for a in out["also"]}["ca-contents-advance"]
        self.assertEqual(advance["amount"], 120000.0)
        out = self.run_cli("clock", "--state", "CA", "--loss", "2026-01-08", "--emergency",
                           "--contents-limit", "800000")[1]
        self.assertEqual({a["rule"]: a for a in out["also"]}["ca-contents-advance"]["amount"], 350000.0)
        # A 2025 loss predates the amended 2051.5 and 10103.7: the 60-day
        # standard-form proof of loss applies and no contents advance is listed.
        out = self.run_cli("clock", "--state", "CA", "--loss", "2025-01-08", "--emergency",
                           "--contents-limit", "200000")[1]
        rows = self.clocks(out)
        self.assertEqual(rows["ca-proof-of-loss"]["due"], "2025-03-09")
        self.assertNotIn("ca-contents-advance", {a["rule"] for a in out["also"]})

    def test_flood_policy_follows_federal_rules(self):
        # SFIP Dwelling Form VII.G.4: proof of loss within 60 days of the loss;
        # 44 CFR 62.20(e)(1): appeal within 60 days of the denial; VII.O: suit
        # within one year of the written denial.
        out = self.run_cli("clock", "--kind", "flood", "--loss", "2026-09-10", "--proof", "2026-10-01",
                           "--denied", "2026-10-10")[1]
        rows = self.clocks(out)
        self.assertEqual((rows["nfip-proof-of-loss"]["due"], rows["nfip-proof-of-loss"]["status"]),
                         ("2026-11-09", "met"))
        self.assertEqual(rows["nfip-appeal"]["due"], "2026-12-09")
        self.assertEqual(rows["nfip-suit"]["due"], "2027-10-10")
        self.assertEqual(rows["nfip-loss-payable"]["due"], "2026-11-30")


class Tracker(ClaimTest):
    def open_claim(self, *extra, state="CA", loss="2026-08-28"):
        code, out = self.run_cli("open", "--label", "kitchen fire", "--state", state, "--loss-date", loss, *extra)
        self.assertEqual(code, 0)
        return str(out["claim"])

    def test_status_letters_repeat_and_late_answers_are_recorded(self):
        n = self.open_claim()
        for event, on in (("notice", "2026-09-01"), ("acknowledged", "2026-09-20"), ("proof", "2026-09-05"),
                          ("more-time", "2026-10-01"), ("status-letter", "2026-10-30")):
            self.assertEqual(self.run_cli("log", n, event, "--on", on, today="2026-11-05")[0], 0)
        out = self.run_cli("show", n, today="2026-11-05")[1]
        rows = self.clocks(out)
        self.assertEqual((rows["ca-acknowledge"]["status"], rows["ca-acknowledge"]["due"]), ("late", "2026-09-16"))
        self.assertEqual(rows["ca-decide"]["status"], "extended")
        # 10 CCR 2695.7(c)(1): every 30 days after the first notice; one
        # letter sent, so the next is due 60 days after 2026-10-01.
        self.assertEqual((rows["ca-status"]["due"], rows["ca-status"]["status"]), ("2026-11-30", "open"))
        self.run_cli("log", n, "denied", "--on", "2026-11-04", today="2026-11-05")
        rows = self.clocks(self.run_cli("show", n, today="2026-11-05")[1])
        self.assertNotIn("ca-status", rows)

    def test_due_lists_overdue_insurer_clocks_and_uncovered_states(self):
        n = self.open_claim(state="FL", loss="2026-08-10")
        self.run_cli("log", n, "notice", "--on", "2026-08-11")
        code, out = self.run_cli("open", "--label", "roof", "--state", "OH", "--loss-date", "2026-09-01")
        self.assertIn("No verified clocks for OH", out["warning"])
        out = self.run_cli("due", "--within", "30")[1]
        # Fla. Stat. 627.70131(1)(a) and (7)(a): 7 and 60 days from notice.
        self.assertIn("2 overdue", out["summary"])
        self.assertEqual([r["due"] for r in out["due"]], ["2026-08-18", "2026-10-10"])
        self.assertTrue(any("no verified clocks for OH" in note for note in out["notes"]))
        code, out = self.run_cli("log", n, "teleported", "--on", "2026-09-01")
        self.assertEqual((code, out["code"]), (2, "usage"))

    def test_inventory_totals_are_exact_and_csv_import_maps_headers(self):
        n = self.open_claim()
        self.run_cli("item", "add", n, "--room", "kitchen", "--desc", "Mugs", "--qty", "3", "--cost", "19.99",
                     "--proof", "receipt")
        self.run_cli("item", "add", n, "--room", "kitchen", "--desc", "Plates", "--qty", "12", "--cost", "8.50",
                     "--acv", "60")
        csv_file = self.path("inv.csv", 'room,item,quantity,cost,proof\nliving room,Sofa,1,"$1,450.10",photo\n'
                                        "living room,Lamp,2,0.10,\nbedroom,,1,30,\n")
        code, out = self.run_cli("item", "import", n, csv_file)
        self.assertEqual((out["imported"], len(out["skipped"])), (2, 1))
        out = self.run_cli("items", n)[1]
        # 3 x 19.99 + 12 x 8.50 + 1,450.10 + 2 x 0.10 = 59.97 + 102.00 + 1450.10 + 0.20
        self.assertEqual(out["totals"]["replacement"], 1612.27)
        self.assertEqual(out["totals"]["value_with_proof"], 1510.07)
        self.assertEqual(out["totals"]["depreciation_on_acv_lines"], 42.0)
        self.assertEqual({r["room"]: r["replacement"] for r in out["rooms"]}, {"kitchen": 161.97, "living room": 1450.3})
        code, out = self.run_cli("item", "add", n, "--room", "kitchen", "--desc", "Pan", "--cost", "-5")
        self.assertEqual((code, out["code"]), (2, "usage"))
        exported = self.path("out.csv")
        self.run_cli("export", n, "--out", exported)
        self.assertIn("TOTAL,,18,,1612.27", Path(exported).read_text())

    def test_living_expenses_are_net_of_normal_costs(self):
        n = self.open_claim("--ale-limit", "1000")
        self.run_cli("ale", "add", n, "--on", "2026-09-01", "--category", "lodging", "--amount", "189.99",
                     "--receipt")
        self.run_cli("ale", "add", n, "--on", "2026-09-02", "--category", "meals", "--amount", "64.20",
                     "--normal", "25.00")
        out = self.run_cli("ale", "list", n)[1]
        self.assertEqual(out["totals"], {"spent": 254.19, "normal_costs": 25.0, "net_additional": 229.19,
                                         "limit": 1000.0, "left_under_limit": 770.81})
        self.assertIn("1 without a receipt", out["summary"])
        code, out = self.run_cli("ale", "add", n, "--category", "yacht", "--amount", "5")
        self.assertEqual((code, out["code"]), (2, "usage"))

    def test_compare_saves_figures_and_computes_the_gap(self):
        n = self.open_claim()
        self.run_cli("item", "add", n, "--room", "kitchen", "--desc", "Range", "--cost", "1971")
        out = self.run_cli("compare", n, "--offer", "1500", "--estimate", "4200", "--deductible", "500")[1]
        self.assertEqual(out["documented"]["after_deductible"], 5671.0)
        self.assertEqual((out["gap"], out["gap_share"]), (4171.0, "73.5%"))
        out = self.run_cli("compare", n, "--offer", "2000")[1]  # estimate and deductible were saved
        self.assertEqual(out["gap"], 3671.0)


class Letters(ClaimTest):
    def setUp(self):
        super().setUp()
        self.n = str(self.run_cli("open", "--label", "fire", "--state", "FL", "--loss-date", "2026-08-10")[1]["claim"])
        self.run_cli("log", self.n, "notice", "--on", "2026-08-11")
        self.run_cli("log", self.n, "acknowledged", "--on", "2026-08-20")

    def test_status_letter_cites_overdue_rules_and_lint_gates_it(self):
        draft = self.path("status.txt")
        code, out = self.run_cli("letter", self.n, "--kind", "status", "--out", draft)
        self.assertEqual(code, 0)
        self.assertIn("policy number", out["fields_to_fill"])
        text = Path(draft).read_text()
        self.assertIn("Under Fla. Stat. 627.70131(7)(a) and (8), the insurer must pay or deny the claim", text)
        self.assertIn("that was due on October 10, 2026", text)
        code, out = self.run_cli("lint", draft, "--case", self.n)
        self.assertEqual((code, out["ok"]), (1, False))
        self.assertIn("unfilled placeholders", out["errors"])
        filled = text
        for field, value in (("your name", "user_a"), ("your address", "1 Example Street"),
                             ("your phone or email", "user_a@example.com"), ("insurer name", "Example Mutual"),
                             ("claim number", "C-1"), ("policy number", "P-1")):
            filled = filled.replace("{{ " + field + " }}", value)
        ready = self.path("ready.txt", filled)
        code, out = self.run_cli("lint", ready, "--case", self.n)
        self.assertEqual((code, out["ok"]), (0, True), out)
        risky = self.path("risky.txt", filled + "\nYou owe me $9,999.00. This is bad faith.\n")
        code, out = self.run_cli("lint", risky, "--case", self.n)
        self.assertEqual(code, 1)
        self.assertIn("$9,999.00", out["errors"][0])
        self.assertTrue(any("bad faith" in w for w in out["warnings"]))

    def test_supplement_dispute_and_complaint_drafts(self):
        self.run_cli("item", "add", self.n, "--room", "kitchen", "--desc", "Range", "--cost", "1200",
                     today="2026-09-01")
        self.run_cli("item", "add", self.n, "--room", "garage", "--desc", "Shop vac", "--cost", "119.99",
                     today="2026-10-10")
        supplement = self.path("supplement.txt")
        self.run_cli("letter", self.n, "--kind", "supplement", "--since", "2026-10-01", "--out", supplement)
        text = Path(supplement).read_text()
        self.assertIn("garage: Shop vac, quantity 1, replacement cost $119.99", text)
        self.assertNotIn("Range", text)
        self.assertIn("within 60 days after notice of a supplemental claim", text)
        dispute = self.path("dispute.txt")
        self.run_cli("letter", self.n, "--kind", "dispute", "--offer", "800", "--deductible", "250", "--out", dispute)
        text = Path(dispute).read_text()
        self.assertIn("I do not agree with your offer of $800.00", text)
        self.assertIn("That comes to $1,069.99, which is $269.99 more than your offer.", text)
        self.assertNotIn("bad faith", text.lower())
        complaint = self.path("complaint.txt")
        self.run_cli("letter", self.n, "--kind", "complaint", "--out", complaint)
        text = Path(complaint).read_text()
        self.assertIn("Complaint to the Florida Department of Financial Services", text)
        self.assertIn("due August 18, 2026, done August 20, 2026", text)
        self.assertIn("https://www.myfloridacfo.com/division/consumers", text)
        code, out = self.run_cli("letter", self.n, "--kind", "status", "--out", complaint)
        self.assertEqual((code, out["code"]), (1, "exists"))


class Fema(ClaimTest):
    def test_deadlines_follow_44_cfr_206(self):
        # 206.112(a): 60 days after the declaration; 206.115(a): appeal within
        # 60 days of the decision; 91 FR 61429: $44,800 for FY2026 declarations.
        out = self.run_cli("fema", "deadlines", "--declared", "2026-09-01", "--decision", "2026-10-01")[1]
        rows = self.clocks(out)
        self.assertEqual(rows["fema-registration"]["due"], "2026-10-31")
        self.assertEqual(rows["fema-appeal"]["due"], "2026-11-30")
        self.assertEqual(out["ihp_maximum"]["housing"], 44800)
        # FEMA's listed date wins; late registration appears only after it.
        out = self.run_cli("fema", "deadlines", "--declared", "2024-10-11", "--fema-deadline", "2025-01-07",
                           today="2025-01-20")[1]
        rows = self.clocks(out)
        self.assertEqual(rows["fema-registration"]["due"], "2025-01-07")
        self.assertEqual(rows["fema-late-registration"]["due"], "2025-03-08")  # 206.112(d)
        self.assertEqual(out["ihp_maximum"]["other_needs"], 43600)  # 89 FR 84923
        out = self.run_cli("fema", "deadlines", "--declared", "2026-10-02")[1]
        self.assertIn("not published", out["ihp_maximum"])

    def test_check_matches_county_and_statewide_and_credits_openfema(self):
        self.answer = {"metadata": {}, "DisasterDeclarationsSummaries": [
            declaration(4999, "057", "Hillsborough (County)", "2026-09-20", last="2026-12-01"),
            declaration(4999, "103", "Pinellas (County)", "2026-09-20", last="2026-12-01"),
            declaration(4998, "000", "Statewide", "2026-09-10", ih=False, kind="EM"),
            declaration(4997, "057", "Hillsborough (County)", "2026-08-01"),
        ]}
        code, out = self.run_cli("fema", "check", "--state", "FL", "--county", "Hillsborough County")
        self.assertEqual(code, 0)
        rows = {r["declaration"]: r for r in out["declarations"]}
        self.assertEqual(set(rows), {"DR-4999-FL", "EM-4998-FL", "DR-4997-FL"})
        self.assertEqual((rows["DR-4999-FL"]["apply_by"], rows["DR-4999-FL"]["days_left"]), ("2026-12-01", 47))
        self.assertEqual(rows["DR-4997-FL"]["apply_by"], "2026-09-30")  # 60 days, no listed date
        self.assertEqual((rows["EM-4998-FL"]["apply_by"], rows["EM-4998-FL"]["area"]), ("", "statewide"))
        self.assertIn("not endorsed by FEMA", out["credit"])
        url, _ = self.requests[0]
        self.assertTrue(url.startswith("https://www.fema.gov/api/open/v2/DisasterDeclarationsSummaries?"))
        self.assertIn("state%20eq%20%27FL%27", url)
        self.answer["metadata"] = {"DeprecationInformation": {"depDate": "2027-01-01T00:00:00.000Z",
                                                              "depWebMessage": "A newer version exists."}}
        out = self.run_cli("fema", "check", "--state", "FL", "--fips", "057")[1]
        self.assertIn("deprecated", out["warning"])
        code, out = self.run_cli("fema", "check", "--state", "Florida")
        self.assertEqual((code, out["code"]), (2, "usage"))

    def test_alerts_sort_by_severity_and_send_the_accept_header(self):
        self.answer = {"features": [
            {"properties": {"event": "Flood Watch", "severity": "Moderate", "headline": "Flood Watch for example"}},
            {"properties": {"event": "Hurricane Warning", "severity": "Extreme", "headline": "Hurricane Warning"}}]}
        out = self.run_cli("alerts", "--point", "29.76,-95.37")[1]
        self.assertEqual([a["event"] for a in out["alerts"]], ["Hurricane Warning", "Flood Watch"])
        url, headers = self.requests[0]
        self.assertTrue(url.startswith("https://api.weather.gov/alerts/active?point=29.7600%2C-95.3700"))
        self.assertEqual(headers, {"Accept": "application/geo+json"})
        self.answer = {"features": []}
        self.assertEqual(self.run_cli("alerts", "--state", "TX")[1]["alerts"], "no active alerts")
        code, out = self.run_cli("alerts", "--state", "TX", "--point", "1,1")
        self.assertEqual((code, out["code"]), (2, "usage"))


class Output(ClaimTest):
    def test_toon_help_footer_usage_errors_and_readiness(self):
        code, text = self.text("ready", "--people", "3", "--days", "5")
        self.assertEqual(code, 0)
        self.assertIn("gallons: 15", text)  # Ready.gov: one gallon per person per day
        self.assertIn("help[2]:\n  claim template inventory", text)
        self.assertNotIn("pet food", text)
        code, text = self.text("show", "nine")
        self.assertEqual(code, 2)
        self.assertIn("code: usage", text)
        code, out = self.run_cli("show", "9")
        self.assertEqual((code, out["code"]), (1, "not_found"))
        code, text = self.text("states")
        self.assertIn("states[4]{state,name,regulator,counting,complaint,phone}:", text)

    def test_rule_files_are_sourced_and_holidays_match_the_statutes(self):
        events = set(self.claim.EVENTS) | {"loss", "declared", "registration_end"}
        for name in ("insurer-clocks", "federal"):
            rules = self.claim.rules(name)
            self.assertEqual((rules.checked, str(rules.start), str(rules.end)), ("2026-10-15", "2024-07-01", "2027-12-31"))
            for rule in rules.rules:
                self.assertTrue(rule["source"]["url"].startswith("https://"), rule["id"])
                self.assertLessEqual(set(rule.get("trigger", [])) | set(rule.get("done_by", [])), events, rule["id"])
        clocks = self.claim.rules("insurer-clocks").data
        self.assertEqual({r["state"] for r in clocks["rules"]}, set(clocks["states"]))
        texas = clocks["holidays"]["TX"]["dates"]
        # Gov't Code 662.003(b): Texas Independence Day and the Friday after
        # Thanksgiving; Columbus Day is not a Texas holiday.
        self.assertIn("2026-03-02", texas)
        self.assertIn("2026-11-27", texas)
        self.assertNotIn("2026-10-12", texas)
        new_york = clocks["holidays"]["NY"]["dates"]
        for year in (2024, 2025, 2026, 2027):
            first_monday = next(date(year, 11, d) for d in range(1, 8) if date(year, 11, d).weekday() == 0)
            self.assertIn((first_monday + timedelta(days=1)).isoformat(), new_york)  # Election Law 8-100(1)(c)
            if date(year, 2, 12).weekday() < 5:
                self.assertIn(f"{year}-02-12", new_york)  # Lincoln's birthday
        for dates in (texas, new_york):
            self.assertTrue(all(date.fromisoformat(d).weekday() < 5 for d in dates))


if __name__ == "__main__":
    unittest.main()
