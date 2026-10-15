"""Tests for the sales skill's command. Network reads are replaced by fakes;
everything else runs against a real store in a temporary state directory."""

import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "skills" / "sales" / "scripts" / "sales"


def load():
    # A bytecode cache would land in the skill folder and reach the import.
    sys.dont_write_bytecode = True
    loader = importlib.machinery.SourceFileLoader("sales_cli", str(SCRIPT))
    spec = importlib.util.spec_from_loader("sales_cli", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class SalesTest(unittest.TestCase):
    def setUp(self):
        self.state = tempfile.TemporaryDirectory()
        self.env = patched_env({"XDG_STATE_HOME": self.state.name})
        self.env.__enter__()
        self.sales = load()
        self.requests = []
        self.sales.get = self.fake_get
        self.sales.time.sleep = lambda seconds: None
        self.pages = {}

    def tearDown(self):
        self.env.__exit__(None, None, None)
        self.state.cleanup()

    def fake_get(self, url, timeout=30.0):
        self.requests.append(url)
        for prefix, answer in self.pages.items():
            if url.startswith(prefix):
                return answer(url) if callable(answer) else answer
        return 404, ""

    def run_cli(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.sales.main(["--json", *argv])
        text = out.getvalue()
        return code, (json.loads(text) if text.strip().startswith("{") else text)


class StoreAndEmail(SalesTest):
    def test_note_rejects_unknown_signal_and_bad_bool(self):
        code, out = self.run_cli("note", "example.com", "MADE_UP")
        self.assertEqual((code, out["code"]), (2, "usage"))
        code, out = self.run_cli("note", "example.com", "NO_WEBSITE", "maybe")
        self.assertEqual(code, 2)
        self.assertIn("note", out["usage"])

    def test_learned_pattern_ranks_first_and_builds_contacts(self):
        self.assertEqual(self.run_cli("email", "learn", "j.doe@example.com", "Jane", "Doe")[1]["pattern"], "{fi}.{l}")
        code, out = self.run_cli("email", "guess", "John", "Smith", "example.com", "--best")
        self.assertEqual(out["candidates"], [{"pattern": "{fi}.{l}", "address": "j.smith@example.com"}])
        code, out = self.run_cli("contact", "add", "example.com", "John", "Smith", "--title", "Owner")
        self.assertEqual(out["contact"]["email"], "j.smith@example.com")
        self.assertEqual(out["contact"]["status"], "guess")

    def test_a_company_added_by_name_is_found_by_its_name(self):
        self.run_cli("add", "Example Roofing", "--location", "Example City")
        code, out = self.run_cli("note", "Example Roofing", "UNCLAIMED_LISTING", "true")
        self.assertEqual((code, out["company"]), (0, "example roofing"))
        self.assertEqual(len(self.run_cli("companies")[1]["companies"]), 1)

    def test_built_address_cannot_be_marked_verified(self):
        code, out = self.run_cli("contact", "add", "example.com", "John", "Smith", "--status", "verified")
        self.assertEqual(code, 2)
        self.assertEqual(self.run_cli("contacts")[1]["contacts"], [])

    def test_opt_out_sticks_and_never_exports(self):
        self.run_cli("contact", "add", "example.com", "Ann", "Lee", "--email", "ann@example.com", "--status", "opted_out")
        code, out = self.run_cli("contact", "add", "example.com", "Ann", "Lee", "--email", "ann@example.com", "--status", "verified")
        self.assertEqual(out["contact"]["status"], "opted_out")
        self.assertEqual(self.run_cli("export", "--status", "verified,opted_out")[0], 2)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.sales.main(["export", "--status", "verified"])
        self.assertNotIn("ann@example.com", out.getvalue())

    def test_latest_observation_replaces_earlier_ones(self):
        self.run_cli("note", "example.com", "UNCLAIMED_LISTING", "true")
        self.assertEqual(len(self.run_cli("companies", "--require", "UNCLAIMED_LISTING")[1]["companies"]), 1)
        self.run_cli("note", "example.com", "UNCLAIMED_LISTING", "false")
        self.assertEqual(self.run_cli("companies", "--require", "UNCLAIMED_LISTING")[1]["companies"], [])
        self.assertEqual(len(self.run_cli("companies", "--exclude", "UNCLAIMED_LISTING")[1]["companies"]), 1)

    def test_export_defaults_to_verified_and_follows_filters(self):
        self.run_cli("contact", "add", "example.com", "Ann", "Lee", "--email", "ann@example.com", "--status", "verified")
        self.run_cli("contact", "add", "example.com", "Bo", "Ray")
        self.run_cli("contact", "add", "example.org", "Cy", "Fox", "--email", "cy@example.org", "--status", "verified")
        self.run_cli("note", "example.org", "HIRING_ROLE", "Office Manager")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.sales.main(["export", "--require", "HIRING_ROLE"])
        lines = out.getvalue().splitlines()
        self.assertEqual(lines[0].split(",")[:5], ["first_name", "last_name", "title", "email", "email_status"])
        self.assertEqual(len(lines), 2)
        self.assertIn("cy@example.org", lines[1])


class Network(SalesTest):
    def test_discover_geocodes_once_and_records_signals(self):
        self.pages["https://nominatim.openstreetmap.org/"] = (200, json.dumps([{"lat": "40.0", "lon": "-105.2"}]))
        elements = [
            {"type": "node", "id": 1, "tags": {"name": "Pipe Co", "website": "https://www.pipe.example.com", "craft": "plumber"}},
            {"type": "node", "id": 2, "tags": {"name": "No Site Plumbing", "phone": "555-0100", "craft": "plumber"}},
            {"type": "node", "id": 3, "tags": {"name": "Listing", "website": "https://www.yelp.com/biz/x"}},
            {"type": "way", "id": 4, "tags": {}},
        ]
        throttled = {"count": 0}

        def overpass(url):
            throttled["count"] += 1
            return (429, "") if throttled["count"] == 1 else (200, json.dumps({"elements": elements}))

        self.pages["https://overpass"] = overpass
        code, out = self.run_cli("discover", "plumber", "--near", "Example City")
        self.assertEqual(code, 0)
        self.assertEqual(out["summary"], "2 new, 0 updated, 2 skipped near Example City")
        self.assertEqual(self.run_cli("companies", "--require", "NO_WEBSITE")[1]["companies"][0]["company"], "osm:node/2")
        self.run_cli("discover", "plumber", "--near", "example city")
        self.assertEqual(sum("nominatim" in url for url in self.requests), 1)

    def test_discover_refuses_terms_it_cannot_answer(self):
        code, out = self.run_cli("discover", "software company", "--near", "Example City")
        self.assertEqual((code, out["code"]), (1, "unsupported_term"))
        self.assertEqual(self.requests, [])

    def test_discover_fails_when_every_mirror_throttles(self):
        self.pages["https://nominatim.openstreetmap.org/"] = (200, json.dumps([{"lat": "1", "lon": "2"}]))
        self.pages["https://overpass"] = (429, "")
        code, out = self.run_cli("discover", "dentist", "--near", "Example City")
        self.assertEqual((code, out["code"]), (1, "throttled"))
        self.assertEqual(self.run_cli("companies")[1]["companies"], [])

    def test_profile_reads_signals_from_the_home_page(self):
        html = """<html><head><title>Pipe Co | Plumbing</title>
        <script src="https://js.hs-scripts.com/1.js"></script>
        <script src="https://widget.intercom.io/widget/x"></script>
        <script>gtag('config', 'AW-1234567');</script></head>
        <body><a href="/careers">Jobs</a><a href="/contact-us">Contact</a>
        office@pipe.example.com logo@2x.png someone@other.example.net</body></html>"""
        self.pages["https://pipe.example.com/"] = (200, html)
        self.pages["https://dns.google/"] = (200, json.dumps(
            {"Status": 0, "Answer": [{"type": 15, "data": "20 alt.aspmx.l.google.com."},
                                     {"type": 15, "data": "10 aspmx.l.google.com."}]}))
        code, out = self.run_cli("profile", "pipe.example.com")
        self.assertEqual(code, 0)
        signals = {(s["code"], s["value"]) for s in out["signals"]}
        self.assertTrue({("TECH_STACK", "HubSpot"), ("TECH_STACK", "Intercom"), ("HAS_LIVE_CHAT", "true"),
                         ("NO_ONLINE_BOOKING", "true"), ("RUNNING_GOOGLE_ADS", "true"),
                         ("NO_SCHEMA_MARKUP", "true"), ("SITE_EMAIL", "office@pipe.example.com"),
                         ("CAREERS_PAGE", "https://pipe.example.com/careers"),
                         ("CONTACT_PAGE", "https://pipe.example.com/contact-us"),
                         ("MAIL_PROVIDER", "google")} <= signals)
        self.assertNotIn(("SITE_EMAIL", "someone@other.example.net"), signals)
        self.assertEqual(self.run_cli("show", "pipe.example.com")[1]["company"]["name"], "Pipe Co")

    def test_gate_refusal_is_reported_not_retried(self):
        def refused(url, timeout=30.0):
            raise self.sales.Failure("refused", "The Gate refused the read of example.com (policy_denied).")

        self.sales.get = refused
        code, out = self.run_cli("mx", "example.com")
        self.assertEqual((code, out["code"]), (1, "refused"))


class Lint(SalesTest):
    def test_blocks_what_must_never_reach_a_prospect(self):
        errors, _ = self.sales.lint("Re: hello", "Click here {{first_name}} https://a.example https://b.example <p>",
                                   to="nobody", status="guess")
        joined = " ".join(errors)
        for needle in ("invalid recipient", "not deliverable", "merge tags", "spam or AI", "2 links", "HTML", "Re:"):
            self.assertIn(needle, joined)

    def test_risky_needs_explicit_allowance_and_replies_skip_status(self):
        self.assertTrue(self.sales.lint("a b", "Body text.", status="risky")[0])
        self.assertFalse(self.sales.lint("a b", "Body text.", status="risky", allow_risky=True)[0])
        self.assertFalse(self.sales.lint("", "Thanks, Thursday works.", status="guess", reply=True)[0])

    def test_style_rules_warn(self):
        errors, warnings = self.sales.lint("Your Growth Plan Here Today Now", "We noticed your site! " + "word " * 80 + "Free? Really?",
                                           step=1)
        self.assertEqual(errors, [])
        joined = " ".join(warnings)
        for needle in ("exclamation", "starts with I or We", "2 questions", "aim under 75", "free", "lowercase"):
            self.assertIn(needle, joined)

    def test_exit_code_follows_errors(self):
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as draft:
            draft.write("Subject: your lead flow\n\nAnn, the booking page closes at 5pm.\n\nHow are evening calls handled?\n")
        self.addCleanup(os.unlink, draft.name)
        self.assertEqual(self.run_cli("lint", draft.name, "--status", "verified", "--step", "1")[0], 0)
        self.assertEqual(self.run_cli("lint", draft.name, "--status", "guess")[0], 1)


class Output(SalesTest):
    def test_toon_quotes_ambiguous_values_and_cuts_long_ones(self):
        text = self.sales.toon({"rows": [{"a": "x,y", "b": "true", "c": "-1"}], "long": "z" * 600, "empty": []})
        self.assertIn('rows[1]{a,b,c}:\n  "x,y","true","-1"', text)
        self.assertIn("(600 characters; use --json)", text)
        self.assertIn("empty[0]:", text)

    def test_runs_as_a_program(self):
        result = subprocess.run([sys.executable, str(SCRIPT), "signals"], capture_output=True, text=True,
                                env={**os.environ, "XDG_STATE_HOME": self.state.name})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.startswith("summary: 19 signals"))
        self.assertIn("help[2]:", result.stdout)
        result = subprocess.run([sys.executable, str(SCRIPT), "show"], capture_output=True, text=True,
                                env={**os.environ, "XDG_STATE_HOME": self.state.name})
        self.assertEqual(result.returncode, 2)
        self.assertIn("code: usage", result.stdout)


@contextlib.contextmanager
def patched_env(values):
    saved = {k: os.environ.get(k) for k in values}
    os.environ.update(values)
    try:
        yield
    finally:
        for k, v in saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v


if __name__ == "__main__":
    unittest.main()
