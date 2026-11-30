"""Tests for the legal-self-help skill's command. The command reads no
network; the store and every command run for real in a temporary state
directory. Expected dates and figures come from the sources cited beside
each test."""

import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import re
import sys
import tempfile
import unicodedata
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "legal-self-help"
SCRIPT = SKILL / "scripts" / "legal"
DATA = SKILL / "references" / "data"


def load():
    sys.dont_write_bytecode = True
    loader = importlib.machinery.SourceFileLoader("legal_cli", str(SCRIPT))
    spec = importlib.util.spec_from_loader("legal_cli", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class LegalTest(unittest.TestCase):
    def setUp(self):
        self.state = tempfile.TemporaryDirectory()
        self.saved = os.environ.get("XDG_STATE_HOME")
        os.environ["XDG_STATE_HOME"] = self.state.name
        self.legal = load()
        self.dir = Path(self.state.name)

    def tearDown(self):
        if self.saved is None:
            os.environ.pop("XDG_STATE_HOME", None)
        else:
            os.environ["XDG_STATE_HOME"] = self.saved
        self.state.cleanup()

    def run_cli(self, *argv, day="2026-10-15"):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.legal.main(["--json", "--today", day, *argv])
        return code, json.loads(out.getvalue())

    def text(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.legal.main(["--today", "2026-10-15", *argv])
        return code, out.getvalue()

    def due(self, rule, start, *extra):
        code, out = self.run_cli("deadline", rule, "--from", start, *extra)
        self.assertEqual(code, 0, out)
        return out


class Rules(LegalTest):
    def test_every_rule_file_loads_with_sources_and_a_window(self):
        for name in ("rules-us", "rules-data-rights"):
            rules = self.legal.Rules.load(DATA / f"{name}.json")
            self.assertEqual(rules.checked, "2026-10-15")
            self.assertTrue(rules.start and rules.end)
            for rule in rules.rules:
                self.assertTrue(rule["source"].get("url", "").startswith("https://"), rule["id"])
                self.assertIn(rule["where"], self.legal.COVERED, rule["id"])
                if not rule.get("clock"):
                    self.assertTrue(rule.get("no_clock_reason"), rule["id"])

    def test_dates_outside_the_rules_are_refused(self):
        code, out = self.run_cli("deadline", "gdpr-response", "--from", "2028-01-05")
        self.assertEqual((code, out["code"]), (1, "unsupported_date"))
        code, out = self.run_cli("deadline", "uk-gdpr-response", "--from", "2026-01-20")
        self.assertEqual((code, out["code"]), (1, "not_in_force"))  # Article 12A applies from 2026-02-05

    def test_rules_whose_start_is_a_legal_question_are_never_counted(self):
        for rule in ("fdcpa-time-limit-to-sue", "fcra-time-limit-to-sue", "flsa-time-limit"):
            code, out = self.run_cli("deadline", rule, "--from", "2026-10-01")
            self.assertEqual((code, out["code"]), (1, "not_counted"))
            self.assertIn("legal question", out["message"])

    def test_gdpr_month_matches_the_edpb_examples(self):
        # EDPB Guidelines 01/2022, paragraphs 160 and 161 (Examples 32 and 33):
        # received 5 March, due 5 April; received 31 August, due 30 September;
        # a weekend last day moves to the next working day (Regulation 1182/71 Art. 3(4)).
        self.assertEqual(self.due("gdpr-response", "2027-03-05")["due"], "2027-04-05")
        self.assertEqual(self.due("gdpr-response", "2027-08-31")["due"], "2027-09-30")
        rolled = self.due("gdpr-response", "2026-03-05")  # 5 April 2026 is a Sunday
        self.assertEqual(rolled["due"], "2026-04-06")
        self.assertEqual(rolled["extended_due"], "2026-06-05")  # two further months (Art. 12(3))

    def test_uk_month_begins_with_the_relevant_day(self):
        # UK GDPR Art. 12A(1) and (3): one month beginning with the relevant time,
        # extendable by two further months.
        out = self.due("uk-gdpr-response", "2026-09-01")
        self.assertEqual((out["due"], out["extended_due"]), ("2026-09-30", "2026-11-30"))

    def test_ccpa_clocks(self):
        # Cal. Code Regs. tit. 11, 7021(b): 45 calendar days after receipt, at most 90;
        # 7026(f): opt-out within 15 business days (Thanksgiving, 26 Nov 2026, skipped).
        out = self.due("ccpa-response", "2026-11-20")
        self.assertEqual((out["due"], out["extended_due"]), ("2027-01-04", "2027-02-18"))
        self.assertEqual(self.due("ccpa-opt-out", "2026-11-20")["due"], "2026-12-14")
        self.assertEqual(self.due("ccpa-confirm-receipt", "2026-11-20")["due"], "2026-12-07")

    def test_debt_validation_and_credit_dispute_clocks(self):
        # 12 CFR 1006.34(b)(5): receipt assumed five days after sending, excluding
        # Saturdays, Sundays and federal holidays; the period ends 30 days after receipt.
        out = self.due("fdcpa-validation-period", "2026-11-25")
        self.assertEqual((out["receipt"], out["due"]), ("2026-12-03", "2027-01-02"))
        self.assertEqual(self.due("fdcpa-validation-period", "2026-11-25", "--received", "2026-12-01")["due"],
                         "2026-12-31")
        # 15 U.S.C. 1681i(a)(1): a 30-day period beginning on the day of receipt, plus up to 15.
        out = self.due("fcra-reinvestigation", "2026-10-01")
        self.assertEqual((out["due"], out["extended_due"]), ("2026-10-30", "2026-11-14"))

    def test_deposit_clocks_by_state(self):
        # Cal. Civ. Code 1950.5(h)(1): 21 days; N.Y. Gen. Oblig. Law 7-108(1-a)(e): 14 days;
        # Tex. Prop. Code 92.103(a): on or before the 30th day.
        self.assertEqual(self.due("ca-deposit-return", "2026-08-31")["due"], "2026-09-21")
        self.assertEqual(self.due("ny-deposit-return", "2026-08-31")["due"], "2026-09-14")
        self.assertEqual(self.due("tx-deposit-return", "2026-08-31")["due"], "2026-09-30")

    def test_service_deadlines_count_back_from_the_hearing(self):
        # California Courts Self-Help Guide: 15 days before the court date, 20 if the
        # person served is in another county; a weekend day moves back to a court day.
        self.assertEqual(self.due("ca-small-claims-service", "2026-11-30")["due"], "2026-11-13")
        self.assertEqual(self.due("ca-small-claims-service", "2026-11-30", "--other-county")["due"], "2026-11-10")
        # Washington Courts brochure: at least ten calendar days before the hearing.
        self.assertEqual(self.due("wa-small-claims-service", "2026-12-14")["due"], "2026-12-04")


class SmallClaims(LegalTest):
    def test_limits_match_the_official_pages(self):
        # selfhelp.courts.ca.gov: $12,500, or $6,250 for a business.
        code, out = self.run_cli("smallclaims", "CA", "--amount", "13000")
        self.assertEqual((out["limit"], out["within_limit"]), (12500, False))
        self.assertIn("over_limit", out)
        self.assertEqual(self.run_cli("smallclaims", "CA", "--business")[1]["limit"], 6250)
        # Washington brochure (October 2025): $10,000 for a natural person, $5,000 otherwise.
        self.assertEqual(self.run_cli("smallclaims", "WA")[1]["limit"], 10000)
        self.assertEqual(self.run_cli("smallclaims", "WA", "--business")[1]["limit"], 5000)
        # Tex. Gov't Code 27.031(a)(1): not more than $20,000.
        self.assertEqual(self.run_cli("smallclaims", "TX")[1]["limit"], 20000)
        # nycourts.gov: $10,000 in New York City, $3,000 in Town and Village Courts.
        ny = self.run_cli("smallclaims", "NY", "--business")[1]
        self.assertEqual((ny["limits"]["New York City"], ny["limits"]["Town and Village Courts"]), (10000, 3000))
        self.assertIn("cannot sue", ny["business"])

    def test_uncovered_states_are_refused(self):
        code, out = self.run_cli("smallclaims", "FL")
        self.assertEqual((code, out["code"]), (1, "not_covered"))
        code, out = self.run_cli("rules", "--where", "FL", "--topic", "small-claims")
        self.assertEqual(out["rules"], [])
        self.assertIn("only its US federal rules", out["where_note"])


class Triage(LegalTest):
    def test_a_summons_and_a_near_court_date_are_hard_stops(self):
        code, out = self.run_cli("triage", "--say", "I was served with a summons from a debt collector",
                                 "--where", "CA", "--court-date", "2026-10-20")
        self.assertEqual(out["level"], "stop")
        self.assertEqual({s["id"] for s in out["stops"]}, {"lawsuit", "court-soon"})
        self.assertIn("legal aid", out["tell_owner_first"][0])
        self.assertIn("not_now", out)
        names = [h["name"] for h in out["get_help"]]
        self.assertIn("California Courts Self-Help Guide", names)

    def test_signals_respect_the_owners_role_and_context(self):
        code, out = self.run_cli("triage", "--say", "The defendant owes me $900 for a repair job", "--role",
                                 "plaintiff", "--where", "WA")
        self.assertFalse(out["stop"])
        code, out = self.run_cli("triage", "--say", "The store refused a refund on my Visa card")
        self.assertFalse(out["stop"])
        self.assertEqual(out["issue"], "consumer")
        code, out = self.run_cli("triage", "--say", "My landlord says he will call ICE")
        self.assertEqual([s["id"] for s in out["stops"]], ["immigration"])
        code, out = self.run_cli("triage", "--say", "my partner threatened to kill me", "--issue", "family")
        self.assertEqual([s["id"] for s in out["stops"]], ["safety"])
        self.assertIn("1-800-799-7233", out["tell_owner_first"][0])
        code, out = self.run_cli("triage", "--issue", "bankruptcy")
        self.assertIn("110(e)(2)", out["tell_owner_first"][0])

    def test_urgency_classes(self):
        code, out = self.run_cli("triage", "--say", "I got a 3-day notice to pay rent or quit")
        self.assertEqual((out["level"], out["issue"]), ("urgent", "landlord-tenant"))
        code, out = self.run_cli("triage", "--issue", "data-rights", "--deadline", "2026-11-14", "--where", "EU-DE")
        self.assertEqual((out["level"], out["where"]), ("time-sensitive", "EU"))
        self.assertEqual(self.run_cli("triage", "--issue", "data-rights", "--where", "DE")[1]["where"], "US-DE")
        code, out = self.run_cli("triage", "--issue", "small-claims", "--where", "OH")
        self.assertIn("No verified rules for US-OH", out["where_note"])
        # A missing text file is unreadable without an optional parser.
        # PDF reading needs pypdf, which the documents environment has and
        # a plain host may not; that case is its own test.
        code, out = self.run_cli("triage", "--text", str(self.dir / "missing.txt"))
        self.assertEqual((code, out["code"]), (1, "unreadable"))

    def test_a_missing_pdf_is_unreadable_when_pypdf_is_installed(self):
        try:
            import pypdf  # noqa: F401
        except ImportError:
            self.skipTest("pypdf is not installed")
        code, out = self.run_cli("triage", "--text", str(self.dir / "missing.pdf"))
        self.assertEqual((code, out["code"]), (1, "unreadable"))


class Drafts(LegalTest):
    def test_gdpr_access_request_from_the_bundled_contacts(self):
        draft = self.dir / "access.txt"
        code, out = self.run_cli("request", "--law", "gdpr", "--right", "access", "--company", "youtube", "--name",
                                 "User A", "--contact", "user_a@example.com", "--received", "2026-10-16",
                                 "--out", str(draft))
        self.assertEqual((code, out["lint"], out["recipient"]), (0, "ok", "Google LLC"))
        self.assertEqual(out["due"], "2026-11-16")
        letter = draft.read_text()
        for needle in ("Article 15 of the General Data Protection Regulation", "Article 12(3) GDPR",
                       "1600 Amphitheatre Pkwy", "automated decision-making", "Article 77 GDPR"):
            self.assertIn(needle, letter)
        code, out = self.run_cli("request", "--law", "gdpr", "--right", "access", "--company", "Example Co")
        self.assertIn("unfilled placeholders", out["lint"])

    def test_california_requests_use_their_own_clocks(self):
        code, out = self.run_cli("request", "--law", "ccpa", "--right", "delete", "--company", "Example Co",
                                 "--name", "User A", "--contact", "user_a@example.com")
        self.assertIn("1798.105", out["letter"])
        self.assertIn("45 calendar days", out["letter"])
        self.assertEqual(out["deadline_rule"], "ccpa-response")
        code, out = self.run_cli("request", "--law", "ccpa", "--right", "opt-out", "--company", "Example Co",
                                 "--name", "User A", "--contact", "user_a@example.com")
        self.assertEqual(out["deadline_rule"], "ccpa-opt-out")
        self.assertIn("15 business days", out["letter"])
        code, out = self.run_cli("request", "--law", "ccpa", "--right", "erasure", "--company", "Example Co")
        self.assertEqual(code, 2)

    def test_follow_ups_reminder_and_complaints(self):
        code, out = self.run_cli("request", "--law", "gdpr", "--right", "reminder", "--company", "google", "--name",
                                 "User A", "--contact", "user_a@example.com", "--request-date", "2026-09-01",
                                 "--received", "2026-09-01")
        self.assertIn("ended on 2026-10-01", out["letter"])
        self.assertIn("not a legal period", out["notes"][0])
        code, out = self.run_cli("request", "--law", "gdpr", "--right", "complaint", "--company", "google",
                                 "--authority", "iedpc", "--request-date", "2026-09-01", "--details",
                                 "No reply arrived.", "--name", "User A", "--contact", "user_a@example.com")
        self.assertEqual(out["recipient"], "Irish Data Protection Commission")
        self.assertIn("Article 77", out["letter"])
        code, out = self.run_cli("request", "--law", "uk-gdpr", "--right", "complaint", "--company", "google",
                                 "--request-date", "2026-09-01", "--details", "No reply arrived.", "--name", "User A",
                                 "--contact", "user_a@example.com")
        self.assertIn("section 164A", out["letter"])
        self.assertEqual(self.run_cli("request", "--law", "gdpr", "--right", "reminder", "--company", "google")[0], 2)

    def facts(self, **change):
        facts = {"date": "2026-10-15", "from": {"name": "User A", "address": "1 Example Street"},
                 "to": {"name": "Example Property LLC", "address": "2 Example Road"},
                 "subject": "Return of my security deposit", "facts": ["I moved out on 2026-08-31.",
                                                                       "I paid a deposit of $1,500."],
                 "items": [{"what": "Security deposit", "amount": 1500}, {"what": "Interest", "amount": 12.5}],
                 "ask": "Please return the deposit", "respond_by": "2026-10-29", "rules": ["tx-deposit-return"]}
        facts.update(change)
        path = self.dir / "facts.json"
        path.write_text(json.dumps(facts))
        return path

    def test_demand_letter_is_assembled_from_the_facts_and_rules(self):
        draft = self.dir / "demand.txt"
        code, out = self.run_cli("demand", "--facts", str(self.facts()), "--where", "TX", "--out", str(draft))
        self.assertEqual((code, out["total"], out["lint"]), (0, 1512.5, "ok"))
        letter = draft.read_text()
        self.assertIn("Total: 1,512.50", letter)
        self.assertIn("Under Tex. Prop. Code 92.103", letter)
        code, out = self.run_cli("lint", str(draft), "--evidence", str(self.facts()))
        self.assertTrue(out["ok"], out)
        code, out = self.run_cli("demand", "--facts", str(self.facts(respond_by="2026-10-01")))
        self.assertEqual(out["code"], "bad_date")
        code, out = self.run_cli("demand", "--facts", str(self.facts()), "--where", "CA")
        self.assertEqual(out["code"], "wrong_place")

    def test_lint_blocks_threats_and_flags_conclusions(self):
        draft = self.dir / "bad.txt"
        draft.write_text("Pay me $2,000 or I will report you to the police. This was fraud.")
        code, out = self.run_cli("lint", str(draft), "--evidence", str(self.facts()))
        self.assertEqual(code, 1)
        joined = " ".join(out["errors"])
        self.assertIn("report you to the police", joined)
        self.assertIn("2,000", joined)
        self.assertTrue(any("fraud" in w for w in out["warnings"]))


class Tracker(LegalTest):
    def test_cases_dates_evidence_and_summary(self):
        code, out = self.run_cli("case", "add", "--label", "Deposit, Example St", "--issue", "landlord-tenant",
                                 "--where", "TX", "--role", "plaintiff")
        case = str(out["case"])
        code, out = self.run_cli("date", "add", case, "--rule", "tx-deposit-return", "--from", "2026-08-31")
        self.assertEqual(out["due"], "2026-09-30")
        self.run_cli("date", "add", case, "--what", "Reply to demand", "--on", "2026-10-22")
        paper = self.dir / "lease.txt"
        paper.write_text("lease")
        self.run_cli("evidence", "add", case, "--what", "Lease", "--kind", "contract", "--on", "2025-09-01",
                     "--file", str(paper))
        self.run_cli("log", case, "--what", "demand letter sent", "--on", "2026-10-15")
        code, out = self.run_cli("due")
        self.assertEqual([(r["band"], r["days_left"]) for r in out["due"]], [("late", -15), ("within 7 days", 7)])
        paper.write_text("lease, edited")
        code, out = self.run_cli("evidence", "list", case)
        self.assertEqual(out["evidence"][0]["file_check"], "changed")
        code, out = self.run_cli("timeline", case)
        self.assertEqual([r["on"] for r in out["timeline"]], sorted(r["on"] for r in out["timeline"]))
        summary = self.dir / "summary.md"
        code, out = self.run_cli("summary", case, "--out", str(summary))
        text = summary.read_text()
        self.assertIn("Nothing here is legal advice", text)
        self.assertIn("2026-09-30", text)
        code, out = self.run_cli("case", "close", case, "--outcome", "paid in full")
        self.assertEqual(self.run_cli("case", "list")[1]["cases"], [])

    def test_the_tracker_refuses_identifiers(self):
        code, out = self.run_cli("case", "add", "--label", "SSN 123-45-6789", "--issue", "consumer")
        self.assertEqual((code, out["code"]), (1, "sensitive"))


class DataAndShape(LegalTest):
    def test_bundled_contacts_are_cc0_clean_and_findable(self):
        data = json.loads((DATA / "companies.json").read_text())
        self.assertEqual(data["source"]["license"], "CC0-1.0")
        self.assertRegex(data["source"]["commit"], r"^[0-9a-f]{40}$")
        for record in data["companies"] + data["authorities"]:
            self.assertTrue(record["slug"] and record["name"])
            self.assertTrue(any(record.get(k) for k in ("email", "webform", "address")), record["slug"])
        text = (DATA / "companies.json").read_text()
        self.assertFalse([c for c in text if unicodedata.category(c) in ("Cf", "Co")])
        code, out = self.run_cli("authority", "uk")
        self.assertEqual(out["authorities"][0]["slug"], "gbico")

    def test_help_entries_are_checked_https_pages(self):
        help_data = json.loads((DATA / "help.json").read_text())
        for entry in help_data["entries"]:
            self.assertTrue(entry["url"] == "" or entry["url"].startswith("https://"), entry["id"])
        stops = json.loads((DATA / "triage.json").read_text())["stops"]
        ids = {e["id"] for e in help_data["entries"]}
        self.assertTrue(all(set(s["help"]) <= ids for s in stops))

    def test_axi_output_and_usage_errors(self):
        code, text = self.text("issues")
        self.assertEqual(code, 0)
        self.assertIn("issues[8]{id,name,covered,not_covered,hands_to}:", text)
        self.assertIn("help[2]:", text)
        code, text = self.text("deadline", "gdpr-response")
        self.assertEqual(code, 2)
        self.assertIn("code: usage", text)
        self.assertIn("usage: legal deadline", text)

    def test_offline_and_core_copy_in_step(self):
        source = SCRIPT.read_text()
        self.assertFalse(re.search(r"\burllib\b|\bhttp\.client\b|\bsocket\b|comis_net", source))
        self.assertFalse((SKILL / "scripts" / "comis_net.py").exists())
        self.assertEqual((SKILL / "scripts" / "comis_core.py").read_bytes(), (ROOT / "core" / "comis_core.py").read_bytes())


if __name__ == "__main__":
    unittest.main()
