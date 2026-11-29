"""Tests for the homeowner skill's command. The store and every command run
for real in a temporary state directory; the HMDA reads are replaced by a
fake. Expected values come from the source each test names."""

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

SKILL = Path(__file__).resolve().parent.parent / "skills" / "homeowner"
SCRIPT = SKILL / "scripts" / "home"
DATA = SKILL / "references" / "data"


def load():
    sys.dont_write_bytecode = True
    loader = importlib.machinery.SourceFileLoader("home_cli", str(SCRIPT))
    spec = importlib.util.spec_from_loader("home_cli", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


HEADER = "section,line,le,cd,paid_to,shopped,category\n"


class HomeTest(unittest.TestCase):
    def setUp(self):
        self.state = tempfile.TemporaryDirectory()
        self.saved = os.environ.get("XDG_STATE_HOME")
        os.environ["XDG_STATE_HOME"] = self.state.name
        self.home = load()
        self.saved_get = self.home.net.get
        self.calls = []

    def tearDown(self):
        self.home.net.get = self.saved_get
        if self.saved is None:
            os.environ.pop("XDG_STATE_HOME", None)
        else:
            os.environ["XDG_STATE_HOME"] = self.saved
        self.state.cleanup()

    def run_cli(self, *argv, today="2026-10-15"):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.home.main(["--json", "--today", today, *argv])
        text = out.getvalue()
        return code, (json.loads(text) if text.strip().startswith("{") else text)

    def text(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.home.main(["--today", "2026-10-15", *argv])
        return code, out.getvalue()

    def file(self, name, content):
        path = Path(self.state.name) / name
        path.write_text(content, encoding="utf-8")
        return str(path)

    def dates(self, out):
        return {row["event"]: row["date"] for row in out["dates"]}

    def no_network(self, *args, **kwargs):
        raise AssertionError("this command must not read the network")


class Dates(HomeTest):
    def test_loan_estimate_due_three_general_business_days_after_application(self):
        # Comment 19(e)(1)(iii)-1: an application received Monday means the
        # Loan Estimate is delivered or mailed by Thursday.
        out = self.run_cli("dates", "--application", "2026-06-01")[1]
        self.assertEqual(self.dates(out)["Loan Estimate delivered or mailed by"], "2026-06-04")
        # Thanksgiving (2026-11-26) is not a general business day, and neither is Saturday.
        out = self.run_cli("dates", "--application", "2026-11-25")[1]
        self.assertEqual(self.dates(out)["Loan Estimate delivered or mailed by"], "2026-12-01")
        # A lender open on Saturdays counts Saturday 2026-11-28.
        out = self.run_cli("dates", "--application", "2026-11-25", "--lender-saturdays")[1]
        self.assertEqual(self.dates(out)["Loan Estimate delivered or mailed by"], "2026-11-30")

    def test_seven_day_wait_counts_saturdays(self):
        # Comment 19(e)(1)(iii)-2: a Loan Estimate delivered Monday, June 1
        # allows consummation on or after Tuesday, June 9 (Saturday counts).
        code, out = self.run_cli("dates", "--le-sent", "2026-06-01", "--in-person", "--closing", "2026-06-08")
        self.assertEqual(code, 0)
        self.assertEqual(self.dates(out)["Earliest closing after the Loan Estimate"], "2026-06-09")
        self.assertEqual(out["checks"][0]["result"], "too_early")
        self.assertTrue(any("bona fide personal financial emergency" in n for n in out["notes"]))

    def test_closing_disclosure_wait_and_mailbox_rule(self):
        # Comment 19(f)(1)(ii)-1: hand-delivered Monday, consummation Thursday.
        out = self.run_cli("dates", "--cd-sent", "2026-11-16", "--in-person", "--closing", "2026-11-19")[1]
        self.assertEqual(self.dates(out)["Earliest closing after the Closing Disclosure"], "2026-11-19")
        self.assertEqual(out["checks"][0]["result"], "ok")
        # Comment 19(f)(1)(ii)-2: mailed the Thursday before is received Monday;
        # mailed that Monday is too late for a Thursday closing.
        out = self.run_cli("dates", "--cd-sent", "2026-11-12", "--closing", "2026-11-19")[1]
        self.assertEqual(self.dates(out)["Closing Disclosure counts as received"], "2026-11-16")
        self.assertEqual(out["checks"][0]["result"], "ok")
        self.assertEqual(self.dates(out)["Closing Disclosure mailed or emailed by"], "2026-11-12")
        out = self.run_cli("dates", "--cd-sent", "2026-11-16", "--closing", "2026-11-19")[1]
        self.assertEqual(out["checks"][0]["result"], "too_early")

    def test_fixed_date_holiday_counts_on_its_own_date_under_the_precise_rule(self):
        # 2026-07-04 is a Saturday. Comment 2(a)(6)-2: the observed Friday,
        # July 3, is a business day for the waiting periods; July 4 is not.
        out = self.run_cli("dates", "--cd-sent", "2026-07-02", "--closing", "2026-07-09")[1]
        got = self.dates(out)
        self.assertEqual(got["Closing Disclosure counts as received"], "2026-07-07")
        self.assertEqual(got["Closing Disclosure must be received by"], "2026-07-06")
        self.assertEqual(got["Closing Disclosure mailed or emailed by"], "2026-07-01")
        # Under the general rule the observed Friday is a holiday.
        out = self.run_cli("dates", "--application", "2026-07-02")[1]
        self.assertEqual(self.dates(out)["Loan Estimate delivered or mailed by"], "2026-07-08")

    def test_refusals_and_text_output(self):
        code, out = self.run_cli("dates", "--closing", "2028-03-01")
        self.assertEqual((code, out["code"]), (1, "unsupported_date"))
        code, out = self.run_cli("dates")
        self.assertEqual((code, out["code"]), (2, "usage"))
        code, text = self.text("dates", "--closing", "2026-11-19")
        self.assertEqual(code, 0)
        self.assertIn("Closing Disclosure must be received by,2026-11-16,Monday", text)
        self.assertIn("help[2]:\n  home le-cd", text)


class LoanEstimateAgainstClosingDisclosure(HomeTest):
    def compare(self, rows, *flags):
        return self.run_cli("le-cd", self.file("lecd.csv", HEADER + rows), "--closing", "2026-11-20", *flags)

    def test_ten_percent_is_an_aggregate_and_counts_omitted_fees(self):
        # Comment 19(e)(3)(ii)-2, example i: a $300 settlement-agent estimate in
        # a $1,000 ten-percent total may exceed $330 if the total stays within $1,100.
        rows = ("C,Settlement agent fee,300,400,third_party,list,\n"
                "C,Lender's title insurance,550,540,third_party,list,\n"
                "E,Recording fees,150,150,government,,\n")
        out = self.compare(rows)[1]
        self.assertEqual(out["ten_percent"], {"estimated": 1000, "paid": 1090, "limit": 1100, "excess": 0})
        self.assertEqual(out["possible_refund"], 0)
        # Example ii: a $10 notary fee left off the estimate still counts.
        out = self.compare(rows + "C,Notary fee,,10,third_party,list,\n")[1]
        self.assertEqual((out["ten_percent"]["paid"], out["ten_percent"]["excess"]), (1100, 0))
        out = self.compare(rows + "C,Notary fee,,35,third_party,list,\n")[1]
        self.assertEqual(out["ten_percent"]["excess"], 25)
        self.assertIn("refund within 60 days", out["summary"])
        self.assertEqual(out["refund_by"], "2027-01-19")

    def test_zero_tolerance_affiliates_transfer_taxes_and_lender_credits(self):
        rows = ("A,Origination fee,1200,1450,lender,,\n"
                "C,Title settlement fee,800,900,affiliate,list,\n"
                "E,Transfer taxes,0,500,government,,\n"
                "J,Lender credits,750,500,lender,,\n")
        out = self.compare(rows)[1]
        # Comment 19(e)(3)(i)-1: lender fees, affiliate fees and transfer taxes
        # have zero tolerance.
        self.assertEqual(out["zero_tolerance"], {"lines_over": 3, "excess": 850})
        # Comment 19(e)(3)(i)-5: $750 of credits estimated and $500 given is
        # a $250 increased charge.
        self.assertEqual(out["lender_credits"]["shortfall"], 250)
        self.assertEqual(out["possible_refund"], 1100)
        flags = {c["line"]: c["flag"] for c in out["charges"]}
        self.assertEqual(flags["Transfer taxes"], "over the estimate")

    def test_a_service_never_performed_leaves_the_estimated_total(self):
        # Comment 19(e)(3)(ii)-5: an estimated $100 pest inspection that was not
        # obtained comes out of the estimated total.
        rows = ("C,Pest inspection,100,,third_party,list,\n"
                "C,Settlement agent fee,900,1080,third_party,list,\n")
        out = self.compare(rows)[1]
        self.assertEqual(out["ten_percent"], {"estimated": 900, "paid": 1080, "limit": 990, "excess": 90})

    def test_unlimited_and_unclassified_lines(self):
        rows = ("F,Prepaid interest,400,600,lender,,\n"
                "F,Homeowner's insurance premium,1200,1500,third_party,,\n"
                "G,Initial escrow payment at closing,2000,2600,,,\n"
                "C,Survey,300,450,third_party,own,\n"
                "F,Mortgage insurance premium,0,300,third_party,,\n"
                "A,Underwriting fee,500,600,lender,,\n")
        out = self.compare(rows)[1]
        buckets = {c["line"]: c["tolerance"] for c in out["charges"]}
        self.assertEqual(buckets["Prepaid interest"], "unlimited")
        self.assertEqual(buckets["Survey"], "unlimited")
        self.assertEqual(buckets["Mortgage insurance premium"], "unknown")
        self.assertEqual(out["possible_refund"], 100)
        self.assertIn("at least", out["summary"])
        self.assertEqual(len(out["unclassified"]), 1)
        # The category column settles it.
        out = self.compare(rows.replace("F,Mortgage insurance premium,0,300,third_party,,",
                                        "F,Mortgage insurance premium,0,300,third_party,,zero"))[1]
        self.assertEqual((out["possible_refund"], out["unclassified"]), (400, []))

    def test_term_changes_that_restart_the_wait(self):
        # 12 CFR 1026.19(f)(2)(ii) and 1026.22(a)(2)-(3).
        rows = ("terms,apr,6.62,6.82,,,\n"
                "terms,loan_product,30 Year Fixed Rate,5/1 Adjustable Rate,,,\n"
                "terms,prepayment_penalty,no,yes,,,\n"
                "terms,interest_rate,6.5,6.5,,,\n")
        out = self.compare(rows)[1]
        flags = {t["term"]: t["flag"] for t in out["terms"]}
        self.assertIn("more than the 0.125 tolerance", flags["apr"])
        self.assertIn("new three-business-day wait", flags["loan_product"])
        self.assertIn("prepayment penalty added", flags["prepayment_penalty"])
        self.assertEqual(flags["interest_rate"], "")
        out = self.compare(rows, "--irregular")[1]
        self.assertEqual({t["term"]: t["flag"] for t in out["terms"]}["apr"], "APR changed within the tolerance")

    def test_template_is_written_once_and_bad_rows_are_refused(self):
        code, out = self.run_cli("le-cd", "--template")
        self.assertEqual(code, 0)
        self.assertTrue(Path(out["template"]).read_text().startswith("# Fill le and cd"))
        self.assertEqual(self.run_cli("le-cd", "--template")[1]["code"], "exists")
        code, out = self.compare("C,Survey,300,450,third_party,maybe,\n")
        self.assertEqual((code, out["code"]), (1, "bad_row"))


def closed_form_balance(amount, rate, months, n):
    r = rate / 1200
    pay = round(amount * r / (1 - (1 + r) ** -months), 2)
    return amount * (1 + r) ** n - pay * ((1 + r) ** n - 1) / r


class AmortizationAndPmi(HomeTest):
    def test_schedule_matches_the_cfpb_amortize_example(self):
        # cfpb/amortize README (CC0): $180,000 at 4.25% for 360 months gives a
        # $885.49 payment and, after 60 months, $36,583.36 interest and a
        # $163,453.85 balance (unrounded); monthly rounding moves it by cents.
        pay, rows = self.home.schedule(180000, 4.25, 360)
        self.assertEqual(pay, 885.49)
        self.assertAlmostEqual(sum(r[1] for r in rows[:60]), 36583.36, delta=1.0)
        self.assertAlmostEqual(rows[59][4], 163453.85, delta=1.0)
        self.assertEqual((len(rows), rows[-1][4]), (360, 0))
        out = self.run_cli("amortize", "--amount", "180000", "--rate", "4.25", "--years", "30", "--extra", "200",
                           "--first-payment", "2026-12-01")[1]
        self.assertEqual(out["payoff"], "2056-11-01")
        self.assertGreater(out["with_extra"]["months_saved"], 100)
        self.assertGreater(out["with_extra"]["interest_saved"], 40000)

    def test_pmi_dates_follow_the_homeowners_protection_act(self):
        argv = ("pmi", "--amount", "360000", "--rate", "6.5", "--years", "30", "--price", "400000",
                "--appraisal", "410000", "--closing", "2026-10-30", "--first-payment", "2026-12-01")
        out = self.run_cli(*argv)[1]
        # 12 U.S.C. 4901(12): original value is the lesser of price and appraisal.
        self.assertEqual(out["original_value"], 400000)
        got = self.dates(out)
        # 4901(2)(A)(i) and 4901(18)(A): the first scheduled payment at or
        # below 80% and 78% of original value, checked against the closed form.
        n80 = next(n for n in range(1, 361) if closed_form_balance(360000, 6.5, 360, n) <= 320000)
        n78 = next(n for n in range(1, 361) if closed_form_balance(360000, 6.5, 360, n) <= 312000)
        due = lambda n: self.home.add_months(self.home.date(2026, 12, 1), n - 1).isoformat()  # noqa: E731
        self.assertEqual(got["You may ask in writing to cancel (scheduled 80 percent)"], due(n80))
        self.assertEqual(got["PMI ends automatically (scheduled 78 percent)"], due(n78))
        # 4902(c): the first day of the month after the midpoint, payment 181.
        self.assertEqual(got["PMI ends at the latest (midpoint)"], "2041-12-01")
        # 4902(e)(2) and (f)(1): 30 and 45 days after termination.
        self.assertEqual(got["No PMI payment due after"],
                         (self.home.date.fromisoformat(due(n78)) + self.home.timedelta(days=30)).isoformat())
        # Extra payments bring the request date forward but not the automatic date.
        out = self.run_cli(*argv, "--extra", "300", "--track")[1]
        got = self.dates(out)
        actual = got["With your extra payments, 80 percent is reached (actual payments)"]
        self.assertLess(actual, due(n80))
        self.assertEqual(got["PMI ends automatically (scheduled 78 percent)"], due(n78))
        self.assertEqual(out["tracked"], [due(n80), due(n78)])

    def test_pmi_scope_and_refusals(self):
        base = ("pmi", "--amount", "300000", "--rate", "6", "--years", "30", "--price", "350000",
                "--closing", "2026-10-30", "--first-payment", "2026-12-01")
        out = self.run_cli(*base, "--insurance", "fha")[1]
        self.assertIn("4901(13)", out["cite"])
        out = self.run_cli(*base, "--insurance", "lender")[1]
        self.assertIn("4905(b)", out["cite"])
        code, out = self.run_cli(*base[:-4], "--closing", "1999-01-15", "--first-payment", "1999-03-01")
        self.assertEqual((code, out["code"]), (1, "unsupported_date"))
        code, out = self.run_cli(*base, "--refinance")
        self.assertEqual((code, out["code"]), (2, "usage"))
        # A high-risk loan above the conforming limit ends at 77 percent (4902(g)(1)(B)).
        out = self.run_cli(*base, "--high-risk", "--nonconforming")[1]
        self.assertIn("PMI ends (high-risk loan above the conforming limit, 77 percent)", self.dates(out))
        self.assertEqual(out["request_conditions"], [])


class OffersAndLimits(HomeTest):
    def test_compare_by_holding_period_with_breakeven_and_apr_check(self):
        code, out = self.run_cli("compare", "--amount", "400000", "--years", "30", "--hold", "10",
                                 "--offer", "name=Points,rate=6.0,points=2,fees=2000",
                                 "--offer", "name=No points,rate=6.5,fees=2000,apr=6.70")
        self.assertEqual(code, 0)
        self.assertEqual(out["offers"][0]["offer"], "Points")
        by = {row["years"]: row["cheapest"] for row in out["by_holding_period"]}
        self.assertEqual((by[3], by[10]), ("No points", "Points"))
        months = int(out["breakeven"][0]["pays_back_after"].split()[0])
        self.assertTrue(36 < months < 120)
        self.assertEqual(out["offers"][0]["upfront"], 10000)
        # With no prepaid charges the APR is the note rate; $2,000 of fees on
        # $400,000 adds about 0.02 points, so 6.70 is flagged as worth asking about.
        self.assertEqual(self.home.apr_estimate(400000, 6.5, 360, 0), 6.5)
        self.assertTrue(any("No points" in n and "Ask the lender" in n for n in out["notes"]))

    def test_conforming_limits_match_fhfa(self):
        # FHFA 2026 release: baseline $832,750, ceiling $1,249,125; 2026 county
        # list: Boulder County, CO $879,750; Honolulu $1,249,125.
        out = self.run_cli("limits", "--county", "Boulder County", "--state", "co", "--amount", "900000")[1]
        self.assertEqual((out["baseline"], out["ceiling"]), (832750, 1249125))
        self.assertEqual(out["county"], {"fips": "08013", "name": "BOULDER COUNTY", "state": "CO", "limit": 879750})
        self.assertEqual((out["loan"]["conforming"], out["loan"]["over_by"]), (False, 20250))
        self.assertEqual(self.run_cli("limits", "--county", "15003")[1]["county"]["limit"], 1249125)
        # FHFA 2025 release: baseline $806,500; 2025 list: Boulder $862,500.
        out = self.run_cli("limits", "--year", "2025", "--county", "08013")[1]
        self.assertEqual((out["baseline"], out["county"]["limit"]), (806500, 862500))
        # FHFA 2027 release (2026-11-24): baseline $855,400, ceiling $1,283,100; 2027 county
        # list: Boulder County, CO $885,500; Honolulu $1,283,100.
        out = self.run_cli("limits", "--year", "2027", "--county", "08013", "--amount", "880000")[1]
        self.assertEqual((out["baseline"], out["ceiling"], out["county"]["limit"]), (855400, 1283100, 885500))
        self.assertTrue(out["loan"]["conforming"])
        self.assertEqual(self.run_cli("limits", "--year", "2027", "--county", "15003")[1]["county"]["limit"], 1283100)
        self.assertEqual(self.run_cli("limits", "--year", "2028")[1]["code"], "unsupported_year")
        self.assertEqual(self.run_cli("limits", "--county", "Boulder")[1]["code"], "usage")


CSV_HEAD = ("activity_year,lei,county_code,loan_type,loan_purpose,lien_status,open-end_line_of_credit,reverse_mortgage,"
            "business_or_commercial_purpose,loan_amount,interest_rate,total_loan_costs,origination_charges,"
            "discount_points,lender_credits,loan_term,occupancy_type,total_units\n")


def hmda_csv(rows):
    return CSV_HEAD + "".join(
        f"2024,LEI1,08013,{t},1,{lien},2,2,2,{amount},{rate},{cost},{orig},{points},{credits},{term},{occ},1\n"
        for t, lien, amount, rate, cost, orig, points, credits, term, occ in rows)


SAMPLE = [  # loan_type, lien, amount, rate, total_loan_costs, origination, points, credits, term, occupancy
    ("1", "1", "405000.0", "6.5", "3000.00", "1000.00", "", "", "360", "1"),
    ("1", "1", "505000.0", "6.625", "4000.00", "1500.00", "2000.00", "", "360", "1"),
    ("2", "1", "355000.0", "6.25", "5000.00", "2000.00", "", "500.00", "360", "1"),
    ("1", "1", "605000.0", "6.75", "6000.00", "2500.00", "3000.00", "", "360", "1"),
    ("1", "1", "455000.0", "7.0", "7000.00", "3000.00", "", "", "360", "1"),
    ("1", "2", "105000.0", "8.0", "900.00", "100.00", "", "", "360", "1"),     # second lien: out
    ("1", "1", "405000.0", "7.5", "9000.00", "4000.00", "", "", "360", "3"),   # investment: out
    ("1", "1", "305000.0", "5.9", "NA", "NA", "", "", "180", "1"),             # 15-year: out by default
]


class Benchmark(HomeTest):
    def fake(self, count=None, body=None, status=200):
        body = hmda_csv(SAMPLE) if body is None else body
        total = len(SAMPLE) if count is None else count

        def get(url, timeout=30.0, headers=None, max_bytes=8_000_000):
            self.calls.append(url)
            if "/aggregations?" in url:
                return 200, "application/json", json.dumps(
                    {"aggregations": [{"count": total, "sum": 1.0, "actions_taken": "1", "loan_purposes": "1"}]})
            return status, "text/csv", body
        self.home.net.get = get

    def test_bench_reads_hmda_and_filters_the_loans(self):
        self.fake()
        code, out = self.run_cli("bench", "--county", "Boulder", "--state", "CO", "--year", "2024", "--costs", "4500",
                                 "--rate", "6.6")
        self.assertEqual(code, 0)
        self.assertEqual(len(self.calls), 2)
        self.assertTrue(self.calls[0].startswith("https://ffiec.cfpb.gov/v2/data-browser-api/view/aggregations?"))
        self.assertIn("counties=08013", self.calls[1])
        self.assertIn("actions_taken=1", self.calls[1])
        self.assertIn("loan_purposes=1", self.calls[1])
        self.assertEqual(out["loans"], 5)
        stats = {row["measure"]: row for row in out["benchmark"]}
        self.assertEqual(stats["Total loan costs (A+B+C)"]["median"], 5000)
        self.assertEqual(stats["Discount points, loans that paid them"]["loans"], 2)
        self.assertEqual(stats["Interest rate"]["median"], 6.625)
        self.assertEqual({y["item"]: y["loans_at_or_below"] for y in out["yours"]},
                         {"your total loan costs": "40%", "your interest rate": "40%"})
        self.assertTrue(any("not a quote" in c for c in out["caveats"]))
        # The second ask comes from the store, with a narrower filter.
        out = self.run_cli("bench", "--county", "08013", "--year", "2024", "--product", "fha")[1]
        self.assertEqual((len(self.calls), out["loans"]), (2, 1))

    def test_bench_refuses_short_reads_and_unpublished_years(self):
        self.fake(count=50)
        code, out = self.run_cli("bench", "--county", "08013", "--year", "2024")
        self.assertEqual((code, out["code"]), (1, "incomplete"))
        code, out = self.run_cli("bench", "--county", "08013", "--year", "2026")
        self.assertEqual((code, out["code"]), (1, "unsupported_year"))
        self.fake(status=500)
        code, out = self.run_cli("bench", "--county", "08013", "--year", "2023")
        self.assertEqual((code, out["code"]), (1, "upstream"))
        code, out = self.run_cli("bench", "--county", "08013", "--year", "2024", today="2028-02-01")
        self.assertEqual((code, out["code"]), (1, "unsupported_date"))

    def test_other_commands_never_read_the_network(self):
        self.home.net.get = self.no_network
        self.assertEqual(self.run_cli("dates", "--closing", "2026-11-19")[0], 0)
        self.assertEqual(self.run_cli("limits", "--county", "08013")[0], 0)
        self.assertEqual(self.run_cli("amortize", "--amount", "100000", "--rate", "5", "--years", "15")[0], 0)
        source = SCRIPT.read_text()
        for word in ("urlopen", "urllib.request", "http.client", "socket"):
            self.assertNotIn(word, source)


COMPS = """label,sale_date,price,sqft,year_built,beds,baths,lot_sqft,distance_mi,sale_type,buyer,seller,prior_sale_date,assessed
12 Oak St,2026-03-10,410000,1850,1995,3,2,6000,0.3,,Kim Lee,Ann Ray,,405000
40 Elm St,2025-11-02,398000,1800,1992,3,2,5800,0.2,,Bo Diaz,Cy Park,,402000
7 Ash Ct,2026-05-20,425000,1950,1998,4,2.5,6500,0.4,,Dee Fox,Eli Gray,,431000
91 Pine Rd,2025-09-15,389000,1760,1990,3,2,5500,0.5,,Fay Hunt,Gus Ives,2025-03-01,399000
3 Birch Ln,2026-01-12,300000,1820,1994,3,2,6000,0.3,,Hal Jones,Ida Jones,,
5 Cedar Way,2024-02-01,350000,1800,1993,3,2,6000,0.3,,Jo King,Kai Lam,,
8 Maple Dr,2026-02-14,415000,1900,1996,3,2,6100,0.4,foreclosure,Example Bank,Lu Moss,,
22 Spruce St,2026-04-01,520000,1880,1995,3,2,6000,0.3,,Mo Nash,Ned Owen,,
19 Fir Ave,2026-02-20,395000,2500,1994,4,3,6000,0.3,,Ola Pratt,Pat Quinn,,
"""


class PropertyTax(HomeTest):
    def comps(self, *flags, content=COMPS):
        return self.run_cli("comps", self.file("comps.csv", content), "--sqft", "1850", "--year-built", "1994",
                            "--valuation-date", "2026-01-01", *flags)

    def test_screening_follows_the_adapted_criteria(self):
        out = self.comps("--assessed", "455000")[1]
        why = {row["label"]: row["why"] for row in out["left_out_sales"]}
        self.assertEqual(why["3 Birch Ln"], "buyer and seller share a family name")
        self.assertEqual(why["5 Cedar Way"], "sold more than 18 months from the valuation date")
        self.assertEqual(why["8 Maple Dr"], "not an open-market sale (foreclosure)")
        self.assertEqual(why["19 Fir Ave"], "size differs by more than 20 percent")
        self.assertEqual(why["22 Spruce St"], "price per square foot is far from the other sales")
        warnings = {row["label"]: row["warnings"] for row in out["sales"]}
        self.assertIn("resold within a year", warnings["91 Pine Rd"])
        self.assertEqual(out["usable_sales"], 4)

    def test_go_decision_with_adjustments_toward_the_subject(self):
        out = self.comps("--assessed", "455000", "--per-sqft", "100", "--tax-rate", "1.2", "--save", "2026 notice")[1]
        self.assertEqual(out["verdict"], "go")
        self.assertEqual(out["central_basis"], "median adjusted sale")
        adjusted = {row["label"]: row["adjusted"] for row in out["sales"]}
        # 7 Ash Ct is 100 square feet larger than the subject: adjusted down $10,000.
        self.assertEqual(adjusted["7 Ash Ct"], 415000)
        self.assertEqual(adjusted["40 Elm St"], 403000)
        # Low-end opinion: average of the lower half of adjusted prices, to $1,000.
        self.assertEqual(out["low_end_opinion"], round((398000 + 403000) / 2 / 1000) * 1000)
        over = out["over_assessment"]["dollars"]
        self.assertAlmostEqual(out["tax_change_estimate"], over * 0.012, places=1)
        self.assertEqual(out["saved"], "2026 notice")
        self.assertIn("age (--per-year)", out["not_adjusted"])

    def test_no_go_when_sales_support_the_assessment_or_are_too_few(self):
        out = self.comps("--assessed", "40000", "--ratio", "0.1")[1]
        self.assertEqual((out["market_value_implied"], out["verdict"]), (400000, "no-go"))
        self.assertIn("support the assessment", out["reason"])
        out = self.comps("--assessed", "420000")[1]
        self.assertEqual(out["verdict"], "borderline")
        few = "\n".join(COMPS.splitlines()[:3]) + "\n"
        out = self.comps("--assessed", "455000", content=few)[1]
        self.assertEqual(out["verdict"], "no-go")
        self.assertIn("Fewer than 3", out["reason"])
        self.assertEqual(self.comps("--assessed", "455000", "--valuation-date", "2030-01-01")[1]["code"],
                         "unsupported_date")


class TrackerLintAndData(HomeTest):
    def test_deadline_tracker_and_due(self):
        out = self.run_cli("deadline", "--from", "2026-09-01", "--days", "60", "--label", "2026 appeal")[1]
        self.assertEqual(out["due"], "2026-10-31")
        self.run_cli("track", "add", "--kind", "closing", "--label", "Closing Disclosure", "--due", "2026-10-01")
        out = self.run_cli("due", "--within", "30")[1]
        self.assertEqual([(i["label"], i["status"]) for i in out["items"]],
                         [("Closing Disclosure", "late"), ("2026 appeal", "due")])
        self.assertEqual(self.run_cli("track", "done", "2")[0], 0)
        self.assertEqual(len(self.run_cli("due")[1]["items"]), 1)
        code, out = self.run_cli("track", "add", "--kind", "other", "--label", "loan 1234567890", "--due", "2026-11-01")
        self.assertEqual((code, out["code"]), (2, "usage"))
        # A Saturday deadline moves to Monday only when asked.
        self.assertEqual(self.run_cli("deadline", "--from", "2026-06-02", "--days", "60", "--roll")[1]["due"],
                         "2026-08-03")

    def test_lint_checks_numbers_brackets_and_appeal_arguments(self):
        draft = self.file("letter.txt", "Dear Board,\nThe assessed value of $455,000 is above the sales, which "
                          "indicate $401,000. My taxes went up and it is a hardship. Loan [loan number].\n")
        sources = self.file("comps.txt", "Assessed 455,000. Central value 407,000.")
        out = self.run_cli("lint", draft, "--sources", sources, "--kind", "appeal")[1]
        self.assertEqual(out["verdict"], "fix first")
        self.assertEqual(out["unbacked_numbers"], ["$401,000"])
        self.assertIn("unfilled [brackets] from the template", out["errors"])
        self.assertTrue(any("taxes went up" in w for w in out["warnings"]))

    def test_every_rule_file_is_dated_and_sourced(self):
        for name in ("trid", "hpa", "loan-limits", "hmda", "appeal"):
            data = json.loads((DATA / f"{name}.json").read_text())
            self.assertEqual(data["checked"], "2026-11-29" if name == "loan-limits" else "2026-10-15", name)
            self.assertTrue(data["covers"]["from"] and data["covers"]["until"], name)
            for rule in data["rules"]:
                self.assertTrue(rule["source"]["cite"], (name, rule["id"]))
                self.assertTrue(rule["source"]["url"].startswith("https://"), (name, rule["id"]))
        limits = json.loads((DATA / "loan-limits.json").read_text())
        self.assertGreater(len(limits["counties"]["2026"]), 3200)
        self.assertTrue(all(len(v) == 6 for v in limits["counties"]["2026"].values()))
        out = self.run_cli("rules", "--file", "trid")[1]
        self.assertEqual(len(out["files"]), 5)
        self.assertIn("tol-ten", [r["id"] for r in out["rules"]])


if __name__ == "__main__":
    unittest.main()
