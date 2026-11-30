"""Tests for the care skill's command. Network reads are replaced by fakes;
the store and every command run for real in a temporary state directory."""

import contextlib
import gc
import importlib.machinery
import importlib.util
import io
import json
import os
import re
import sqlite3
import sys
import tempfile
import unittest
import urllib.parse
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills" / "care"
SCRIPT = SKILL / "scripts" / "care"


def load():
    sys.dont_write_bytecode = True
    loader = importlib.machinery.SourceFileLoader("care_cli", str(SCRIPT))
    spec = importlib.util.spec_from_loader("care_cli", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


SET_ID = "0a1b2c3d-0000-4000-8000-000000000001"
RX_APPROX = {"approximateGroup": {"candidate": [
    {"rxcui": "1001", "rank": "1", "score": "9.1", "source": "GS"},
    {"rxcui": "1002", "rank": "1", "score": "9.1", "source": "RXNORM", "name": "examplestatin 10 MG [Brandex]"}]}}
RX_PROPS = {"properties": {"rxcui": "1002", "name": "examplestatin 10 MG [Brandex]", "tty": "SBDC"}}
RX_RELATED = {"relatedGroup": {"conceptGroup": [
    {"tty": "BN", "conceptProperties": [{"rxcui": "3001", "name": "Brandex"}]},
    {"tty": "IN", "conceptProperties": [{"rxcui": "2001", "name": "examplestatin"}]},
    {"tty": "SBD", "conceptProperties": [{"rxcui": "1003", "name": "examplestatin 10 MG Oral Tablet [Brandex]"}]},
    {"tty": "SCD", "conceptProperties": [{"rxcui": "1004", "name": "examplestatin 10 MG Oral Tablet"}]}]}}
RX2_APPROX = {"approximateGroup": {"candidate": [{"rxcui": "5002", "rank": "1", "source": "RXNORM",
                                                  "name": "samplefarin 5 MG Oral Tablet"}]}}
RX2_PROPS = {"properties": {"rxcui": "5002", "name": "samplefarin 5 MG Oral Tablet", "tty": "SCD"}}
RX2_RELATED = {"relatedGroup": {"conceptGroup": [{"tty": "IN", "conceptProperties": [{"rxcui": "6001", "name": "samplefarin"}]}]}}
LABEL_A = {"meta": {"disclaimer": "x"}, "results": [{
    "effective_time": "20240415", "set_id": SET_ID, "version": "8",
    "openfda": {"brand_name": ["Brandex"], "manufacturer_name": ["Example Pharma"]},
    "contraindications": ["4 CONTRAINDICATIONS Hypersensitivity to examplestatin. Do not use with active liver disease."],
    "drug_interactions": ["7 DRUG INTERACTIONS Samplefarin: monitor prothrombin time when starting Brandex. "
                          "Other drugs: see full prescribing information."]}]}
LABEL_B = {"results": [{
    "effective_time": "20250617", "set_id": "0a1b2c3d-0000-4000-8000-000000000002", "version": "3",
    "openfda": {"generic_name": ["SAMPLEFARIN"]},
    "boxed_warning": ["WARNING: BLEEDING RISK. Samplefarin can cause major or fatal bleeding."],
    "drug_interactions": ["7 DRUG INTERACTIONS Penicillin-class antibiotics may change the effect of samplefarin."]}]}
DAILYMED_NEWER = {"data": [{"spl_version": 9, "published_date": "Jul 15, 2026", "setid": SET_ID}]}
RECALLS = {"results": [
    {"recall_number": "D-0001-2026", "classification": "Class II", "reason_for_recall": "Failed dissolution",
     "report_date": "20260901", "status": "Ongoing", "product_description": "Examplestatin Tablets, 10 mg"}]}
SHORTAGES = {"results": [
    {"generic_name": "Samplefarin Tablets", "status": "Current", "availability": "Limited Availability",
     "update_date": "10/03/2026", "presentation": "Samplefarin, Tablet, 5 mg", "company_name": "Example Co"},
    {"generic_name": "Samplefarin Tablets", "status": "Resolved", "availability": "Available",
     "update_date": "01/02/2026", "presentation": "Samplefarin, Tablet, 1 mg", "company_name": "Example Co"}]}
NPPES = {"result_count": 2, "results": [
    {"number": "1234567893", "enumeration_type": "NPI-1",
     "basic": {"first_name": "USER", "last_name": "B", "credential": "MD", "status": "A", "last_updated": "2026-01-01"},
     "taxonomies": [{"desc": "Internal Medicine", "primary": True}],
     "addresses": [{"address_purpose": "LOCATION", "address_1": "1 EXAMPLE ST", "city": "SPRINGFIELD",
                    "state": "VT", "postal_code": "054010000", "telephone_number": "802-555-0100"}]},
    {"number": "1245319599", "enumeration_type": "NPI-1",
     "basic": {"first_name": "USER", "last_name": "C", "status": "A"},
     "taxonomies": [{"desc": "Internal Medicine, Cardiovascular Disease", "primary": True}], "addresses": []}]}
CMS = {"count": 3, "results": [
    {"provider_name": "Example Care Center A", "citytown": "SPRINGFIELD", "zip_code": "05401",
     "telephone_number": "8025550100", "cms_certification_number_ccn": "470001", "overall_rating": "Not Available"},
    {"provider_name": "Example Care Center B", "citytown": "SPRINGFIELD", "zip_code": "05401",
     "telephone_number": "8025550101", "cms_certification_number_ccn": "470002", "overall_rating": "4"},
    {"provider_name": "Example Care Center C", "citytown": "SPRINGFIELD", "zip_code": "05401",
     "telephone_number": "8025550102", "cms_certification_number_ccn": "470003", "overall_rating": "2"}]}
CMS_META = {"title": "Nursing Home Provider Information", "modified": "2026-09-30"}


def study(nct, status, sites, phases=("PHASE3",), names=("Exampledrug", "Placebo")):
    return {"protocolSection": {
        "identificationModule": {"nctId": nct, "briefTitle": f"Study {nct}"},
        "statusModule": {"overallStatus": status, "lastUpdatePostDateStruct": {"date": "2026-09-01"}},
        "descriptionModule": {"briefSummary": "A study of an example drug."},
        "designModule": {"phases": list(phases)},
        "armsInterventionsModule": {"interventions": [{"name": n, "type": "DRUG"} for n in names]},
        "eligibilityModule": {"minimumAge": "18 Years", "sex": "ALL"},
        "contactsLocationsModule": {"locations": sites}}}


SITE_OPEN = {"facility": "Example Hospital", "status": "RECRUITING", "city": "Burlington", "state": "Vermont",
             "country": "United States", "geoPoint": {"lat": 44.48, "lon": -73.21}}
TRIALS = {"studies": [
    study("NCT00000001", "RECRUITING", [SITE_OPEN]),
    study("NCT00000002", "RECRUITING", [dict(SITE_OPEN, status="COMPLETED")]),
    study("NCT00000003", "RECRUITING", [dict(SITE_OPEN, state="Ohio", city="Columbus")]),
    study("NCT00000004", "NOT_YET_RECRUITING", [dict(SITE_OPEN, status="")], phases=("NA",), names=("Device",)),
]}


class CareTest(unittest.TestCase):
    def setUp(self):
        self.state = tempfile.TemporaryDirectory()
        self.saved = os.environ.get("XDG_STATE_HOME")
        os.environ["XDG_STATE_HOME"] = self.state.name
        self.care = load()
        self.routes = []
        self.requests = []
        self.care.get = self.fake_get

    def tearDown(self):
        if self.saved is None:
            os.environ.pop("XDG_STATE_HOME", None)
        else:
            os.environ["XDG_STATE_HOME"] = self.saved
        self.state.cleanup()

    def route(self, answer, *needles):
        self.routes.append((needles, answer))

    def fake_get(self, url, timeout=30.0, headers=None):
        plain = urllib.parse.unquote_plus(url)
        self.requests.append(plain)
        for needles, answer in self.routes:
            if all(n in plain for n in needles):
                return 200, "application/json", json.dumps(answer)
        return 404, "", ""

    def run_cli(self, *argv, today="2026-10-15"):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.care.main(["--json", "--today", today, *argv])
        return code, json.loads(out.getvalue())

    def file(self, name, text):
        path = Path(self.state.name) / name
        path.write_text(text, encoding="utf-8")
        return str(path)

    def rxnorm(self):
        self.route(RX_APPROX, "approximateTerm", "examplestatin")
        self.route(RX_APPROX, "approximateTerm", "brandex")
        self.route(RX_PROPS, "/rxcui/1002/properties")
        self.route(RX_RELATED, "/rxcui/1002/related")
        self.route(RX2_APPROX, "approximateTerm", "samplefarin")
        self.route(RX2_PROPS, "/rxcui/5002/properties")
        self.route(RX2_RELATED, "/rxcui/5002/related")

    def two_meds(self):
        self.rxnorm()
        self.run_cli("person", "add", "user_a", "--relation", "parent")
        self.assertEqual(self.run_cli("med", "add", "user_a", "brandex", "10")[0], 0)
        self.assertEqual(self.run_cli("med", "add", "user_a", "samplefarin", "5", "mg")[0], 0)


class People(CareTest):
    def test_npi_check_digit_follows_cms(self):
        # CMS, "Requirements for NPI and NPI Check Digit" (2004): 123456789 has
        # check digit 3, computed with the constant 24 for the 80840 prefix.
        self.assertTrue(self.care.npi_valid("1234567893"))
        self.assertTrue(self.care.npi_valid("1245319599"))
        for bad in ("1234567890", "123456789", "3234567893", "12345678931", "12345a7893"):
            self.assertFalse(self.care.npi_valid(bad), bad)
        code, out = self.run_cli("find", "npi", "1234567890")
        self.assertEqual((code, out["code"]), (1, "bad_npi"))
        self.assertEqual(self.requests, [])

    def test_identifiers_are_refused_and_private_words_kept_only_as_hashes(self):
        self.run_cli("person", "add", "user_a", "--relation", "parent", "--private", "Examplename Person")
        for text in ("member id 12345678", "SSN 123-45-6789"):
            code, out = self.run_cli("add", "user_a", "note", text)
            self.assertEqual((code, out["code"]), (1, "identifier"), text)
        self.assertEqual(self.run_cli("add", "user_a", "clinician", "User B, internist", "--detail", "802-555-0100")[0], 0)
        raw = (Path(self.state.name) / "comis-care" / "care.db").read_bytes()
        self.assertNotIn(b"Examplename", raw)
        self.assertNotIn(b"examplename", raw)

    def test_searches_never_carry_a_person(self):
        self.rxnorm()
        self.run_cli("person", "add", "user_a", "--relation", "parent", "--private", "Examplename")
        for words in (["examplename", "statin"], ["user_a", "pills"], ["brandex", "2026-01-02"], ["brandex", "1234567"]):
            code, out = self.run_cli("med", "lookup", *words)
            self.assertEqual((code, out["code"]), (1, "private_query"), words)
        code, out = self.run_cli("find", "trial", "--condition", "heart failure", "--city", "Examplename")
        self.assertEqual(out["code"], "private_query")
        self.assertEqual(self.requests, [])

    def test_removing_a_person_needs_confirmation_and_deletes_everything(self):
        self.two_meds()
        self.run_cli("add", "user_a", "allergy", "penicillin")
        code, out = self.run_cli("person", "remove", "user_a")
        self.assertEqual((code, out["code"]), (2, "usage"))
        self.assertIn("care person remove", out["usage"])
        self.assertEqual(self.run_cli("person", "remove", "user_a", "--confirm")[0], 0)
        db = sqlite3.connect(Path(self.state.name) / "comis-care" / "care.db")
        self.assertEqual([db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ("meds", "entries", "cache")],
                         [0, 0, 0])

    def test_an_error_leaves_the_store_usable(self):
        # Collecting the leaked connection would release the lock and hide
        # a purge that was left uncommitted.
        self.run_cli("person", "add", "user_a", "--relation", "parent")
        gc.disable()
        try:
            code, out = self.run_cli("add", "user_a", "note", "SSN 123-45-6789")
            self.assertEqual((code, out["code"]), (1, "identifier"), out)
            code, out = self.run_cli("add", "user_a", "note", "member id 12345678")
            self.assertEqual((code, out["code"]), (1, "identifier"), out)
            code, out = self.run_cli("person", "remove", "user_a")
            self.assertEqual((code, out["code"]), (2, "usage"), out)
            self.assertEqual(self.run_cli("person", "remove", "user_a", "--confirm")[0], 0)
        finally:
            gc.enable()


class Medicines(CareTest):
    def test_add_matches_rxnorm_and_flags_a_strength_mismatch(self):
        self.rxnorm()
        self.run_cli("person", "add", "user_a")
        code, out = self.run_cli("med", "add", "user_a", "examplestatin", "10", "--times", "20:00,8:00",
                                 "--supply-days", "30", "--filled", "2026-10-01")
        self.assertEqual(code, 0)
        self.assertEqual((out["rxcui"], out["name"], out["ingredients"]), ("1002", "examplestatin 10 MG [Brandex]",
                                                                          ["examplestatin"]))
        self.assertIn("matches", out["check"])
        code, out = self.run_cli("med", "add", "user_a", "examplestatin", "20")
        self.assertIn("20 in what was written is not in the matched name", out["check"])
        self.assertIn("duplicate", out)
        code, out = self.run_cli("med", "list", "user_a")
        self.assertEqual(out["medicines"][0]["times"], "08:00,20:00")
        self.assertEqual(out["medicines"][0]["run_out"], "2026-10-31")

    def test_unknown_names_fail_and_offline_reads_nothing(self):
        self.route({"approximateGroup": {"inputTerm": None, "candidate": None}}, "approximateTerm")
        self.run_cli("person", "add", "user_a")
        code, out = self.run_cli("med", "add", "user_a", "nosuchdrug")
        self.assertEqual((code, out["code"]), (1, "no_match"))
        before = len(self.requests)
        code, out = self.run_cli("med", "add", "user_a", "homemade", "tea", "--offline")
        self.assertEqual((code, out["source"]), (0, "as written"))
        self.assertEqual(len(self.requests), before)

    def test_reads_are_cached_for_a_day(self):
        self.rxnorm()
        self.run_cli("med", "lookup", "examplestatin")
        first = len(self.requests)
        self.run_cli("med", "lookup", "examplestatin")
        self.assertEqual(len(self.requests), first)

    def test_label_quotes_are_verbatim_dated_and_checked_against_dailymed(self):
        self.two_meds()
        self.route(LABEL_A, "drug/label.json", 'openfda.rxcui:"1003"')
        self.route(DAILYMED_NEWER, "dailymed", SET_ID)
        code, out = self.run_cli("med", "label", "1")
        self.assertEqual(code, 0)
        self.assertEqual(out["label"]["effective"], "2024-04-15")
        quotes = {s["section"]: s["text"] for s in out["sections"]}
        self.assertEqual(quotes["interactions"], LABEL_A["results"][0]["drug_interactions"][0])
        self.assertEqual(out["not_in_label"], ["boxed", "warnings"])
        self.assertIn("DailyMed has version 9", out["label"]["dailymed"])
        self.assertIn("unvalidated", out["disclaimer"])
        # A brand name tries the brand's own products first.
        self.assertTrue(any('openfda.rxcui:"1003"' in r for r in self.requests))
        code, out = self.run_cli("med", "label", "2")
        self.assertEqual((code, out["code"]), (1, "no_label"))

    def test_mentions_quote_labels_and_route_to_the_pharmacist(self):
        self.two_meds()
        self.run_cli("add", "user_a", "allergy", "penicillin", "--detail", "rash")
        self.route(LABEL_A, "drug/label.json", 'openfda.rxcui:"1003"')
        self.route(LABEL_B, "drug/label.json", 'openfda.rxcui:"5002"')
        code, out = self.run_cli("med", "mentions", "user_a")
        self.assertEqual(code, 0)
        found = {(m["label_of"], m["mentions"]) for m in out["mentions"]}
        self.assertIn(("examplestatin 10 MG [Brandex]", "medicine: samplefarin 5 MG Oral Tablet"), found)
        self.assertIn(("samplefarin 5 MG Oral Tablet", "allergy: penicillin"), found)
        quote = next(m["quote"] for m in out["mentions"] if m["mentions"].startswith("medicine"))
        self.assertIn("Samplefarin: monitor prothrombin time", quote)
        self.assertIn("not an interaction check", out["note"])
        text = json.dumps(out).lower()
        for verdict in ("severe", "major interaction", "safe to"):
            self.assertNotIn(verdict, text)
        code, out = self.run_cli("questions", "user_a")
        asks = [r["question"] for r in out["questions"] if r["ask"] == "pharmacist"]
        self.assertTrue(any("mentions samplefarin" in a for a in asks))
        self.assertTrue(any("penicillin, which is recorded as an allergy" in a for a in asks))

    def test_watch_finds_recalls_and_current_shortages_and_marks_what_is_new(self):
        self.two_meds()
        self.route(RECALLS, "drug/enforcement.json", 'product_description:"examplestatin"')
        self.route(SHORTAGES, "drug/shortages.json", 'generic_name:"samplefarin"')
        code, out = self.run_cli("med", "watch", "user_a")
        self.assertEqual(code, 0)
        kinds = sorted((i["kind"], i["new"]) for i in out["items"])
        self.assertEqual(kinds, [("recall", True), ("shortage", True)])
        recall = next(i for i in out["items"] if i["kind"] == "recall")
        # 21 CFR 7.3(m)(2) defines Class II.
        self.assertIn("temporary or medically reversible", recall["meaning"])
        shortage = next(i for i in out["items"] if i["kind"] == "shortage")
        self.assertEqual(shortage["date"], "2026-10-03")
        self.assertTrue(any("report_date:[20251015 TO 20261015]" in r for r in self.requests))
        self.care.get = lambda *a, **k: self.fail("a second watch within a day must use the cache")
        code, out = self.run_cli("med", "watch")
        self.assertFalse(any(i["new"] for i in out["items"]))

    def test_refills_and_tasks_come_due(self):
        self.two_meds()
        self.run_cli("med", "filled", "1", "--on", "2026-09-20", "--supply-days", "30", "--refills", "1")
        self.run_cli("add", "user_a", "task", "pick up the walker", "--who", "user_b", "--due", "2026-10-10")
        self.run_cli("add", "user_a", "visit", "follow-up", "--on", "2026-10-20")
        code, out = self.run_cli("due", "--within", "14")
        items = {i["kind"]: i for i in out["items"]}
        self.assertEqual(items["refill"]["date"], "2026-10-13")  # runs out 2026-10-20, asked 7 days ahead
        self.assertEqual(items["refill"]["state"], "soon")
        self.assertEqual((items["task"]["state"], items["task"]["detail"]), ("late", "user_b"))
        self.assertEqual(items["visit"]["date"], "2026-10-20")


class Caregiving(CareTest):
    def test_records_requests_use_the_hipaa_30_day_clock(self):
        # 45 CFR 164.524(b)(2): act within 30 days of receipt, one extension of
        # no more than 30 days.
        self.run_cli("person", "add", "user_a", "--relation", "parent")
        code, out = self.run_cli("records", "user_a", "--provider", "Example Clinic", "--received", "2026-10-01")
        self.assertEqual((code, out["code"]), (2, "usage"))
        code, out = self.run_cli("records", "user_a", "--provider", "Example Clinic", "--received", "2026-10-01",
                                 "--as", "representative")
        self.assertEqual((out["due"], out["cite"]), ("2026-10-31", "45 CFR 164.524(b)(2)"))
        self.assertIn("164.502(g)", out["representative"])
        code, out = self.run_cli("records", "user_a", "--provider", "Example Clinic", "--received", "2026-10-01",
                                 "--as", "representative", "--extended")
        self.assertEqual(out["due"], "2026-11-30")
        code, out = self.run_cli("records", "user_a", "--provider", "Example Clinic", "--received", "2026-10-01",
                                 "--as", "authorization")
        self.assertEqual(out["clock"], "none")
        code, out = self.run_cli("records", "user_a", "--provider", "Example Clinic", "--received", "2025-12-01",
                                 "--as", "representative")
        self.assertEqual((code, out["code"]), (1, "unsupported_date"))

    def test_authorization_check_names_missing_elements_and_expiry(self):
        complete = ("I authorize Example Clinic to disclose my health information to user_b. Information to be "
                    "disclosed: visit notes. Purpose: at the request of the individual. This authorization will "
                    "expire on 2027-06-30. I may revoke this authorization in writing. Treatment, payment, "
                    "enrollment or eligibility will not be conditioned on whether I sign. Information may be "
                    "subject to redisclosure and no longer be protected. Signature: ____ Date: ____")
        code, out = self.run_cli("authcheck", self.file("auth.txt", complete))
        self.assertTrue(all(e["found"] for e in out["elements"]))
        self.assertEqual(len(out["elements"]), 9)
        self.assertIn("no passed expiration", out["expired"])
        weak = complete.replace("Information may be subject to redisclosure and no longer be protected. ", "")
        weak = weak.replace("2027-06-30", "June 30, 2026") + " Signed by a personal representative."
        code, out = self.run_cli("authcheck", self.file("weak.txt", weak))
        missing = {e["cite"] for e in out["elements"] if not e["found"]}
        self.assertEqual(missing, {"45 CFR 164.508(c)(2)(iii)", "45 CFR 164.508(c)(1)(vi)"})
        self.assertIn("2026-06-30", out["expired"])

    def test_documents_checklist_points_to_official_forms(self):
        self.run_cli("person", "add", "user_a", "--relation", "parent")
        self.run_cli("doc", "user_a", "health-care-proxy", "--status", "have", "--where", "blue folder")
        code, out = self.run_cli("docs", "user_a")
        docs = {d["kind"]: d for d in out["documents"]}
        self.assertEqual(docs["health-care-proxy"]["status"], "have")
        self.assertEqual(docs["advance-directive"]["status"], "unknown")
        self.assertIn("one copy for personal use", docs["advance-directive"]["where_to_get"])
        code, out = self.run_cli("doc", "user_a", "will", "--status", "have")
        self.assertEqual((code, out["code"]), (2, "usage"))

    def test_draft_check_flags_advice_but_not_questions_or_label_quotes(self):
        draft = ("Hi, user_a's ankles have been swollen since Monday.\nShould we lower the dose?\n"
                 "She should stop taking the examplestatin. It is probably heart failure.\n"
                 "These two are safe to take together.\n> Do not stop taking Brandex without asking your doctor.\n"
                 "She takes 40 mg daily.")
        code, out = self.run_cli("check", self.file("draft.md", draft), "--sources",
                                 self.file("notes.txt", "ankles swollen since Monday; 20 mg daily"))
        self.assertEqual(code, 1)
        flagged = [s["sentence"] for s in out["advice_sentences"]]
        self.assertEqual(len(flagged), 3)
        self.assertFalse(any("Should we lower" in s or "Brandex" in s for s in flagged))
        self.assertTrue(any("'40'" in e for e in out["errors"]))
        code, out = self.run_cli("check", self.file("ok.md", "Could we ask about the dose at the visit?"))
        self.assertEqual(code, 0)


class FindingCare(CareTest):
    def test_clinician_search_maps_words_caps_results_and_refuses_state_alone(self):
        self.route(NPPES, "npiregistry", "taxonomy_description=cardiovascular")
        code, out = self.run_cli("find", "clinician", "--specialty", "Cardiologist", "--zip", "05401", "--limit", "500")
        self.assertEqual(code, 0)
        self.assertIn("limit=200", self.requests[-1])
        self.assertIn("enumeration_type=NPI-1", self.requests[-1])
        self.assertEqual(out["clinicians"][0]["npi"], "1245319599")  # the primary specialty match sorts first
        self.assertEqual(out["clinicians"][1]["phone"], "802-555-0100")
        code, out = self.run_cli("find", "clinician", "--specialty", "cardiology", "--state", "VT")
        self.assertEqual((code, out["code"]), (2, "usage"))
        self.route({"Errors": [{"description": "No valid search criteria provided"}]}, "npiregistry", "Nowhere")
        code, out = self.run_cli("find", "clinician", "--specialty", "x", "--city", "Nowhere", "--state", "VT")
        self.assertEqual((code, out["code"]), (1, "bad_search"))

    def test_facilities_sort_by_rating_with_missing_ratings_last(self):
        self.route(CMS, "datastore/query/4pq5-n9py")
        self.route(CMS_META, "metastore/schemas/dataset/items/4pq5-n9py")
        code, out = self.run_cli("find", "facility", "nursing-home", "--state", "vt", "--city", "Springfield")
        self.assertEqual(code, 0)
        self.assertEqual([f["overall"] for f in out["facilities"]], ["4", "2", "Not Available"])
        self.assertEqual(out["facilities"][0]["phone"], "802-555-0101")
        self.assertIn("updated 2026-09-30", out["data"])
        query = next(r for r in self.requests if "datastore" in r)
        self.assertIn("conditions[0][value]=VT", query)
        self.assertIn("conditions[1][property]=citytown", query)

    def test_trials_keep_open_sites_in_the_place_asked_and_never_judge_eligibility(self):
        self.route(TRIALS, "clinicaltrials.gov/api/v2/studies", "query.cond=heart failure")
        self.route({"apiVersion": "2.0.5", "dataTimestamp": "2026-10-15T09:00:05"}, "clinicaltrials.gov/api/v2/version")
        code, out = self.run_cli("find", "trial", "--condition", "heart failure", "--state", "VT")
        self.assertEqual(code, 0)
        self.assertEqual([s["nct"] for s in out["studies"]], ["NCT00000001", "NCT00000004"])
        first, second = out["studies"]
        self.assertTrue(first["placebo"])
        self.assertIn("300 to 3,000", first["phase"])  # FDA, Step 3: Clinical Research
        self.assertEqual(second["phase"], "phase not applicable")
        self.assertIn("Ask your doctor whether you qualify", out["ask"])
        self.assertTrue(any("query.locn=Vermont, United States" in r for r in self.requests))


class Brief(CareTest):
    def test_brief_has_the_sections_in_order_and_credits_its_sources(self):
        self.two_meds()
        self.run_cli("add", "user_a", "condition", "type 2 diabetes", "--on", "2019-03-01")
        self.run_cli("add", "user_a", "visit", "cardiology follow-up", "--on", "2026-10-22")
        self.run_cli("add", "user_a", "question", "Is the swelling worth checking now?")
        code, out = self.run_cli("brief", "user_a")
        self.assertEqual(code, 0)
        text = out["markdown"]
        order = ["# user_a's care brief", "Prepared 2026-10-15", "## What to do next", "## Questions for the next "
                 "appointment", "## Conditions", "## Medicines", "## Allergies", "## Care team", "## Recent visits",
                 "## Documents", "## Care log", "## Sources"]
        positions = [text.index(heading) for heading in order]
        self.assertEqual(positions, sorted(positions))
        self.assertIn("**cardiology follow-up on 2026-10-22**", text)
        self.assertIn("No record is not the same as no allergy", text)
        self.assertIn("NLM is not responsible for the product and does not endorse", text)
        self.assertIn("not medical advice", text)
        code, out = self.run_cli("brief", "user_a", "--out", str(SKILL / "brief.md"))
        self.assertEqual((code, out["code"]), (2, "usage"))
        target = Path(self.state.name) / "user_a-brief.md"
        code, out = self.run_cli("brief", "user_a", "--out", str(target))
        self.assertTrue(target.read_text(encoding="utf-8").startswith("# user_a's care brief"))


class Data(CareTest):
    def test_rule_files_cite_sources_and_refuse_dates_they_do_not_cover(self):
        for name in ("rules", "sources"):
            data = json.loads((SKILL / "references" / "data" / f"{name}.json").read_text(encoding="utf-8"))
            self.care.Rules(data, name)
            self.assertEqual(data["checked"], "2026-10-15")
            for rule in data["rules"]:
                self.assertTrue(rule["source"]["url"].startswith("https://"), rule["id"])
                for pattern in rule.get("patterns", []) + rule.get("also", []):
                    re.compile(pattern)
        self.rxnorm()
        code, out = self.run_cli("med", "lookup", "examplestatin", today="2027-11-01")
        self.assertEqual((code, out["code"]), (1, "unsupported_date"))
        code, out = self.run_cli("sources")
        self.assertEqual({s["host"] for s in out["sources"]},
                         {"rxnav.nlm.nih.gov", "api.fda.gov", "dailymed.nlm.nih.gov", "clinicaltrials.gov",
                          "npiregistry.cms.hhs.gov", "data.cms.gov"})

    def test_nested_usage_errors_name_the_subcommand(self):
        code, out = self.run_cli("med", "add", "user_a")
        self.assertEqual((code, out["code"]), (2, "usage"))
        self.assertIn("care med add", out["usage"])
        code, out = self.run_cli("med", "watch", "--days", "0")
        self.assertEqual((code, out["code"]), (2, "usage"))


if __name__ == "__main__":
    unittest.main()
