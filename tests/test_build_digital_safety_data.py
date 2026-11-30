"""The phishing half of tools/build-digital-safety-data.py.

The feed is a local file. These tests use a few made-up hosts so the
brand filter can be checked without downloading a list."""

import importlib.machinery
import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.dont_write_bytecode = True


def load():
    loader = importlib.machinery.SourceFileLoader(
        "build_digital_safety_data", str(ROOT / "tools" / "build-digital-safety-data.py"))
    spec = importlib.util.spec_from_loader("build_digital_safety_data", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class PhishingFeed(unittest.TestCase):
    def setUp(self):
        self.build = load()
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_reads_the_destroylist_file_and_skips_comments(self):
        (self.folder / "active_domains.txt").write_text(
            "# comment\n\nPayPal-Secure-Login.example\nwww.paypal.com\nexample.com\nlogin.weebly.com\n",
            encoding="utf-8")
        hosts = self.build.read_phishing_hosts(self.folder)
        self.assertEqual(hosts, [
            "paypal-secure-login.example", "www.paypal.com", "example.com", "login.weebly.com"])

    def test_brand_filter_keeps_an_impostor_and_drops_the_real_domain(self):
        kept, dropped = self.build.select_phishing_hosts([
            "paypal-secure-login.example", "www.paypal.com", "example.com", "login.weebly.com"])
        self.assertEqual(kept, ["paypal-secure-login.example"])
        self.assertEqual(dropped, 0)

    def test_header_names_the_mit_feed(self):
        header = self.build.phishing_header("abc123", "2026-11-30", 4, ["paypal-secure-login.example"], 0)
        text = "\n".join(header)
        self.assertIn("# name: PhishDestroy Destroylist", text)
        self.assertIn("# source: https://github.com/phishdestroy/destroylist", text)
        self.assertIn("# feed: dns/active_domains.txt", text)
        self.assertIn("# commit: abc123", text)
        self.assertIn("# snapshot: 2026-11-30", text)
        self.assertIn("# license: MIT, Copyright (c) 2019 PhishDestroy", text)
        self.assertIn("4 hosts) cut to 1", text)
        self.assertIn("# entries: 1", text)


if __name__ == "__main__":
    unittest.main()


class SnapshotDates(unittest.TestCase):
    """One builder run writes the phishing list and the host table's counts,
    so the builder, the table and the sources page name the list's day."""

    def test_the_host_table_and_its_sources_row_carry_the_phishing_snapshot_day(self):
        data = ROOT / "skills" / "digital-safety" / "references" / "data"
        header = (data / "phishing-domains.txt").read_text(encoding="utf-8")
        day = next(line.split(":", 1)[1].strip() for line in header.splitlines()
                   if line.startswith("# snapshot:"))
        import json
        self.assertEqual(json.loads((data / "hosts.json").read_text(encoding="utf-8"))["built"], day)
        self.assertEqual(load().BUILT, day)
        sources = (ROOT / "skills" / "digital-safety" / "references" / "sources.md").read_text(encoding="utf-8")
        row = next(line for line in sources.splitlines() if line.startswith("| `hosts.json` |"))
        self.assertIn(day, row)
