"""Tests for the real-estate skill's command. The command reads no network;
the store and every command run for real in a temporary state directory.
Expected dates and figures are worked from the rule or source each test
names."""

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

SKILL = Path(__file__).resolve().parent.parent / "skills" / "real-estate"
SCRIPT = SKILL / "scripts" / "realty"
DATA = SKILL / "references" / "data"


def load():
    sys.dont_write_bytecode = True
    loader = importlib.machinery.SourceFileLoader("realty_cli", str(SCRIPT))
    spec = importlib.util.spec_from_loader("realty_cli", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


FUB = """First Name,Last Name,Email 1,Phone 1,Stage,Source,Created,Last Activity,Property Address
Ana,Example,user_a@example.com,(555) 010-0101,Lead,Zillow,10/14/2026,,12 Oak St
Ben,Sample,user_b@example.com,555-010-0102,Active Client,Website,10/01/2026,10/02/2026,
Cy,Test,user_c@example.com,,Trash,Website,09/01/2026,,
"""

KVCORE = """Name,Email,Phone,Status,Lead Type,Date Added,Do Not Text
Ana E.,USER_A@example.com,,New,Buyer,2026-10-10,
Dee Other,user_f@example.com,5550100106,New,Buyer,2026-10-12,yes
"""

ZILLOW = """From: Zillow <noreply@zillow.com>
To: agent@example.com
Subject: New Zillow inquiry for 44 Elm St
Date: Wed, 14 Oct 2026 21:05:00 -0400
Content-Type: text/plain; charset=utf-8

You have a new inquiry.

Name: Dana Example
Email: user_d@example.com
Phone: 555-010-0104
Property: 44 Elm St, Example City, FL
Message: Is this home still available? Could we see it Saturday?

Reply to this lead in your Zillow inbox.
"""

BAD_COPY = ("Charming 3-bedroom home in a safe neighborhood, perfect for empty nesters or a young couple. "
            "Adults only community feel. Walking distance to St. Mary's Church. No wheelchairs on the deck. "
            "Ideal Christian home. 55+ friendly. No service animals.")

# Every phrase here is one HUD's 1995 staff memo calls a facially neutral
# description of the property (items 1 to 5), plus architecture words.
GOOD_COPY = ("Bright 3-bedroom home with a master bedroom, family room and mother-in-law suite. Walk-in closets, "
             "great view, walk to bus stop. Quiet streets and jogging trails. Wheelchair ramp at the front door. "
             "Non-smoking. Spanish colonial details and French doors. Near the Jewish Community Center.")

PHISH = """From: "Example Title Closings" <closing@examp1etitle.com>
Reply-To: closings.desk@gmail.com
To: user_a@example.com
Subject: URGENT: updated wire instructions for 12 Oak St
Date: Mon, 21 Dec 2026 09:12:00 -0500

Due to an audit, our bank account has changed. Please disregard the previous wiring instructions and
wire the funds to the account below today before 2 pm.

Routing: 021000021
Account number: 123456789012

I am in meetings all day, so please do not call; reply only by email. Questions: 555-010-0999.
"""

LEGIT = """From: "Example Title" <closing@exampletitle.com>
To: user_a@example.com
Subject: Closing scheduled for 12 Oak St
Date: Mon, 21 Dec 2026 09:12:00 -0500

Your closing is set for December 28 at 10 a.m. at our office. Please bring a photo ID.
Call us at 555-010-0300 with questions.
"""

MLS = """MLS #,Status,List Price,Close Price,Close Date,DOM,SqFt,City
202412345,Closed,"$400,000","$390,000",09/05/2026,12,2000,Example City
202412346,Closed,"$450,000","$460,000",09/20/2026,5,2300,Example City
202412347,Sold,"$300,000","$285,000",08/15/2026,40,1500,Example City
202412348,Closed,"$520,000","$500,000",07/01/2026,30,2600,Other Town
202412349,Active,"$475,000",,,20,2400,Example City
202412350,Active,"$410,000",,,8,2100,Example City
202412351,Pending,"$399,000",,,15,1900,Example City
202412352,Expired,"$600,000",,,120,3000,Example City
"""


class RealtyTest(unittest.TestCase):
    def setUp(self):
        self.state = tempfile.TemporaryDirectory()
        self.saved = os.environ.get("XDG_STATE_HOME")
        os.environ["XDG_STATE_HOME"] = self.state.name
        self.realty = load()

    def tearDown(self):
        if self.saved is None:
            os.environ.pop("XDG_STATE_HOME", None)
        else:
            os.environ["XDG_STATE_HOME"] = self.saved
        self.state.cleanup()

    def run_cli(self, *argv, today="2026-10-15"):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.realty.main(["--json", "--today", today, *argv])
        text = out.getvalue()
        return code, (json.loads(text) if text.strip().startswith("{") else text)

    def ok(self, *argv, today="2026-10-15"):
        code, out = self.run_cli(*argv, today=today)
        self.assertEqual(code, 0, out)
        return out

    def file(self, name, content):
        path = Path(self.state.name) / name
        path.write_text(content, encoding="utf-8")
        return str(path)

    def lead(self, name="Eve Example", email="user_e@example.com", phone="555-010-0105", state="NY",
             inquired="2026-10-15"):
        out = self.ok("lead", "add", "--name", name, "--email", email, "--phone", phone, "--state", state,
                      "--timezone", "America/New_York", "--inquired", inquired)
        return str(out["lead"])


class Leads(RealtyTest):
    def test_import_reads_a_follow_up_boss_style_export(self):
        out = self.ok("leads", "import", self.file("fub.csv", FUB))
        self.assertEqual((out["added"], out["updated"]), (3, 0))
        leads = {r["name"]: r for r in self.ok("leads", "list", "--all")["leads"]}
        self.assertEqual(leads["Ana Example"]["inquired"], "2026-10-14")
        self.assertEqual(leads["Ben Sample"]["touches"], 1)
        self.assertEqual(leads["Cy Test"]["status"], "lost")
        self.assertEqual(leads["Ana Example"]["text_consent"], "none")

    def test_a_second_export_merges_by_email_and_records_opt_outs(self):
        self.ok("leads", "import", self.file("fub.csv", FUB))
        out = self.ok("leads", "import", self.file("kvcore.csv", KVCORE))
        self.assertEqual((out["added"], out["updated"]), (1, 1))
        dee = self.ok("lead", "show", "user_f@example.com")
        self.assertEqual(dee["consents"][0]["kind"], "revoked")
        self.assertIn("Do Not Text", dee["consents"][0]["how"])
        ana = self.ok("lead", "show", "user_a@example.com")
        self.assertEqual((ana["name"], ana["inquired"]), ("Ana Example", "2026-10-10"))

    def test_a_forwarded_portal_email_becomes_a_lead(self):
        self.ok("leads", "import", self.file("zillow.eml", ZILLOW))
        lead = self.ok("lead", "show", "user_d@example.com")
        self.assertEqual((lead["name"], lead["phone"], lead["source"]), ("Dana Example", "5550100104", "Zillow"))
        self.assertEqual(lead["property"], "44 Elm St, Example City, FL")
        self.assertTrue(lead["inquired"].startswith("2026-10-14T21:05"))
        self.assertIn("still available", lead["message"])

    def test_today_puts_waiting_replies_first_then_new_leads_then_follow_ups(self):
        old = self.lead("Old Lead", "user_g@example.com", "555-010-0107", inquired="2026-10-01")
        new = self.lead("New Lead", "user_h@example.com", "555-010-0108", inquired="2026-10-15")
        talk = self.lead("Talking Lead", "user_i@example.com", "555-010-0109", inquired="2026-10-05")
        self.ok("log", old, "contacted", "--on", "2026-10-01", "--channel", "email")
        self.ok("log", talk, "contacted", "--on", "2026-10-05", "--channel", "email")
        self.ok("log", talk, "replied", "--on", "2026-10-14")
        rows = self.ok("today")["contact"]
        self.assertEqual([r["name"] for r in rows], ["Talking Lead", "New Lead", "Old Lead"])
        self.assertEqual([r["why"] for r in rows], ["reply waiting", "first reply", "follow-up 2"])

    def test_the_cadence_waits_for_the_next_step(self):
        lead = self.lead(inquired="2026-10-10")
        self.ok("log", lead, "contacted", "--on", "2026-10-10", "--channel", "email", today="2026-10-10")
        self.assertEqual(self.ok("today", today="2026-10-10")["contact"], [])
        self.assertEqual(self.ok("today", today="2026-10-11")["contact"][0]["why"], "follow-up 2")
        self.ok("log", lead, "contacted", "--on", "2026-10-11", "--channel", "email", today="2026-10-11")
        # The third step of the default cadence is day 3 after the inquiry.
        self.assertEqual(self.ok("today", today="2026-10-12")["contact"], [])
        self.assertEqual(self.ok("today", today="2026-10-13")["contact"][0]["why"], "follow-up 3")


class Texting(RealtyTest):
    def test_texts_need_consent_and_florida_stops_at_8_pm(self):
        lead = self.lead(state="FL")
        code, out = self.run_cli("check", lead, "--channel", "text", "--at", "2026-10-15T19:30-04:00")
        self.assertEqual(code, 1)
        self.assertIn("No consent recorded", out["errors"][0])
        self.ok("consent", lead, "--channel", "text", "--kind", "express", "--how", "web form, 2026-10-15")
        self.assertTrue(self.ok("check", lead, "--channel", "text", "--at", "2026-10-15T19:30-04:00")["allowed"])
        # Fla. Stat. 501.616(6)(a): no commercial telephone solicitation after 8 p.m. in the called person's zone.
        code, out = self.run_cli("check", lead, "--channel", "text", "--at", "2026-10-15T20:30-04:00")
        self.assertEqual(code, 1)
        self.assertIn("501.616(6)(a)", out["errors"][0])
        self.assertEqual(out["next_allowed"], "2026-10-16T08:00-04:00")

    def test_federal_quiet_hours_are_8_am_to_9_pm_local_time(self):
        # 47 CFR 64.1200(c)(1): before 8 a.m. or after 9 p.m. at the called party's location.
        lead = self.lead(state="NY")
        self.ok("consent", lead, "--channel", "text", "--kind", "express", "--how", "web form")
        self.assertTrue(self.ok("check", lead, "--channel", "text", "--at", "2026-10-15T20:59-04:00")["allowed"])
        for at in ("2026-10-15T21:00-04:00", "2026-10-16T07:59-04:00", "2026-10-16T02:30:00+00:00"):
            code, out = self.run_cli("check", lead, "--channel", "text", "--at", at)
            self.assertEqual(code, 1, at)
            self.assertIn("64.1200(c)(1)", out["window"])

    def test_marketing_texts_need_written_consent(self):
        lead = self.lead()
        self.ok("consent", lead, "--channel", "text", "--kind", "express", "--how", "inquiry form")
        code, out = self.run_cli("check", lead, "--channel", "text", "--marketing", "--at", "2026-10-15T12:00-04:00")
        self.assertEqual(code, 1)
        self.assertIn("written consent", out["errors"][0])
        self.ok("consent", lead, "--channel", "text", "--kind", "written", "--how", "signed opt-in page, 2026-10-15")
        self.assertTrue(self.ok("check", lead, "--channel", "text", "--marketing",
                                "--at", "2026-10-15T12:00-04:00")["allowed"])

    def test_a_stop_reply_blocks_texts_and_calls(self):
        lead = self.lead()
        self.ok("consent", lead, "--channel", "text", "--kind", "written", "--how", "signed opt-in")
        out = self.ok("consent", lead, "--channel", "text", "--kind", "revoked", "--how", "replied STOP")
        self.assertIn("10 business days", out["notes"][0])
        for channel in ("text", "call"):
            code, result = self.run_cli("check", lead, "--channel", channel, "--at", "2026-10-15T12:00-04:00")
            self.assertEqual(code, 1)
            self.assertIn("opted out", result["errors"][0])

    def test_florida_allows_three_contacts_in_24_hours(self):
        # Fla. Stat. 501.616(6)(b): no more than three calls in 24 hours on the same subject.
        lead = self.lead(state="FL")
        self.ok("consent", lead, "--channel", "text", "--kind", "express", "--how", "web form")
        for hour in ("09", "11", "13"):
            self.ok("log", lead, "contacted", "--channel", "text", "--at", f"2026-10-15T{hour}:00-04:00")
        code, out = self.run_cli("check", lead, "--channel", "text", "--at", "2026-10-15T15:00-04:00")
        self.assertEqual(code, 1)
        self.assertIn("allows 3", out["errors"][0])
        self.assertTrue(self.ok("check", lead, "--channel", "text", "--at", "2026-10-16T09:30-04:00")["allowed"])

    def test_do_not_call_numbers_need_a_recent_inquiry_for_marketing(self):
        # 47 CFR 64.1200(f)(5): an inquiry within the three months before the call.
        old = self.lead("Old Lead", "user_g@example.com", "555-010-0107", inquired="2026-05-01")
        fresh = self.lead("Fresh Lead", "user_h@example.com", "555-010-0108", inquired="2026-09-01")
        for lead in (old, fresh):
            self.ok("consent", lead, "--channel", "call", "--kind", "dnc")
        code, out = self.run_cli("check", old, "--channel", "call", "--marketing", "--at", "2026-10-15T12:00-04:00")
        self.assertEqual(code, 1)
        self.assertIn("older than 3 months", " ".join(out["errors"]))
        out = self.ok("check", fresh, "--channel", "call", "--marketing", "--at", "2026-10-15T12:00-04:00")
        self.assertTrue(any("Do Not Call" in w for w in out["warnings"]), out["warnings"])


class Deadlines(RealtyTest):
    def deal(self, **extra):
        argv = ["deal", "add", "--label", "12 Oak St", "--acceptance", "2026-11-20", "--closing", "2026-12-28"]
        for key, value in extra.items():
            argv += [f"--{key}"] + ([] if value is True else [value])
        return str(self.ok(*argv, today="2026-11-20")["deal"])

    def term(self, deal, *argv):
        return self.ok("deal", "term", deal, *argv, today="2026-11-20")

    def test_calendar_and_business_days_count_from_acceptance(self):
        deal = self.deal()
        self.assertEqual(self.term(deal, "inspection", "--days", "10")["due"], "2026-11-30")
        self.assertEqual(self.term(deal, "earnest-money", "--days", "3", "--business")["due"], "2026-11-25")
        # Thanksgiving, 2026-11-26, is a federal holiday (OPM), so five business days end on Monday the 30th.
        self.assertEqual(self.term(deal, "loan-application", "--days", "5", "--business")["due"], "2026-11-30")

    def test_rolling_counting_the_start_and_chains(self):
        deal = self.deal()
        out = self.term(deal, "appraisal", "--days", "17", "--count-start", "--roll")
        self.assertEqual(out["due"], "2026-12-07")  # day 17 is Sunday 2026-12-06
        self.assertIn("from 2026-12-06", out["rule"])
        self.term(deal, "inspection", "--days", "10")
        self.assertEqual(self.term(deal, "response", "--days", "2", "--from", "inspection", "--roll")["due"],
                         "2026-12-02")
        out = self.ok("deal", "extend", deal, "inspection", "--to", "2026-12-03", today="2026-11-20")
        terms = {t["term"]: t for t in out["terms"]}
        self.assertEqual(terms["response"]["due"], "2026-12-07")  # 2026-12-05 is a Saturday

    def test_days_the_contract_excludes_are_skipped(self):
        deal = self.deal()
        self.ok("deal", "holiday", deal, "2026-11-27", today="2026-11-20")
        self.assertEqual(self.term(deal, "loan-application", "--days", "5", "--business")["due"], "2026-12-01")

    def test_counting_back_and_loops(self):
        deal = self.deal()
        self.assertEqual(self.term(deal, "walkthrough", "--days", "1", "--before", "--from", "closing")["due"],
                         "2026-12-27")
        self.term(deal, "a", "--days", "1", "--from", "closing")
        code, out = self.run_cli("deal", "term", deal, "closing", "--days", "2", "--from", "a", today="2026-11-20")
        self.assertEqual((code, out["code"]), (1, "bad_terms"))

    def test_closing_disclosure_dates_follow_regulation_z(self):
        # Comment 19(f)(1)(ii)-1 and -2: for a Thursday consummation, receipt by Monday, or mailing the
        # Thursday before. 2026-10-22 is a Thursday.
        out = self.ok("cd", "--closing", "2026-10-22")
        self.assertEqual((out["receive_by"], out["mail_by"]), ("2026-10-19", "2026-10-15"))
        # Comment 2(a)(6)-2: Saturday 2026-07-04 is the holiday; Friday 2026-07-03, its observed day, is a
        # business day, and Sunday never is. So Tuesday 2026-07-07 needs receipt by Thursday 2026-07-02.
        self.assertEqual(self.ok("cd", "--closing", "2026-07-07")["receive_by"], "2026-07-02")
        # Saturdays count; Christmas, Friday 2026-12-25, does not.
        self.assertEqual(self.ok("cd", "--closing", "2026-12-28")["receive_by"], "2026-12-23")
        deal = self.deal(financed=True)
        terms = {t["term"]: t for t in self.ok("deal", "show", deal, today="2026-11-20")["terms"]}
        self.assertEqual(terms["closing-disclosure"]["due"], "2026-12-23")
        self.assertEqual(terms["wire-reminder"]["due"], "2026-12-23")

    def test_due_lists_overdue_items_and_hides_finished_ones(self):
        deal = self.deal()
        self.term(deal, "inspection", "--days", "10")
        self.term(deal, "earnest-money", "--days", "3", "--business")
        self.ok("deal", "mark", deal, "earnest-money", "done", today="2026-11-24")
        out = self.ok("due", "--within", "7", today="2026-12-01")
        rows = {r["term"]: r for r in out["deadlines"]}
        self.assertNotIn("earnest-money", rows)
        self.assertEqual((rows["inspection"]["status"], rows["inspection"]["days_left"]), ("overdue", -1))
        self.assertEqual(rows["wire-warning"]["status"], "overdue")


class FairHousing(RealtyTest):
    def test_preferences_and_limits_are_flagged(self):
        code, out = self.run_cli("fair-housing", self.file("bad.txt", BAD_COPY))
        self.assertEqual(code, 1)
        flags = {f["phrase"].lower() for f in out["findings"] if f["level"] == "flag"}
        reviews = {f["phrase"].lower() for f in out["findings"] if f["level"] == "review"}
        self.assertEqual(flags, {"adults only", "no wheelchairs", "christian home"})
        self.assertTrue({"safe neighborhood", "perfect for empty nesters", "young couple", "55+",
                         "no service animals"} <= reviews)
        self.assertNotIn("empty nesters", reviews)  # inside a phrase already reported
        church = next(f for f in out["findings"] if "church" in f["phrase"].lower())
        self.assertEqual(church["sentence"], "Walking distance to St. Mary's Church.")
        self.assertTrue(any("3607(b)" in n for n in out["notes"]))

    def test_descriptions_of_the_property_pass(self):
        code, out = self.run_cli("fair-housing", self.file("good.txt", GOOD_COPY))
        self.assertEqual((code, out["findings"]), (0, []))

    def test_ad_audience_choices_are_reviewed(self):
        out = self.ok("fair-housing", self.file("good.txt", GOOD_COPY), "--targeting",
                      "Audience: ages 25-40, women, interests: parents, exclude zip 12345")
        phrases = [f["phrase"].lower() for f in out["findings"]]
        self.assertEqual(phrases, ["ages 25-40", "women", "parents", "exclude"])
        self.assertTrue(all(f["cite"] == "24 CFR 100.75(c)(3)" for f in out["findings"]))


class Drafts(RealtyTest):
    def test_bank_details_block_a_draft_but_mls_numbers_do_not(self):
        draft = self.file("d.txt", "Hi, please wire the deposit. Routing 021000021, account number 12345678901.")
        code, out = self.run_cli("lint", draft)
        self.assertEqual(code, 1)
        self.assertIn("a routing number, an account number", out["errors"][0])
        clean = self.file("c.txt", "Hi, the photos are on MLS# 202412345. Talk soon.")
        self.assertEqual(self.ok("lint", clean)["errors"], [])

    def test_market_notes_may_use_only_numbers_from_the_facts(self):
        self.ok("market", self.file("mls.csv", MLS), "--from", "2026-08-01", "--to", "2026-09-30",
                "--area", "Example City", "--out", str(Path(self.state.name) / "facts.txt"))
        note = self.file("note.txt", "Three homes sold at a median price of $390,000. They sold in a median of "
                                     "12 days at 97.5% of list. Prices rose 8% this year.")
        code, out = self.run_cli("lint", note, "--kind", "market-note", "--sources",
                                 str(Path(self.state.name) / "facts.txt"))
        self.assertEqual(code, 1)
        self.assertEqual(out["errors"], ["numbers the sources do not contain: ['8%']"])

    def test_a_text_draft_runs_the_pre_send_checks(self):
        lead = self.lead(state="FL")
        self.ok("consent", lead, "--channel", "text", "--kind", "express", "--how", "web form")
        draft = self.file("t.txt", "Hi Eve, the home on Elm St is still available. Want to tour it Saturday?")
        code, out = self.run_cli("lint", draft, "--kind", "text", "--lead", lead, "--at", "2026-10-15T20:15-04:00")
        self.assertEqual(code, 1)
        self.assertIn("501.616(6)(a)", " ".join(out["errors"]))
        self.assertIn("buyer agreement", " ".join(out["warnings"]))
        code, out = self.run_cli("lint", draft, "--kind", "text", "--lead", lead, "--at", "2026-10-15T10:15-04:00")
        self.assertEqual(code, 0)

    def test_fair_housing_problems_in_a_reply_are_errors(self):
        draft = self.file("r.txt", "Hi, this street is perfect for a young couple and it is adults only.")
        code, out = self.run_cli("lint", draft)
        self.assertEqual(code, 1)
        self.assertIn("adults only", out["errors"][0].lower())


class BuyerAgreements(RealtyTest):
    def test_agreement_wording_is_checked_against_the_settlement_terms(self):
        bad = self.file("bad.txt", "Broker's compensation shall be whatever the seller is offering to the buyer's "
                                   "broker. Commissions are negotiable. This agreement expires on 2027-01-31.")
        out = self.ok("agreement", "--file", bad)
        items = {i["item"]: i["status"] for i in out["items"]}
        self.assertEqual((items["compensation"], items["no-exceed"], items["negotiable"]),
                         ("fails", "missing", "partial"))
        good = self.file("good.txt", "Services: Broker will search for homes and negotiate. Compensation: Broker "
                                     "will be paid 2.5% of the purchase price. Broker may not receive compensation "
                                     "from any source that exceeds the amount or rate agreed in this agreement. "
                                     "BROKER COMMISSIONS ARE NOT SET BY LAW AND ARE FULLY NEGOTIABLE. Equal Housing "
                                     "Opportunity. The term ends on 2027-01-31.")
        out = self.ok("agreement", "--file", good)
        self.assertEqual(out["summary"], "No required item missing.")
        self.assertEqual(out["in_force_from"], "2024-08-17")

    def test_a_tour_without_an_agreement_is_flagged(self):
        lead = self.lead()
        out = self.ok("log", lead, "tour", "--on", "2026-10-17")
        self.assertIn("before the tour", out["warnings"][0])
        self.assertEqual(self.ok("today")["agreements"][0]["tour"], "2026-10-17")
        self.ok("log", lead, "agreement", "--on", "2026-10-16", "--expires", "2027-01-31")
        self.assertEqual(self.ok("today")["agreements"], [])


class WireFraud(RealtyTest):
    def setUp(self):
        super().setUp()
        self.ok("setup", "--name", "User A Agent", "--phone", "555-010-0199", "--timezone", "America/New_York")
        self.deal = str(self.ok("deal", "add", "--label", "12 Oak St", "--acceptance", "2026-11-20",
                                "--client", "user_a")["deal"])

    def test_changed_instructions_from_a_lookalike_domain_are_high_risk(self):
        self.ok("deal", "party", self.deal, "--role", "title", "--name", "Example Title", "--email",
                "closing@exampletitle.com", "--phone", "555-010-0300")
        out = self.ok("wire", "scan", self.file("phish.eml", PHISH), "--deal", self.deal)
        self.assertEqual(out["risk"], "high")
        signals = {s["signal"] for s in out["signals"]}
        for expected in ("asks to change where money goes", "sender domain looks like a known party's but is different",
                         "replies go to a different domain than the sender", "discourages a phone call or asks for secrecy",
                         "a phone number in the message is not one on file"):
            self.assertIn(expected, signals)
        self.assertIn("555-010-0300", out["steps"][1])
        legit = self.ok("wire", "scan", self.file("legit.eml", LEGIT), "--deal", self.deal)
        self.assertEqual((legit["risk"], legit["signals"]), ("low", []))

    def test_the_warning_uses_the_number_on_file_and_lint_catches_gaps(self):
        out = self.ok("wire", "notice", self.deal)
        self.assertIn("title company phone", out["missing"])
        code, lint = self.run_cli("lint", self.file("n1.txt", out["text"]))
        self.assertEqual(code, 1)
        self.assertIn("unfilled placeholders", lint["errors"])
        self.ok("deal", "party", self.deal, "--role", "title", "--name", "Example Title", "--phone", "555-010-0300")
        out = self.ok("wire", "notice", self.deal)
        self.assertEqual(out["missing"], [])
        self.assertIn("call Example Title at 555-010-0300", out["text"])
        self.assertEqual(self.ok("lint", self.file("n2.txt", out["text"]))["errors"], [])


class Market(RealtyTest):
    def test_market_numbers_match_a_hand_count(self):
        out = self.ok("market", self.file("mls.csv", MLS), "--from", "2026-08-01", "--to", "2026-09-30",
                      "--area", "Example City")
        stats = out["stats"]
        # Sold in the window in Example City: 390,000, 460,000 and 285,000.
        self.assertEqual((stats["sold_count"], stats["median_sold_price"]), (3, 390000))
        self.assertEqual((stats["median_list_price_sold"], stats["median_sale_to_list"]), (400000, 97.5))
        self.assertEqual((stats["median_dom_sold"], stats["median_price_per_sqft"]), (12, 195))
        self.assertEqual((stats["active_count"], stats["median_active_list_price"], stats["pending_count"]),
                         (2, 442500, 1))
        # 61 days is 2.0 months; 3 sales make 1.5 a month; 2 active listings last 1.3 months.
        self.assertEqual(stats["months_of_supply"], 1.3)


class RuleFiles(RealtyTest):
    def test_every_rule_file_is_dated_and_sourced(self):
        for path in sorted(DATA.glob("*.json")):
            book = self.realty.Rules.load(path)
            self.assertTrue(book.checked and book.start and book.end, path.name)
            for rule in book.rules:
                self.assertTrue(rule["source"].get("url", "").startswith("https://"), (path.name, rule["id"]))

    def test_quiet_hours_and_revocation_match_the_sources(self):
        book = self.realty.Rules.load(DATA / "texting.json")
        hours = {r["id"]: (r["start"], r["end"]) for r in book.rules if r["kind"] == "quiet-hours"}
        # 47 CFR 64.1200(c)(1); Fla. Stat. 501.616(6)(a); 15 O.S. 775C.4(A)(1); RCW 80.36.390(8).
        self.assertEqual(hours, {"tcpa-quiet-hours": ("08:00", "21:00"), "fl-quiet-hours": ("08:00", "20:00"),
                                 "ok-quiet-hours": ("08:00", "20:00"), "wa-quiet-hours": ("08:00", "20:00")})
        from datetime import date
        self.assertEqual(book.in_force(date(2026, 10, 15), kind="revocation")[0]["in_force_from"], "2025-04-11")

    def test_withdrawn_hud_guidance_is_not_a_rule(self):
        book = json.loads((DATA / "fair-housing.json").read_text(encoding="utf-8"))
        cites = " ".join(r["source"]["cite"] for r in book["rules"])
        self.assertNotIn("91 FR", cites)
        # 91 FR 17291: HUD's digital-platform advertising guidance withdrawn effective 2025-09-17.
        digital = next(w for w in book["withdrawn"] if "Digital Platforms" in w["title"])
        self.assertEqual((digital["issued"], digital["withdrawn_effective"]), ("2024-04-29", "2025-09-17"))

    def test_dates_outside_the_rules_are_refused(self):
        code, out = self.run_cli("cd", "--closing", "2028-03-01")
        self.assertEqual((code, out["code"]), (1, "unsupported_date"))
        code, out = self.run_cli("fair-housing", self.file("good.txt", GOOD_COPY), today="2028-01-03")
        self.assertEqual((code, out["code"]), (1, "unsupported_date"))
        # A deal still shows; its Closing Disclosure date says it is not covered instead of guessing.
        out = self.ok("deal", "add", "--label", "Late St", "--acceptance", "2027-11-20", "--closing", "2028-01-10",
                      "--financed", today="2027-11-20")
        disclosure = next(t for t in out["terms"] if t["term"] == "closing-disclosure")
        self.assertIn("ask the lender", disclosure["rule"])
        self.assertIn("outside the dates", disclosure["rule"])

    def test_usage_errors_print_the_subcommand_usage(self):
        code, out = self.run_cli("deal", "term", "1", "inspection")
        self.assertEqual(code, 2)
        self.assertEqual(out["code"], "usage")
        code, out = self.run_cli("leads", "import")
        self.assertEqual(code, 2)
        self.assertIn("realty leads import", out["usage"])


if __name__ == "__main__":
    unittest.main()
