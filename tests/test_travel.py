"""Tests for the travel skill's command. Network reads are replaced by fakes;
the rule files, the airport table, the store and every command run for real
in a temporary state directory. Amounts and thresholds are checked against
the legal text that states them, cited beside each test."""

import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "travel" / "scripts" / "trip"
DATA = ROOT / "skills" / "travel" / "references" / "data"


def load():
    sys.dont_write_bytecode = True
    loader = importlib.machinery.SourceFileLoader("trip_cli", str(SCRIPT))
    spec = importlib.util.spec_from_loader("trip_cli", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


US_ADVISORY = [{"Title": "France - Level 2: Exercise Increased Caution", "Category": ["FR"],
                "Summary": "<p>Exercise increased caution in <b>France</b>.</p>",
                "Link": "https://travel.state.gov/example-france", "Published": "2026-05-27T20:00:00-04:00",
                "Updated": "2026-05-27T20:00:00-04:00"}]
UK_FRANCE = {"title": "France travel advice", "base_path": "/foreign-travel-advice/france",
             "public_updated_at": "2026-08-11T10:17:02+01:00",
             "details": {"alert_status": [], "change_description": "Updated entry requirements.",
                         "parts": [{"slug": "entry-requirements", "body":
                                    "<p>Intro.</p><h2>Passport validity requirements</h2><p>Your passport must have "
                                    "an expiry date at least 3 months after the date you plan to leave the Schengen "
                                    "area.</p><h2>Visa requirements</h2><p>No visa for 90 days.</p>"}]}}
CA_FEED = {"metadata": {}, "data": {"FR": {"advisory-state": 1, "date-published": {"date": "2026-10-13 07:46:59"},
                                           "eng": {"name": "France", "url-slug": "france",
                                                   "advisory-text": "Exercise a high degree of caution",
                                                   "recent-updates": "Editorial change"}}}}
US_THAILAND = [{"tag": "TH", "last_update_date": "Last Updated: August 20, 2026",
                "entry_exit_requirements": "<p>We strongly recommend that your passport be valid for at least six "
                                           "months beyond the date of your arrival in Thailand.</p>"}]


class TripTest(unittest.TestCase):
    def setUp(self):
        self.state = tempfile.TemporaryDirectory()
        self.saved = os.environ.get("XDG_STATE_HOME")
        os.environ["XDG_STATE_HOME"] = self.state.name
        self.trip = load()
        self.pages = {}
        self.requests = []
        self.trip.get_json = self.fake_get_json

    def tearDown(self):
        if self.saved is None:
            os.environ.pop("XDG_STATE_HOME", None)
        else:
            os.environ["XDG_STATE_HOME"] = self.saved
        self.state.cleanup()

    def fake_get_json(self, url, timeout=30.0, headers=None):
        self.requests.append(url)
        for prefix, answer in self.pages.items():
            if url.startswith(prefix):
                if isinstance(answer, Exception):
                    raise answer
                return answer
        raise self.trip.Failure("not_found", "example.com has nothing at that address.")

    def run_cli(self, *argv, today="2026-10-15"):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.trip.main(["--json", "--today", today, *argv])
        return code, json.loads(out.getvalue())

    def text(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.trip.main(list(argv))
        return code, out.getvalue()

    def rights(self, *argv):
        code, out = self.run_cli("rights", *argv)
        self.assertEqual(code, 0, out)
        return {row["regime"]: row for row in out["regimes"]}, out

    def file(self, name, content):
        path = Path(self.state.name) / name
        path.write_text(content, encoding="utf-8")
        return str(path)


class Distance(TripTest):
    def test_great_circle_on_a_sphere_of_6371_km(self):
        # One degree of the equator is 2*pi*6371/360 km; pole to equator is a quarter circle.
        one_degree = self.trip.great_circle_km({"lat": 0, "lon": 0}, {"lat": 0, "lon": 1})
        self.assertAlmostEqual(one_degree, 111.195, places=2)
        quarter = self.trip.great_circle_km({"lat": 90, "lon": 0}, {"lat": 0, "lon": 0})
        self.assertAlmostEqual(quarter, 10007.54, places=1)

    def test_connecting_flights_measure_first_departure_to_final_destination(self):
        # Bossen, C-559/16: only the first departure and final destination count.
        direct = self.trip.itinerary(["FRA", "JFK"])
        connecting = self.trip.itinerary(["FRA", "LHR", "JFK"])
        self.assertEqual(direct["distance_km"], connecting["distance_km"])
        self.assertEqual(len(connecting["legs"]), 2)
        code, out = self.run_cli("distance", "LHR", "JFK")
        self.assertEqual((code, out["distance_km"]), (0, 5540))

    def test_unknown_airport_is_a_usage_error(self):
        code, out = self.run_cli("distance", "LHR", "ZZZ")
        self.assertEqual((code, out["code"]), (2, "usage"))
        self.assertIn("trip airport", out["message"])
        code, out = self.run_cli("airport", "heathrow")
        self.assertEqual(out["airports"][0]["iata"], "LHR")


class EuropeanRules(TripTest):
    def test_eu261_amounts_by_distance_band(self):
        # Regulation (EC) No 261/2004 Art. 7(1): EUR 250 up to 1,500 km; EUR 400 for intra-Community flights
        # over 1,500 km and others of 1,500-3,500 km; EUR 600 otherwise.
        cases = (("FRA", "LHR", "EUR 250"), ("FRA", "ATH", "EUR 400"), ("FRA", "JFK", "EUR 600"),
                 ("CDG", "RUN", "EUR 400"))
        for origin, destination, amount in cases:
            rows, _ = self.rights("--from", origin, "--to", destination, "--date", "2026-09-10", "--event", "delay",
                                  "--arrival-delay", "5:00", "--carrier", "eu")
            self.assertEqual(rows["eu261"]["amount"], amount, (origin, destination))

    def test_delay_threshold_is_three_hours_or_more_until_the_reform(self):
        # Sturgeon, C-402/07 and C-432/07, ruling 2: "three hours or more".
        for delay, applies in (("2:59", "not due"), ("3:00", "due unless the airline proves extraordinary circumstances")):
            rows, _ = self.rights("--from", "FRA", "--to", "LHR", "--date", "2026-09-10", "--event", "delay",
                                  "--arrival-delay", delay)
            self.assertEqual(rows["eu261"]["result"], applies, delay)

    def test_reform_applies_from_23_october_2027_with_more_than_three_hours(self):
        # Regulation (EU) 2026/2202 Art. 3 (applies from 23 October 2027) and new Art. 6(4) ("exceeding three hours").
        rows, out = self.rights("--from", "FRA", "--to", "LHR", "--date", "2027-10-22", "--event", "delay",
                                "--arrival-delay", "3:00")
        self.assertTrue(rows["eu261"]["result"].startswith("due"))
        rows, out = self.rights("--from", "FRA", "--to", "LHR", "--date", "2027-10-23", "--event", "delay",
                                "--arrival-delay", "3:00")
        self.assertEqual(rows["eu261"]["result"], "not due")
        self.assertIn("eu261r-delay", [c["rule"] for c in out["citations"]])
        rows, out = self.rights("--from", "FRA", "--to", "LHR", "--date", "2027-10-23", "--event", "delay",
                                "--arrival-delay", "3:01")
        self.assertTrue(rows["eu261"]["result"].startswith("due"))
        # The reform's nine-month claim window (new Art. 7(9)) becomes a deadline.
        self.assertEqual(out["deadlines"][0]["due"], "2028-07-23")

    def test_fifty_percent_cut_for_long_flights_under_four_hours(self):
        # Sturgeon para. 63 (current law: band (c), less than four hours); 2026/2202 Art. 7(2) (no more than four).
        rows, _ = self.rights("--from", "FRA", "--to", "JFK", "--date", "2026-09-10", "--event", "delay",
                              "--arrival-delay", "3:30", "--carrier", "eu")
        self.assertIn("EUR 300", rows["eu261"]["amount"])
        rows, _ = self.rights("--from", "FRA", "--to", "JFK", "--date", "2026-09-10", "--event", "delay",
                              "--arrival-delay", "4:00", "--carrier", "eu")
        self.assertEqual(rows["eu261"]["amount"], "EUR 600")
        rows, _ = self.rights("--from", "FRA", "--to", "JFK", "--date", "2027-11-01", "--event", "delay",
                              "--arrival-delay", "4:00", "--carrier", "eu")
        self.assertIn("EUR 300", rows["eu261"]["amount"])

    def test_cancellation_notice_exceptions(self):
        # Regulation 261/2004 Art. 5(1)(c)(i)-(iii); after the reform, new Art. 5(5).
        base = ("--from", "FRA", "--to", "LHR", "--event", "cancel")
        cases = (
            ("2026-09-10", ["--notice-days", "15"], "not due"),
            ("2026-09-10", ["--notice-days", "10", "--reroute-earlier", "1:30", "--arrival-delay", "3:00"], "not due"),
            ("2026-09-10", ["--notice-days", "10", "--reroute-earlier", "1:30", "--arrival-delay", "4:30"], "due"),
            ("2026-09-10", ["--notice-days", "3"], "depends"),
            ("2026-09-10", ["--notice-days", "3", "--reroute-earlier", "0:30", "--arrival-delay", "1:59"], "not due"),
            ("2027-11-01", ["--notice-days", "10", "--reroute-earlier", "0:30", "--arrival-delay", "1:30"], "not due"),
            ("2027-11-01", ["--notice-days", "10", "--reroute-earlier", "1:30", "--arrival-delay", "3:00"], "due"),
        )
        for day, extra, expected in cases:
            rows, _ = self.rights(*base, "--date", day, *extra)
            self.assertTrue(rows["eu261"]["result"].startswith(expected), (day, extra, rows["eu261"]))

    def test_scope_follows_departure_or_an_eu_airline(self):
        # Regulation 261/2004 Art. 3(1)(a)-(b).
        rows, _ = self.rights("--from", "JFK", "--to", "CDG", "--date", "2026-09-10", "--event", "delay",
                              "--arrival-delay", "4:00", "--carrier", "eu")
        self.assertEqual(rows["eu261"]["applies"], "yes")
        rows, _ = self.rights("--from", "JFK", "--to", "CDG", "--date", "2026-09-10", "--event", "delay",
                              "--arrival-delay", "4:00", "--carrier", "other")
        self.assertEqual(rows["eu261"]["applies"], "no")
        rows, _ = self.rights("--from", "JFK", "--to", "CDG", "--date", "2026-09-10", "--event", "delay",
                              "--arrival-delay", "4:00")
        self.assertEqual(rows["eu261"]["applies"], "depends")


class UkRules(TripTest):
    def test_uk261_amounts_and_three_hour_threshold(self):
        # UK261 Art. 7(1): GBP 220 / 350 / 520; Art. 6(3): "three hours or more".
        for destination, amount in (("FCO", "GBP 220"), ("ATH", "GBP 350"), ("JFK", "GBP 520")):
            rows, _ = self.rights("--from", "LHR", "--to", destination, "--date", "2026-09-10", "--event", "delay",
                                  "--arrival-delay", "4:10")
            self.assertEqual(rows["uk261"]["amount"], amount)
        rows, _ = self.rights("--from", "LHR", "--to", "JFK", "--date", "2026-09-10", "--event", "delay",
                              "--arrival-delay", "2:59")
        self.assertEqual(rows["uk261"]["result"], "not due")

    def test_uk_scope_for_flights_into_the_uk_and_eu(self):
        # UK261 Art. 3(1)(b)(i) (into the UK on a UK or EU airline) and (ii) (into the EU on a UK airline).
        rows, out = self.rights("--from", "JFK", "--to", "LHR", "--date", "2026-09-10", "--event", "delay",
                                "--arrival-delay", "4:00", "--carrier", "eu")
        self.assertEqual(rows["uk261"]["applies"], "yes")
        rows, _ = self.rights("--from", "JFK", "--to", "LHR", "--date", "2026-09-10", "--event", "delay",
                              "--arrival-delay", "4:00", "--carrier", "other")
        self.assertEqual(rows["uk261"]["applies"], "no")
        rows, _ = self.rights("--from", "JFK", "--to", "CDG", "--date", "2026-09-10", "--event", "delay",
                              "--arrival-delay", "4:00", "--carrier", "uk")
        self.assertEqual((rows["uk261"]["applies"], rows["eu261"]["applies"]), ("yes", "no"))
        rows, out = self.rights("--from", "CDG", "--to", "LHR", "--date", "2026-09-10", "--event", "delay",
                                "--arrival-delay", "4:00", "--carrier", "uk")
        self.assertEqual((rows["uk261"]["applies"], rows["eu261"]["applies"]), ("yes", "yes"))
        self.assertTrue(any("claim once" in n["note"] for n in out["notes"]))

    def test_uk_dates_before_the_2023_text_are_refused(self):
        rows, _ = self.rights("--from", "LHR", "--to", "JFK", "--date", "2023-06-01", "--event", "delay",
                              "--arrival-delay", "5:00")
        self.assertEqual(rows["uk261"]["applies"], "unknown")
        self.assertIn("outside the dates", rows["uk261"]["result"])


class UsRules(TripTest):
    def test_significant_delay_is_three_hours_domestic_six_international(self):
        # 14 CFR 260.2, significantly delayed or changed flight.
        cases = (("JFK", "LAX", "2:59", False), ("JFK", "LAX", "3:00", True),
                 ("JFK", "LHR", "5:59", False), ("JFK", "LHR", "6:00", True))
        for origin, destination, delay, refund in cases:
            rows, _ = self.rights("--from", origin, "--to", destination, "--date", "2026-09-10", "--event", "change",
                                  "--arrival-delay", delay)
            self.assertEqual(rows["us"]["result"].startswith("full refund"), refund, (origin, destination, delay))

    def test_prompt_refund_dates(self):
        # 14 CFR 260.2: 7 business days (card) or 20 calendar days; 26 November 2026 is Thanksgiving (OPM).
        code, out = self.run_cli("refund", "--since", "2026-11-25", "--paid", "card")
        self.assertEqual(out["due"], "2026-12-07")
        code, out = self.run_cli("refund", "--since", "2026-11-25", "--paid", "other")
        self.assertEqual(out["due"], "2026-12-15")
        code, out = self.run_cli("refund", "--since", "2024-01-01")
        self.assertEqual((code, out["code"]), (1, "unsupported_date"))

    def test_denied_boarding_compensation(self):
        # 14 CFR 250.5(a)-(b): limits USD 1,075 / 2,150 from 22 January 2025 (89 FR 84815); USD 775 / 1,550 before.
        cases = (("JFK", "LAX", "2026-09-10", "1:00", "300", ""), ("JFK", "LAX", "2026-09-10", "1:30", "300", "USD 600"),
                 ("JFK", "LAX", "2026-09-10", "2:00", "600", "USD 2,150"),
                 ("JFK", "LHR", "2026-09-10", "3:00", "800", "USD 1,075"),
                 ("JFK", "LAX", "2024-12-01", "1:30", "1000", "USD 775"))
        for origin, destination, day, delay, fare, amount in cases:
            rows, _ = self.rights("--from", origin, "--to", destination, "--date", day, "--event", "denied",
                                  "--arrival-delay", delay, "--fare", fare)
            self.assertEqual(rows["us"]["amount"], amount, (destination, day, delay))

    def test_bag_fee_refund_thresholds(self):
        # 14 CFR 260.2, significantly delayed checked bag: 12 / 15 / 30 hours.
        for destination, hours, extra, due in (("LAX", "12", [], False), ("LAX", "12.5", [], True),
                                               ("LHR", "14", [], False), ("LHR", "16", [], True),
                                               ("LHR", "16", ["--long-haul"], False)):
            rows, _ = self.rights("--from", "JFK", "--to", destination, "--date", "2026-09-10", "--event", "bag",
                                  "--bag-hours", hours, *extra)
            self.assertEqual(rows["us"]["result"].startswith("bag fee refund due"), due, (destination, hours, extra))

    def test_renumbered_flight_note_only_while_dot_holds_back(self):
        # DOT enforcement discretion, 90 FR 55999 and 91 FR 41556, until 7 July 2027.
        _, out = self.rights("--from", "JFK", "--to", "LAX", "--date", "2026-09-10", "--event", "cancel")
        self.assertIn("us260-renumbered-flights", [c["rule"] for c in out["citations"]])
        _, out = self.rights("--from", "JFK", "--to", "LAX", "--date", "2027-08-01", "--event", "cancel")
        self.assertNotIn("us260-renumbered-flights", [c["rule"] for c in out["citations"]])


class Advisories(TripTest):
    def test_three_sources_and_a_change_watch(self):
        self.pages = {"https://cadataapi.state.gov/api/TravelAdvisories/FR": US_ADVISORY,
                      "https://www.gov.uk/api/content/foreign-travel-advice/france": UK_FRANCE,
                      "https://data.international.gc.ca/": CA_FEED}
        code, out = self.run_cli("advisory", "France")
        self.assertEqual(code, 0)
        levels = {row["source"]: row["level"] for row in out["advisories"]}
        self.assertEqual(levels["us"], "Level 2: Exercise Increased Caution")
        self.assertIn("no FCDO advice against travel", levels["uk"])
        self.assertEqual(levels["ca"], "Exercise a high degree of caution")
        self.assertTrue(all(row["change"] == "first check" for row in out["advisories"]))
        self.pages["https://cadataapi.state.gov/api/TravelAdvisories/FR"] = [
            dict(US_ADVISORY[0], Title="France - Level 3: Reconsider Travel", Updated="2026-10-14T00:00:00-04:00")]
        code, out = self.run_cli("advisory", "FR", "--source", "us")
        self.assertEqual(out["advisories"][0]["change"], "changed from: Level 2: Exercise Increased Caution")

    def test_a_blocked_source_is_reported_and_a_pasted_page_is_read(self):
        self.pages = {"https://cadataapi.state.gov/": self.trip.Failure("blocked", "cadataapi.state.gov refused (403)."),
                      "https://data.international.gc.ca/": CA_FEED}
        code, out = self.run_cli("advisory", "FR", "--source", "us,ca")
        self.assertEqual(code, 0)
        self.assertEqual(out["failed"][0]["code"], "blocked")
        self.assertEqual([row["source"] for row in out["advisories"]], ["ca"])
        page = self.file("page.html", "<h1>France Travel Advisory</h1><p>Level 2: Exercise Increased Caution</p>")
        code, out = self.run_cli("advisory", "FR", "--source", "us", "--page", page)
        self.assertEqual(out["advisories"][0]["level"], "Level 2: Exercise Increased Caution")
        self.assertEqual(self.requests.count("https://cadataapi.state.gov/api/TravelAdvisories/FR"), 1)

    def test_country_names_map_to_each_governments_codes(self):
        # The State Department uses its own codes (Germany GM, Spain SP, United Kingdom UK).
        self.assertEqual(self.trip.country("Germany")[1]["us"], "GM")
        self.assertEqual(self.trip.country("es")[1]["us"], "SP")
        self.assertEqual(self.trip.country("UK")[0], "GB")
        self.assertEqual(self.trip.country("GB")[1]["us"], "UK")
        self.assertEqual(self.trip.country("Czechia")[1]["uk"], "czechia")
        with self.assertRaises(self.trip.Usage):
            self.trip.country("Atlantis")


class Entry(TripTest):
    def test_six_month_rule_from_arrival_is_checked(self):
        self.pages = {"https://cadataapi.state.gov/api/CountryTravelInformation/TH": US_THAILAND}
        code, out = self.run_cli("entry", "TH", "--passport", "US", "--expires", "2027-01-10", "--arrive", "2026-11-01",
                                 "--leave", "2026-11-20")
        self.assertEqual(code, 0)
        self.assertIn("six months", out["statements"][0]["text"])
        self.assertEqual(out["checks"][0]["result"], "SHORT by 111 days (needs 2027-05-01)")
        code, out = self.run_cli("entry", "TH", "--passport", "US", "--expires", "2027-06-01", "--arrive", "2026-11-01")
        self.assertTrue(out["checks"][0]["result"].startswith("meets it"))

    def test_schengen_validity_and_issue_date(self):
        # Regulation (EU) 2016/399 Art. 6(1)(a): 3 months after leaving; issued within the previous 10 years.
        self.pages = {"https://www.gov.uk/api/content/foreign-travel-advice/france": UK_FRANCE}
        code, out = self.run_cli("entry", "FR", "--passport", "GB", "--expires", "2027-02-20", "--issued", "2016-11-02",
                                 "--arrive", "2026-11-01", "--leave", "2026-11-20")
        results = {c["rule"].split(":")[0]: c["result"] for c in out["checks"]}
        self.assertTrue(results["FCDO"].startswith("meets it"))
        self.assertIn("3 months after the date you plan to leave", out["statements"][0]["text"])
        issue = [c for c in out["checks"] if "issued within" in c["rule"]][0]
        self.assertEqual(issue["result"], "meets it")
        code, out = self.run_cli("entry", "FR", "--passport", "GB", "--expires", "2027-02-19", "--issued", "2016-11-01",
                                 "--arrive", "2026-11-01", "--leave", "2026-11-20")
        self.assertTrue(all(c["result"].startswith(("SHORT", "TOO OLD")) for c in out["checks"]))
        code, out = self.run_cli("entry", "FR", "--passport", "DE", "--expires", "2026-12-01", "--arrive", "2026-11-01")
        self.assertIn("do not apply", out["schengen"])


class Letters(TripTest):
    def test_compensation_letter_is_filled_and_clean(self):
        out_file = str(Path(self.state.name) / "claim.txt")
        code, out = self.run_cli("letter", "--from", "LHR", "--to", "JFK", "--date", "2026-09-10", "--event", "delay",
                                 "--arrival-delay", "3:40", "--regime", "uk261", "--airline", "Example Air",
                                 "--flight", "EX100", "--booking", "ABC123", "--passenger", "User A",
                                 "--passengers", "2", "--out", out_file)
        self.assertEqual(code, 0, out)
        self.assertEqual(out["errors"], [])
        letter = Path(out_file).read_text(encoding="utf-8")
        self.assertIn("GBP 520 per passenger", letter)
        self.assertIn("Please pay GBP 1,040", letter)
        self.assertIn("Article 6(3)", letter)
        self.assertIn("eight weeks", letter)
        self.assertNotIn("{", letter)
        code, out = self.run_cli("letter", "--from", "LHR", "--to", "JFK", "--date", "2026-09-10", "--event", "delay",
                                 "--arrival-delay", "3:40", "--regime", "uk261", "--airline", "Example Air",
                                 "--flight", "EX100", "--booking", "ABC123", "--passenger", "User A", "--out", out_file)
        self.assertEqual(out["code"], "exists")
        # The times the owner typed must match the documents; the computed amounts need not.
        facts = self.file("facts.txt", "Booking ABC123, flight EX100 LHR to JFK, two passengers. Landed 16:20.")
        code, out = self.run_cli("letter", "--from", "LHR", "--to", "JFK", "--date", "2026-09-10", "--event", "delay",
                                 "--arrival-delay", "3:40", "--regime", "uk261", "--airline", "Example Air",
                                 "--flight", "EX100", "--booking", "ABC123", "--passenger", "User A",
                                 "--passengers", "2", "--out", out_file, "--force", "--facts", facts)
        self.assertEqual(out["unbacked_numbers"], ["40"])

    def test_no_letter_without_a_claim_and_reform_letters_cite_the_new_articles(self):
        out_file = str(Path(self.state.name) / "claim.txt")
        code, out = self.run_cli("letter", "--from", "FRA", "--to", "LHR", "--date", "2026-09-10", "--event", "delay",
                                 "--arrival-delay", "2:00", "--regime", "eu261", "--airline", "Example Air",
                                 "--flight", "EX1", "--booking", "B1", "--passenger", "User A", "--out", out_file)
        self.assertEqual((code, out["code"]), (1, "no_claim"))
        code, out = self.run_cli("letter", "--from", "FRA", "--to", "JFK", "--date", "2027-11-02", "--event", "delay",
                                 "--arrival-delay", "3:30", "--carrier", "eu", "--regime", "eu261",
                                 "--airline", "Example Air", "--flight", "EX1", "--booking", "B1",
                                 "--passenger", "User A", "--out", out_file)
        self.assertEqual(code, 0, out)
        letter = Path(out_file).read_text(encoding="utf-8")
        self.assertIn("Regulation (EU) 2026/2202", letter)
        self.assertIn("30 calendar days", letter)
        self.assertIn("EUR 300", letter)

    def test_us_refund_letter(self):
        out_file = str(Path(self.state.name) / "refund.txt")
        code, out = self.run_cli("letter", "--from", "JFK", "--to", "LAX", "--date", "2026-09-10", "--event", "cancel",
                                 "--regime", "us", "--airline", "Example Air", "--flight", "EX2", "--booking", "C3",
                                 "--passenger", "User A", "--fare", "412.50", "--out", out_file)
        self.assertEqual(code, 0, out)
        letter = Path(out_file).read_text(encoding="utf-8")
        self.assertIn("14 CFR 260.6", letter)
        self.assertIn("USD 412.50", letter)
        self.assertIn("7 business days", letter)

    def test_lint_flags_unbacked_numbers_and_banned_words(self):
        draft = self.file("draft.txt", "Dear Example Air, flight EX100 arrived 4 hours late and I claim GBP 950 under "
                                       "UK261 Art. 7(1). This is fraud. [your name]")
        facts = self.file("facts.txt", "Booking ABC123, flight EX100, delayed 4 hours.")
        code, out = self.run_cli("lint", draft, "--facts", facts)
        self.assertFalse(out["ok"])
        self.assertEqual(out["unbacked_numbers"], ["950"])
        self.assertTrue(any("placeholders" in e for e in out["errors"]))
        self.assertTrue(any("fraud" in e for e in out["errors"]))


class Tracker(TripTest):
    def test_uk_claim_deadlines_follow_the_caa_route(self):
        # UK261 Art. 3(9) with Limitation Act 1980 s. 9 (six years); CAA: escalate after eight weeks, ADR within
        # 12 months of the final response.
        code, out = self.run_cli("claim", "add", "--regime", "uk261", "--airline", "Example Air", "--date",
                                 "2026-09-10", "--label", "LHR delay")
        self.assertEqual(out["deadlines"][0]["due"], "2032-09-10")
        claim = out["claim"]
        code, out = self.run_cli("claim", "log", str(claim), "sent", "--on", "2026-10-01")
        self.assertIn("2026-11-26", [d["due"] for d in out["deadlines"]])
        code, out = self.run_cli("claim", "log", str(claim), "final-response", "--on", "2026-11-10")
        self.assertIn("2027-11-10", [d["due"] for d in out["deadlines"]])
        code, out = self.run_cli("due", "--within", "60", today="2026-10-15")
        self.assertEqual(out["due"], [])
        code, out = self.run_cli("claim", "log", str(claim), "paid", "--on", "2026-11-20")
        self.assertEqual(out["status"], "paid")

    def test_us_refund_and_reform_deadlines_appear_in_due(self):
        code, out = self.run_cli("claim", "add", "--regime", "us", "--airline", "Example Air", "--date", "2026-11-20",
                                 "--label", "cancelled", "--paid", "card")
        self.run_cli("claim", "log", str(out["claim"]), "refund-due", "--on", "2026-11-25")
        code, out = self.run_cli("claim", "add", "--regime", "eu261", "--airline", "Example Air", "--date",
                                 "2027-11-01", "--label", "reform era")
        dues = [d["due"] for d in out["deadlines"]]
        self.assertIn("2028-08-01", dues)  # nine months, new Art. 7(9)
        self.assertIn("2028-11-01", dues)  # 12 months for a complaint, new Art. 15a(2)
        code, out = self.run_cli("due", "--within", "60", today="2026-11-26")
        self.assertEqual([(r["label"], r["due"]) for r in out["due"]], [("cancelled", "2026-12-07")])
        code, out = self.run_cli("claim", "log", "99", "sent")
        self.assertEqual((code, out["code"]), (1, "not_found"))


class TripsAndStays(TripTest):
    def test_checklist_picks_items_by_destination_passport_and_flags(self):
        ids = lambda out: {item["id"] for item in out["items"]}
        code, out = self.run_cli("checklist", "--to", "FR", "--passport", "US")
        self.assertTrue({"etias", "ees", "schengen-days", "step", "us-blank-pages"} <= ids(out))
        self.assertFalse({"esta", "uk-eta", "pet-into-gb"} & ids(out))
        code, out = self.run_cli("checklist", "--to", "FR", "--passport", "DE")
        self.assertFalse({"etias", "ees"} & ids(out))
        code, out = self.run_cli("checklist", "--to", "GB", "--passport", "US", "--pet")
        self.assertTrue({"uk-eta", "pet-into-gb", "pet-other"} <= ids(out))
        code, out = self.run_cli("checklist", "--to", "US", "--passport", "GB", "--from", "GB", "--pet")
        self.assertTrue({"esta", "pet-into-us", "pet-from-gb"} <= ids(out))
        code, out = self.run_cli("plan", "add", "--to", "FR", "--passport", "US", "--depart", "2026-11-01",
                                 "--label", "Paris")
        trip_id = out["trip"]
        code, out = self.run_cli("checklist", str(trip_id), "--done", "etias,step")
        self.assertEqual(sum(1 for i in out["items"] if i["done"]), 2)
        code, out = self.run_cli("checklist", str(trip_id), "--done", "esta")
        self.assertEqual((code, out["code"]), (2, "usage"))
        code, out = self.run_cli("due", "--within", "30", today="2026-10-15")
        self.assertEqual(out["due"][0]["kind"], "trip")

    def test_schengen_90_in_180(self):
        # Regulation (EU) 2016/399 Art. 6(1)-(2): entry and exit days count; 90 days in any 180.
        self.run_cli("stay", "add", "--entered", "2026-01-01", "--left", "2026-03-31", "--place", "FR")
        code, out = self.run_cli("schengen", "--on", "2026-03-31")
        self.assertEqual((out["used"], out["left"]), (90, 0))
        code, out = self.run_cli("schengen", "--on", "2026-06-29")
        self.assertEqual(out["used"], 90)
        code, out = self.run_cli("schengen", "--on", "2026-06-30")
        self.assertEqual(out["used"], 89)
        code, out = self.run_cli("schengen", "--on", "2026-04-15", "--plan", "2026-04-15", "2026-04-20")
        self.assertFalse(out["plan_ok"])
        self.assertEqual(out["first_day_over"], "2026-04-15")
        # A six-day stay fits once six days of the January stay have left the 180-day window.
        self.assertEqual(out["earliest_entry_for_same_length"], "2026-06-30")
        code, out = self.run_cli("schengen", "--on", "2026-07-01", "--plan", "2026-07-01", "2026-07-10")
        self.assertTrue(out["plan_ok"])
        # Old days fall out of the window as new ones come in; 90 is reached on 28 September.
        self.assertEqual(out["latest_exit"], "2026-09-28")
        code, out = self.run_cli("schengen", "--on", "2025-01-01")
        self.assertEqual((code, out["code"]), (1, "unsupported_date"))


class DataFiles(TripTest):
    def test_every_rule_names_its_source_and_dates(self):
        for name in ("rights-eu", "rights-uk", "rights-us", "entry"):
            rule_set = self.trip.Rules.load(DATA / f"{name}.json")
            self.assertEqual(rule_set.checked, "2026-10-15")
            self.assertTrue(rule_set.start and rule_set.end)
            for rule in rule_set.rules:
                self.assertTrue(rule["source"].get("url", "").startswith("https://"), rule["id"])
                self.assertIn("in_force_from", rule, rule["id"])
                self.assertIn("text", rule, rule["id"])

    def test_current_and_reform_rules_meet_without_a_gap(self):
        eu = self.trip.Rules.load(DATA / "rights-eu.json")
        for kind in ("compensation", "delay", "cancellation", "reduction", "care", "time_limit", "scope"):
            self.assertEqual(len(eu.in_force(date(2027, 10, 22), regime="eu261", kind=kind)), 1, kind)
            self.assertEqual(len(eu.in_force(date(2027, 10, 23), regime="eu261", kind=kind)), 1, kind)
        us = self.trip.Rules.load(DATA / "rights-us.json")
        for day in (date(2025, 1, 21), date(2025, 1, 22)):
            self.assertEqual(len(us.in_force(day, kind="denied_boarding")), 1)

    def test_airport_table_has_the_fields_and_known_codes(self):
        table = self.trip.airports()
        self.assertGreater(len(table), 4000)
        self.assertEqual(table["LHR"]["country"], "GB")
        self.assertEqual(table["RUN"]["country"], "RE")
        self.assertAlmostEqual(table["JFK"]["lat"], 40.6394, places=3)

    def test_text_output_has_a_help_footer_and_usage_errors_exit_2(self):
        code, out = self.text("--today", "2026-10-15", "distance", "LHR", "CDG")
        self.assertEqual(code, 0)
        self.assertIn("distance_km: 348", out)
        self.assertIn("help[1]:", out)
        code, out = self.text("rights", "--from", "LHR", "--to", "CDG", "--date", "2026-09-10", "--event", "lost")
        self.assertEqual(code, 2)
        self.assertIn("code: usage", out)


if __name__ == "__main__":
    unittest.main()
