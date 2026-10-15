"""Tests for the grants skill's command. Network reads are replaced by fakes;
the store and every command run for real in a temporary state directory."""

import contextlib
import email.message
import importlib.machinery
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
import urllib.error
import zipfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "skills" / "grants" / "scripts" / "grants"


def load():
    sys.dont_write_bytecode = True
    loader = importlib.machinery.SourceFileLoader("grants_cli", str(SCRIPT))
    spec = importlib.util.spec_from_loader("grants_cli", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


S3 = "https://prod-grants-gov-chatbot.s3.amazonaws.com/extracts"
PAGE = (f'<a href="{S3}/GrantsDBExtract20261013v2.zip">a</a><a href="{S3}/GrantsDBExtract20261014v2.zip">b</a>'
        '<a href="https://files.example.com/x/GrantsDBExtract20261099v2.zip">c</a>')


def opportunity_xml(number, title, close="", archive="", eligible=("12",), description="", agency="ED",
                    ceiling="100000", forecast=False, cost="No"):
    tag = "OpportunityForecastDetail_1_0" if forecast else "OpportunitySynopsisDetail_1_0"
    close_tag = "EstimatedSynopsisCloseDate" if forecast else "CloseDate"
    parts = [f"<OpportunityID>{number}</OpportunityID>", f"<OpportunityTitle>{title}</OpportunityTitle>",
             f"<OpportunityNumber>EX-{number}</OpportunityNumber>", "<FundingInstrumentType>G</FundingInstrumentType>",
             "<CategoryOfFundingActivity>ED</CategoryOfFundingActivity>", "<CFDANumbers>84.000</CFDANumbers>",
             *[f"<EligibleApplicants>{code}</EligibleApplicants>" for code in eligible],
             f"<AgencyCode>{agency}</AgencyCode>", f"<AgencyName>Example Agency ({agency})</AgencyName>",
             "<PostDate>09012026</PostDate>", f"<{close_tag}>{close}</{close_tag}>" if close else "",
             f"<AwardCeiling>{ceiling}</AwardCeiling>", "<AwardFloor>0</AwardFloor>",
             f"<Description>{description}</Description>",
             f"<CostSharingOrMatchingRequirement>{cost}</CostSharingOrMatchingRequirement>",
             f"<ArchiveDate>{archive}</ArchiveDate>" if archive else ""]
    return f"<{tag}>{''.join(parts)}</{tag}>"


def extract(*items) -> bytes:
    xml = ('<?xml version="1.0" encoding="UTF-8"?><Grants xmlns="http://apply.grants.gov/system/OpportunityDetail-V1.0">'
           + "".join(items) + "</Grants>")
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("GrantsDBExtract20261014v2.xml", xml)
    return buffer.getvalue()


LITERACY = opportunity_xml(1001, "Adult Literacy Expansion", close="11132026", description="Adult literacy services.")
CLOSED = opportunity_xml(1002, "Literacy Pilot", close="09302026", description="Literacy.")
BUSINESS_ONLY = opportunity_xml(1003, "Literacy Technology for Small Firms", close="12012026", eligible=("23",),
                                description="Literacy software.", forecast=True)
ROLLING = opportunity_xml(1004, "Library Literacy Corners", archive="03312027", eligible=("25",),
                          description="Literacy in libraries.")
OTHER_TOPIC = opportunity_xml(1005, "Bridge Inspection Research", close="12012026", agency="DOT",
                              description="Bridges.")
POSTED_TWICE = [opportunity_xml(1006, "Family Literacy Nights", close="01152027", forecast=True,
                                description="Family literacy."),
                opportunity_xml(1006, "Family Literacy Nights", close="01202027", description="Family literacy.")]

NSF_DUE = """<?xml version="1.0" encoding="utf-8"?><rss version="2.0"><channel><title>NSF Upcoming Due Dates</title>
<item><title>Computational and Data-Enabled Science and Engineering (CDS&E)</title>
<link>https://www.nsf.gov/funding/opportunities/cdse-example/pd24-8084</link>
<description><![CDATA[ Full Proposal Deadline Date: October 15, 2026<br/>Program Guidelines: PD 24-8084 ]]></description></item>
<item><title>Graduate Research Fellowship Program (GRFP)</title>
<link>https://www.nsf.gov/funding/opportunities/grfp-example/nsf26-526</link>
<description><![CDATA[ Full Proposal Deadline Date: October 19, 2026<br/> ]]></description></item>
</channel></rss>"""
NSF_NEW = """<?xml version="1.0" encoding="utf-8"?><rss version="2.0"><channel><title>NSF Program Announcements</title>
<item><title>Graduate Research Fellowship Program (GRFP)</title>
<link>https://www.nsf.gov/funding/opportunities/grfp-example/nsf26-526/solicitation</link>
<description><![CDATA[ <P>Document Number: NSF 26-526<BR /></P> ]]></description></item>
</channel></rss>"""


class GrantsTest(unittest.TestCase):
    def setUp(self):
        self.state = tempfile.TemporaryDirectory()
        self.saved = os.environ.get("XDG_STATE_HOME")
        os.environ["XDG_STATE_HOME"] = self.state.name
        self.grants = load()
        self.pages = {}
        self.requests = []
        self.archive = extract(LITERACY, CLOSED, BUSINESS_ONLY, ROLLING, OTHER_TOPIC)
        self.grants.get = self.fake_get
        self.grants.download = self.fake_download

    def tearDown(self):
        if self.saved is None:
            os.environ.pop("XDG_STATE_HOME", None)
        else:
            os.environ["XDG_STATE_HOME"] = self.saved
        self.state.cleanup()

    def fake_get(self, url, timeout=30.0, headers=None):
        self.requests.append(url)
        for prefix, answer in self.pages.items():
            if url.startswith(prefix):
                answer = answer(url) if callable(answer) else answer
                body = answer if isinstance(answer, str) else json.dumps(answer)
                kind = "application/json" if body.lstrip().startswith(("{", "[")) else "text/xml"
                return 200, kind, body
        return 404, "", ""

    def fake_download(self, url, path, limit=0, timeout=0):
        self.requests.append(url)
        Path(path).write_bytes(self.archive)
        return len(self.archive)

    def run_cli(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.grants.main(["--json", "--today", "2026-10-15", *argv])
        text = out.getvalue()
        return code, (json.loads(text) if text.strip().startswith("{") else text)

    def text(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.grants.main(["--today", "2026-10-15", *argv])
        return code, out.getvalue()

    def file(self, name, content):
        path = Path(self.state.name) / name
        path.write_text(content, encoding="utf-8")
        return str(path)

    def feed(self, *extra):
        self.pages["https://www.grants.gov/xml-extract"] = PAGE
        return self.run_cli("feed", "grants-gov", "--force", *extra)


class Sources(GrantsTest):
    def test_extract_url_takes_the_newest_file_on_a_known_host(self):
        self.pages["https://www.grants.gov/xml-extract"] = PAGE
        self.assertEqual(self.grants.extract_url(), f"{S3}/GrantsDBExtract20261014v2.zip")
        self.pages["https://www.grants.gov/xml-extract"] = '<a href="https://files.example.com/GrantsDBExtract20261014v2.zip">'
        with self.assertRaises(self.grants.Failure):
            self.grants.extract_url()

    def test_grants_gov_feed_keeps_open_opportunities_and_filters_by_targets(self):
        self.run_cli("targets", "--entity", "nonprofit", "--keywords", "literacy")
        code, out = self.feed()
        self.assertEqual(code, 0)
        # Closed 1002 is dropped; 1003 is open but lists only small businesses;
        # 1005 is off topic. 1004 has no close date but archives next year.
        self.assertEqual(out["summary"], "4 open opportunities read, 4 new, 2 matching your targets")
        self.assertEqual([o["id"] for o in out["opportunities"]], ["gg-1001", "gg-1004"])
        self.assertEqual(out["opportunities"][0]["days"], 29)
        self.assertEqual(out["opportunities"][1]["deadline"], "none stated")
        shown = self.run_cli("show", "gg-1004")[1]
        self.assertEqual(shown["eligible_applicants"], ["others (see the eligibility note)"])
        self.assertEqual(shown["your_entity"], {"type": "nonprofit", "listed": True, "read_note": True})
        self.assertEqual(self.run_cli("show", "gg-1003")[1]["opportunity"]["status"], "forecasted")

    def test_a_posted_synopsis_replaces_its_forecast(self):
        self.archive = extract(*POSTED_TWICE)
        self.feed()
        row = self.run_cli("show", "gg-1006")[1]["opportunity"]
        self.assertEqual((row["status"], row["deadline"]), ("posted", "2027-01-20"))

    def test_check_prints_only_new_items_and_marks_closed_ones(self):
        self.pages["https://www.grants.gov/xml-extract"] = PAGE
        code, output = self.text("feed", "--check")
        self.assertEqual(code, 0)
        self.assertTrue(output.startswith("new gg-1001 due 2026-11-13 Example Agency (ED): Adult Literacy Expansion"))
        self.assertEqual(self.text("feed", "--check"), (0, ""))
        self.assertEqual(self.text("feed", "--check", "--force"), (0, ""))
        self.archive = extract(LITERACY, opportunity_xml(1007, "Rural Literacy", close="12012026"))
        code, output = self.text("feed", "--check", "--force")
        self.assertEqual(output.splitlines(), ["new gg-1007 due 2026-12-01 Example Agency (ED): Rural Literacy"])
        self.assertFalse(self.run_cli("show", "gg-1004")[1]["opportunity"]["open"])

    def test_a_failed_read_is_reported_by_the_check_and_reads_are_spaced(self):
        code, output = self.text("feed", "--check")
        self.assertEqual(code, 1)
        self.assertIn("failed grants-gov", output)
        self.feed()
        code, out = self.run_cli("feed", "grants-gov")
        self.assertEqual((code, out["code"]), (1, "too_soon"))

    def test_nsf_feeds_parse_due_dates_and_bare_ampersands(self):
        self.pages[self.grants.NSF_DUE] = NSF_DUE
        self.pages[self.grants.NSF_NEW] = NSF_NEW
        code, out = self.run_cli("feed", "nsf-due")
        self.assertEqual(out["summary"], "2 open opportunities read, 2 new, 2 matching your targets")
        first = self.run_cli("show", "nsf-pd24-8084")[1]["opportunity"]
        self.assertEqual((first["title"], first["deadline"], first["deadline_note"], first["number"]),
                         ("Computational and Data-Enabled Science and Engineering (CDS&E)", "2026-10-15",
                          "Full Proposal Deadline Date", "PD 24-8084"))
        code, out = self.run_cli("feed", "nsf")
        self.assertEqual(out["summary"], "1 open opportunity read, 0 new, 0 matching your targets")
        grfp = self.run_cli("show", "nsf-nsf26-526")[1]["opportunity"]
        self.assertEqual((grfp["deadline"], grfp["number"]), ("2026-10-19", "NSF 26-526"))

    def test_a_web_page_in_place_of_a_feed_is_reported(self):
        # On 2026-10-15 Grants.gov's documented RSS addresses answered with the
        # site's Not Found page, served as HTML with status 200.
        self.pages[self.grants.NSF_NEW] = "<!DOCTYPE html><html><body>Not Found</body></html>"
        code, out = self.run_cli("feed", "nsf")
        self.assertEqual((code, out["code"]), (1, "feed_down"))


class PublishedValues(GrantsTest):
    def test_codes_and_lead_time_match_their_official_sources(self):
        # Grants.gov XML extract field guide, https://www.grants.gov/help/xml-extract/ (read 2026-10-15).
        self.assertEqual(self.grants.ELIGIBILITY["12"], "nonprofits having a 501(c)(3) status with the IRS, "
                         "other than institutions of higher education")
        self.assertEqual(self.grants.ELIGIBILITY["23"], "small businesses")
        self.assertEqual(self.grants.ELIGIBILITY["06"], "public and state controlled institutions of higher education")
        self.assertEqual(self.grants.INSTRUMENTS["CA"], "cooperative agreement")
        self.assertEqual(self.grants.CATEGORIES["ISS"], "income security and social services")
        self.assertEqual(sorted(self.grants.ELIGIBILITY), ["00", "01", "02", "04", "05", "06", "07", "08", "11", "12",
                                                           "13", "20", "21", "22", "23", "25", "99"])
        # IRS EO Business Master File guide, https://www.irs.gov/pub/irs-soi/eo-info.pdf (read 2026-10-15).
        self.assertEqual(self.grants.FOUNDATION_CODES[4], "private non-operating foundation")
        self.assertEqual(self.grants.FOUNDATION_CODES[3], "private operating foundation")
        self.assertIn("170(b)(1)(A)(vi)", self.grants.FOUNDATION_CODES[15])
        # "allow up to 10 business days for SAM registration to become active",
        # https://www.grants.gov/applicants/applicant-registration (read 2026-10-15).
        self.assertEqual(self.grants.SAM_BUSINESS_DAYS, 10)

    def test_working_days_skip_weekends(self):
        day = self.grants.date(2026, 10, 15)  # a Thursday
        self.assertEqual(self.grants.working_days(day, self.grants.date(2026, 10, 30)), 11)
        self.assertEqual(self.grants.working_days(day, self.grants.date(2026, 10, 18)), 1)
        self.assertEqual(self.grants.working_days(day, day), 0)


class Decisions(GrantsTest):
    def setUp(self):
        super().setUp()
        self.feed()

    def test_eligibility_and_unmet_musts_end_in_a_named_no_go(self):
        code, out = self.run_cli("decide", "gg-1001", "--eligible", "fail", "--musts", "3/3", "--note", "units of local government only")
        self.assertEqual((out["verdict"], out["state"]), ("no-go: fails eligibility (units of local government only)", "no-go"))
        code, out = self.run_cli("decide", "gg-1004", "--eligible", "pass", "--registration", "pass", "--musts", "4/6",
                                 "--unmet", "three similar contracts in five years", "--unmet", "a $1M performance bond")
        self.assertEqual(out["verdict"], "no-go: 2 of 6 mandatory requirements unmet: three similar contracts in five "
                                         "years; a $1M performance bond")
        self.assertEqual(self.run_cli("decide", "gg-1003", "--musts", "2/3")[0], 2)
        self.assertEqual(self.run_cli("decide", "gg-1003", "--musts", "4/3")[0], 2)

    def test_registration_lead_time_decides_short_deadlines(self):
        self.archive = extract(opportunity_xml(1010, "Literacy Now", close="10232026"))  # 6 working days away
        self.feed()
        out = self.run_cli("decide", "gg-1010", "--eligible", "pass", "--registration", "fail", "--musts", "2/2")[1]
        self.assertTrue(out["verdict"].startswith("no-go: registration is not active and only 6 working days remain"))
        self.assertIn("up to 10 business days", out["verdict"])
        out = self.run_cli("decide", "gg-1001", "--eligible", "pass", "--registration", "fail", "--musts", "2/2")[1]
        self.assertTrue(out["verdict"].startswith("hold: start registration today"))
        self.assertEqual(out["state"], "reviewing")
        self.archive = extract(opportunity_xml(1011, "Literacy Soon", close="10232026"))
        self.feed()
        out = self.run_cli("decide", "gg-1011", "--eligible", "pass", "--musts", "2/2")[1]
        self.assertIn("if it is not active, this is a no-go", out["verdict"])

    def test_effort_fit_and_a_clean_go(self):
        out = self.run_cli("decide", "gg-1001", "--eligible", "pass", "--registration", "pass", "--musts", "5/5",
                           "--effort", "80", "--capacity", "10")[1]
        self.assertEqual(out["verdict"], "no-go: needs 8.0 weeks at 10 hours a week; 3.8 working weeks remain before "
                                         "the submit-early date")
        out = self.run_cli("decide", "gg-1004", "--eligible", "pass", "--registration", "pass", "--musts", "5/5", "--fit", "50")[1]
        self.assertEqual((out["verdict"][:8], out["state"]), ("discuss:", "reviewing"))
        out = self.run_cli("decide", "gg-1003", "--eligible", "pass", "--registration", "pass", "--musts", "5/5", "--fit", "30")[1]
        self.assertEqual(out["verdict"], "no-go: weak fit (30)")
        code, out = self.run_cli("decide", "gg-1003", "--eligible", "pass", "--musts", "5/5")
        self.assertEqual((code, out["code"]), (1, "decided"))
        out = self.run_cli("decide", "gg-1004", "--eligible", "pass", "--registration", "pass", "--musts", "5/5",
                           "--fit", "75", "--effort", "20")[1]
        self.assertEqual((out["verdict"], out["state"]), ("go", "go"))

    def test_a_passed_deadline_is_missed(self):
        self.run_cli("add", "https://example.com/call", "--title", "Old Call", "--funder", "Example Fund",
                     "--deadline", "2026-10-01")
        key = self.run_cli("pipeline")[1]["pursuits"][0]["id"]
        out = self.run_cli("decide", key, "--eligible", "pass", "--musts", "1/1")[1]
        self.assertEqual((out["verdict"], out["state"]), ("no-go: the deadline passed on 2026-10-01", "missed"))


class Pipeline(GrantsTest):
    def test_add_takes_details_from_the_owner_and_never_reads_sam(self):
        self.requests.clear()
        code, out = self.run_cli("add", "https://sam.gov/opp/abc/view")
        self.assertEqual((code, out["code"]), (2, "usage"))
        notice = self.file("notice.txt", "Eligible: small businesses. Proposals due 2026-12-01.")
        code, out = self.run_cli("add", "https://sam.gov/opp/abc/view", "--title", "Facility Repairs",
                                 "--funder", "Example Agency", "--deadline", "2026-12-01", "--text", notice)
        self.assertEqual((code, out["state"], out["deadline"]), (0, "found", "2026-12-01"))
        self.assertIn("does not read that portal", out["note"])
        self.assertEqual(self.requests, [])
        again = self.run_cli("add", "https://example.org/fund", "--title", "Facility Repairs",
                             "--funder", "Example Agency", "--deadline", "rolling")[1]
        self.assertEqual(again["id"], out["id"])
        self.assertIn("small businesses", self.run_cli("show", out["id"], "--full")[1]["description"])
        self.feed()
        stored = self.run_cli("add", "https://www.grants.gov/search-results-detail/1001")[1]
        self.assertEqual((stored["id"], stored["title"]), ("gg-1001", "Adult Literacy Expansion"))

    def test_states_move_forward_and_due_lists_deadlines_and_milestones(self):
        self.feed()
        self.run_cli("decide", "gg-1001", "--eligible", "pass", "--registration", "pass", "--musts", "3/3")
        self.run_cli("status", "gg-1001", "drafting")
        self.run_cli("date", "gg-1001", "questions due", "--on", "2026-10-20")
        self.run_cli("date", "gg-1001", "board sign-off", "--on", "2026-10-12")
        self.run_cli("add", "https://www.grants.gov/search-results-detail/1004")
        due = self.run_cli("due")[1]["due"]
        self.assertEqual([(d["id"], d["action"]) for d in due],
                         [("gg-1001", "overdue: board sign-off"), ("gg-1001", "questions due"),
                          ("gg-1001", "submission deadline: the owner submits early")])
        self.run_cli("date", "gg-1001", "board sign-off", "--done")
        self.assertEqual(len(self.run_cli("due")[1]["due"]), 2)
        code, out = self.run_cli("status", "gg-1001", "awarded")
        self.assertEqual((code, out["code"]), (1, "bad_transition"))
        self.run_cli("status", "gg-1001", "submitted-by-owner", "--note", "confirmation GRANT00000001")
        self.assertEqual(self.run_cli("status", "gg-1001", "no-go")[0], 1)
        self.assertEqual(self.run_cli("status", "gg-1001", "awarded")[0], 0)
        self.run_cli("date", "gg-1001", "year 1 report", "--on", "2026-11-01")
        self.assertIn("year 1 report", [d["action"] for d in self.run_cli("due")[1]["due"]])
        summary = self.run_cli("pipeline")[1]["summary"]
        self.assertEqual(summary, "1 in progress, 0 submitted by the owner, 1 awarded, 0 no-go")

    def test_export_and_program_exit_codes(self):
        self.feed()
        self.run_cli("add", "https://www.grants.gov/search-results-detail/1001")
        code, output = self.text("export")
        self.assertEqual(output.splitlines()[0].split(",")[:6], ["id", "funder", "title", "number", "deadline", "state"])
        self.assertIn("gg-1001", output.splitlines()[1])
        result = subprocess.run([sys.executable, str(SCRIPT), "decide"], capture_output=True, text=True,
                                env={**os.environ, "XDG_STATE_HOME": self.state.name})
        self.assertEqual(result.returncode, 2)
        self.assertIn("code: usage", result.stdout)
        code, out = self.run_cli("status", "gg-1001", "sent")
        self.assertEqual((code, out["code"]), (2, "usage"))
        self.assertIn("id state", out["usage"])


ORG = {"organization": {"name": "Example Family Foundation", "ein": 12345678, "city": "Springfield", "state": "IL",
                        "foundation_code": 4, "ntee_code": "T20", "ruling_date": "1999-01-01", "asset_amount": 5000000,
                        "income_amount": 400000, "tax_period": "2024-12-01"},
       "filings_with_data": [
           {"tax_prd": 202312, "tax_prd_yr": 2023, "formtype": 2, "totrevenue": 450000, "totfuncexpns": 380000,
            "totassetsend": 5100000, "contrpdpbks": 250000, "pdf_url": "https://example.com/990pf.pdf"},
           {"tax_prd": 202212, "tax_prd_yr": 2022, "formtype": 0, "totrevenue": 300000, "totfuncexpns": 290000,
            "totassetsend": 4000000, "contrpdpbks": 99}],
       "filings_without_data": [{"tax_prd": 202412, "tax_prd_yr": 2024, "formtype_str": "990PF",
                                 "pdf_url": "https://example.com/2024.pdf"}]}


class Research(GrantsTest):
    def test_funder_by_ein_shows_type_and_990pf_grants_paid(self):
        self.pages["https://projects.propublica.org/nonprofits/api/v2/organizations/12345678.json"] = ORG
        code, out = self.run_cli("funder", "01-2345678")
        self.assertEqual(code, 0)
        self.assertEqual((out["funder"]["ein"], out["funder"]["type"]), ("01-2345678", "private non-operating foundation"))
        # grants_paid is Form 990-PF Part I line 25, column (a); a Form 990 has no such field.
        self.assertEqual([(f["form"], f["grants_paid"]) for f in out["filings"]], [("990-PF", 250000), ("990", None)])
        self.assertEqual(out["pdf_only"][0]["year"], 2024)
        self.assertIn("ProPublica", out["credit"])
        code, out = self.run_cli("funder", "98-7654321")
        self.assertEqual((code, out["code"]), (1, "not_found"))

    def test_funder_search_and_past_awards(self):
        self.pages["https://projects.propublica.org/nonprofits/api/v2/search.json"] = {
            "total_results": 1, "organizations": [{"strein": "01-2345678", "name": "Example Family Foundation",
                                                   "city": "Springfield", "state": "IL", "ntee_code": "T20"}]}
        out = self.run_cli("funder", "example family", "--state", "il")[1]
        self.assertEqual(out["organizations"][0]["ein"], "01-2345678")
        self.assertIn("state%5Bid%5D=IL", self.requests[-1])
        self.pages["https://api.nsf.gov/services/v1/awards.json"] = {"response": {"metadata": {"totalCount": 1}, "award": [
            {"id": "2600001", "date": "08/05/2026", "awardeeName": "Example University", "awardeeStateCode": "IL",
             "estimatedTotalAmt": "494304", "fundProgramName": "Example Program", "pdPIName": "user_a",
             "piEmail": "user_a@example.com", "title": "Example Study"}]}}
        code, output = self.text("awards", "literacy", "--state", "IL", "--since", "2024")
        self.assertIn("2026-08-05,Example University,IL,494304", output)
        self.assertIn("show-award/?AWD_ID=2600001", output)
        self.assertNotIn("user_a@example.com", output)
        self.assertIn("dateStart=01%2F01%2F2024", self.requests[-1])


class Evidence(GrantsTest):
    def test_check_flags_unbacked_numbers_names_gaps_and_authority(self):
        profile = self.file("profile.md", "Riverbend Literacy Council has served 380 adults a year since 2019. "
                                          "71% advanced two reading levels. Partner: Millbrook Library.")
        out = self.run_cli("evidence", "add", profile, "--kind", "profile")[1]
        self.assertEqual((out["added"], out["evidence"][0]["status"]), (["E1"], "ok"))
        draft = self.file("draft.md", "Since 2019 the Riverbend Literacy Council has served over 500 adults a year, "
                                      "with 71% advancing. We partner with Millbrook Library and Oakdale College. "
                                      "Our budget is [NEEDS DIRECTOR: total]. This application has been approved "
                                      "by the board.")
        code, out = self.run_cli("check", draft)
        self.assertEqual(code, 1)
        self.assertEqual(out["numbers"], ["500"])
        self.assertEqual(out["names"], ["Oakdale College"])
        self.assertEqual(out["gaps"], ["[NEEDS DIRECTOR: total]"])
        self.assertEqual(out["authority"], ["This application has been approved by the board."])
        clean = self.file("clean.md", "Since 2019 Riverbend Literacy Council has served 380 adults a year; 71% "
                                      "advanced two reading levels.")
        self.assertEqual(self.run_cli("check", clean)[0], 0)

    def test_changed_evidence_and_limits_are_reported(self):
        profile = self.file("profile.md", "We served 380 adults in 2025.")
        self.run_cli("evidence", "add", profile)
        Path(profile).write_text("We served 380 adults in 2025 and 410 in 2026.", encoding="utf-8")
        self.assertEqual(self.run_cli("evidence", "list")[1]["evidence"][0]["status"], "changed")
        draft = self.file("draft.md", "We served 380 adults in 2025. " * 10)
        code, out = self.run_cli("check", draft, "--max-words", "20")
        self.assertEqual((code, out["stale_evidence"]), (1, ["E1"]))
        self.assertEqual(out["limits"], ["60 words; the limit is 20"])
        self.assertEqual(self.run_cli("evidence", "add", profile)[1]["evidence"][0]["status"], "ok")

    def test_check_needs_evidence_and_may_quote_the_notice(self):
        draft = self.file("draft.md", "We request $100,000 from Example Agency (ED).")
        self.assertEqual(self.run_cli("check", draft)[1]["code"], "no_evidence")
        self.feed()
        budget = self.file("budget.md", "Total request: USD 100,000.")
        code, out = self.run_cli("check", draft, "--evidence", budget, "--opportunity", "gg-1001")
        self.assertEqual((code, out["numbers"], out["names"]), (0, [], []))


class Network(GrantsTest):
    def test_a_gate_refusal_names_the_host(self):
        module = load()
        headers = email.message.Message()
        headers["Comis-Refusal"] = "read not allowed"

        def refuse(request, timeout=0):
            raise urllib.error.HTTPError(request.full_url, 403, "Forbidden", headers, None)

        saved = module.urllib.request.urlopen
        module.urllib.request.urlopen = refuse
        try:
            with self.assertRaises(module.Failure) as caught:
                module.get("https://projects.propublica.org/nonprofits/api/v2/search.json?q=x")
        finally:
            module.urllib.request.urlopen = saved
        self.assertEqual(caught.exception.code, "refused")
        self.assertIn("projects.propublica.org", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
