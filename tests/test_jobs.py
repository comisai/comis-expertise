"""Tests for the job-search skill's command. Network reads are replaced by
fakes; the store and every command run for real in a temporary state
directory."""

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
import zipfile
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent.parent / "skills" / "job-search" / "scripts" / "jobs"


def load():
    sys.dont_write_bytecode = True
    loader = importlib.machinery.SourceFileLoader("jobs_cli", str(SCRIPT))
    spec = importlib.util.spec_from_loader("jobs_cli", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


GREENHOUSE = {"jobs": [
    {"id": 1, "title": "Data Engineer", "location": {"name": "Berlin"}, "absolute_url": "https://example.com/1",
     "first_published": "2026-10-01T00:00:00Z", "requisition_id": "R-1",
     "content": "&lt;p&gt;Requirements&lt;/p&gt;&lt;ul&gt;&lt;li&gt;Python and SQL&lt;/li&gt;&lt;/ul&gt;",
     "pay_input_ranges": [{"min_cents": 7000000, "max_cents": 9000000, "currency_type": "EUR"}]},
    {"id": 2, "title": "Senior Data Engineer", "location": {"name": "Remote"}, "absolute_url": "https://example.com/2"},
    {"id": 3, "title": "Data Engineering Intern", "location": {"name": "Berlin"}, "absolute_url": "https://example.com/3"},
    {"id": 4, "title": "Office Manager", "location": {"name": "Berlin"}, "absolute_url": "https://example.com/4"},
]}


class JobsTest(unittest.TestCase):
    def setUp(self):
        self.state = tempfile.TemporaryDirectory()
        self.saved = os.environ.get("XDG_STATE_HOME")
        os.environ["XDG_STATE_HOME"] = self.state.name
        self.jobs = load()
        self.pages = {}
        self.requests = []
        self.jobs.get = self.fake_get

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

    def run_cli(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.jobs.main(["--json", "--today", "2026-10-15", *argv])
        text = out.getvalue()
        return code, (json.loads(text) if text.strip().startswith("{") else text)

    def text(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.jobs.main(list(argv))
        return code, out.getvalue()

    def file(self, name, content):
        path = Path(self.state.name) / name
        if isinstance(content, bytes):
            path.write_bytes(content)
        else:
            path.write_text(content, encoding="utf-8")
        return str(path)


class Boards(JobsTest):
    def test_careers_urls_resolve_to_boards_and_refusals_name_the_reason(self):
        cases = {
            "https://job-boards.greenhouse.io/example": ("greenhouse", "example"),
            "https://boards.eu.greenhouse.io/example/jobs/123": ("greenhouse", "example"),
            "https://jobs.lever.co/example-co": ("lever", "example-co"),
            "https://jobs.ashbyhq.com/example": ("ashby", "example"),
            "https://apply.workable.com/example/": ("workable", "example"),
            "https://careers.smartrecruiters.com/Example": ("smartrecruiters", "Example"),
            "https://example.bamboohr.com/careers": ("bamboohr", "example"),
            "https://example.jobs.personio.de/": ("personio", "example"),
            "https://example.teamtailor.com/jobs": ("teamtailor", "example"),
            "https://example.breezy.hr/": ("breezy", "example"),
            "https://ats.rippling.com/example/jobs": ("rippling", "example"),
            "lever:example": ("lever", "example"),
        }
        for url, expected in cases.items():
            self.assertEqual(self.jobs.detect_board(url), expected, url)
        for url, needle in (("https://www.linkedin.com/jobs/view/1", "LinkedIn"),
                            ("https://example.wd1.myworkdayjobs.com/x", "POST"),
                            ("https://uk.indeed.com/viewjob?jk=1", "Indeed")):
            with self.assertRaises(self.jobs.Failure) as caught:
                self.jobs.detect_board(url)
            self.assertIn(needle, str(caught.exception))
        with self.assertRaises(self.jobs.Failure):
            self.jobs.detect_board("https://careers.example.com/")

    def test_watch_reads_the_board_and_filters_by_targets(self):
        self.pages["https://boards-api.greenhouse.io/v1/boards/example/jobs"] = GREENHOUSE
        self.run_cli("targets", "--titles", "data engineer", "--exclude", "intern", "--locations", "Berlin,remote")
        code, out = self.run_cli("watch", "https://job-boards.greenhouse.io/example", "--company", "Example Co")
        self.assertEqual(code, 0)
        self.assertEqual(out["summary"], "4 open postings, 2 matching your targets")
        self.assertEqual([m["title"] for m in out["matching"]], ["Data Engineer", "Senior Data Engineer"])
        posting = self.run_cli("show", out["matching"][0]["key"])[1]["posting"]
        self.assertEqual((posting["salary"], posting["published"], posting["requisition"], posting["age_days"]),
                         ("70000-90000 EUR", "2026-10-01", "R-1", 14))

    def test_scan_prints_only_new_postings_and_marks_closed_ones(self):
        board = {"jobs": GREENHOUSE["jobs"][:2]}
        self.pages["https://boards-api.greenhouse.io/v1/boards/example/jobs"] = lambda url: board
        self.run_cli("watch", "greenhouse:example", "--company", "Example Co")
        self.assertEqual(self.text("scan", "--check"), (0, ""))
        board = {"jobs": [GREENHOUSE["jobs"][1], GREENHOUSE["jobs"][3]]}
        code, output = self.text("scan", "--check")
        self.assertEqual(code, 0)
        self.assertEqual(len(output.splitlines()), 1)
        self.assertTrue(output.startswith("new example-co-office-manager-"))
        closed = self.run_cli("show", "example-co-data-engineer")[1]["posting"]
        self.assertFalse(closed["open"])

    def test_a_failed_board_is_reported_by_the_check(self):
        self.pages["https://boards-api.greenhouse.io/v1/boards/example/jobs"] = GREENHOUSE
        self.run_cli("watch", "greenhouse:example")
        self.pages.clear()
        code, output = self.text("scan", "--check")
        self.assertEqual(code, 1)
        self.assertIn("failed greenhouse:example", output)

    def test_other_board_shapes(self):
        self.pages["https://api.lever.co/v0/postings/example"] = [
            {"text": "Support Lead", "categories": {"location": "Austin"}, "hostedUrl": "https://example.com/l",
             "createdAt": 1759276800000, "descriptionPlain": "Help customers.", "workplaceType": "remote"}]
        self.pages["https://example.jobs.personio.de/xml"] = (
            "<workzag-jobs><position><id>7</id><name>Accountant</name><office>Munich</office>"
            "<createdAt>2026-09-30T10:00:00+00:00</createdAt><jobDescriptions><jobDescription><name>Tasks</name>"
            "<value><![CDATA[<p>Close the books</p>]]></value></jobDescription></jobDescriptions></position></workzag-jobs>")
        self.pages["https://example.teamtailor.com/jobs.rss"] = (
            "<rss><channel><item><title>Nurse</title><link>https://example.com/t</link>"
            "<pubDate>Tue, 30 Sep 2026 10:00:00 +0000</pubDate><description>Care</description></item></channel></rss>")
        lever = self.jobs.read_board("lever", "example", "Example")[0]
        self.assertEqual((lever["title"], lever["published"], lever["remote"]), ("Support Lead", "2025-10-01", True))
        personio = self.jobs.read_board("personio", "example", "Example")[0]
        self.assertEqual((personio["title"], personio["location"], personio["published"]), ("Accountant", "Munich", "2026-09-30"))
        self.assertIn("Close the books", personio["description"])
        teamtailor = self.jobs.read_board("teamtailor", "example", "Example")[0]
        self.assertEqual((teamtailor["title"], teamtailor["published"]), ("Nurse", "2026-09-30"))

    def test_the_same_job_from_two_sources_is_stored_once(self):
        a = self.jobs.posting("Example Co", "Data Engineer", "Berlin", "https://a.example", "greenhouse:example")
        b = self.jobs.posting(" example co", "Data  Engineer", "berlin", "https://b.example", "remotive")
        self.assertEqual(a["key"], b["key"])
        other = self.jobs.posting("Example Co", "Data Engineer", "Paris", "https://c.example", "remotive")
        self.assertNotEqual(a["key"], other["key"])


class Feeds(JobsTest):
    def test_feeds_are_read_at_most_once_an_hour(self):
        self.pages["https://remotive.com/api/remote-jobs"] = {"jobs": [
            {"company_name": "Example", "title": "Python Developer", "candidate_required_location": "Europe",
             "url": "https://remotive.example/1", "publication_date": "2026-10-14T00:00:00"}]}
        code, out = self.run_cli("feed", "remotive", "--search", "python")
        self.assertEqual((code, out["summary"]), (0, "1 posting read, 1 new, 1 matching your targets"))
        self.assertIn("Credit Remotive", out["credit"])
        self.assertEqual(self.run_cli("feed", "remotive")[1]["code"], "too_soon")
        self.assertEqual(self.run_cli("feed", "remotive", "--force")[0], 0)

    def test_hacker_news_lines_in_any_order(self):
        self.assertEqual(self.jobs.hn_fields("Example | https://example.com | Remote (EU) | Backend Engineer | $120k"),
                         ("Example", "Backend Engineer", "Remote (EU)"))
        self.assertEqual(self.jobs.hn_fields("Example ( https://example.com ) | Designer | Berlin"),
                         ("Example", "Designer", "Berlin"))
        self.assertEqual(self.jobs.hn_fields("just a sentence"), ("", "", ""))


class Applications(JobsTest):
    def add(self, company="Example Co", title="Data Engineer", text="Requirements: Python, SQL, Airflow and Snowflake."):
        path = self.file("posting.txt", text)
        return self.run_cli("add", "https://example.com/job", "--company", company, "--title", title, "--text", path)[1]["key"]

    def test_add_refuses_boards_that_forbid_automation(self):
        code, out = self.run_cli("add", "https://www.linkedin.com/jobs/view/1")
        self.assertEqual((code, out["code"]), (1, "unsupported_site"))
        self.assertEqual(self.requests, [])
        self.assertEqual(self.run_cli("add", "https://example.com/job")[0], 2)

    def test_add_reads_a_greenhouse_posting_url(self):
        self.pages["https://boards-api.greenhouse.io/v1/boards/example/jobs/1"] = GREENHOUSE["jobs"][0]
        code, out = self.run_cli("add", "https://job-boards.greenhouse.io/example/jobs/1", "--company", "Example Co")
        self.assertEqual((code, out["title"]), (0, "Data Engineer"))
        self.assertIn("Python and SQL", self.run_cli("show", out["key"], "--full")[1]["description"])

    def test_evaluate_weighs_scores_and_gates_stop_a_draft(self):
        key = self.add()
        code, out = self.run_cli("evaluate", key, "--skills", "80", "--experience", "70", "--culture", "50", "--career", "90")
        self.assertEqual((out["score"], out["state"]), (76, "evaluated"))
        self.assertTrue(out["verdict"].startswith("strong fit"))
        self.assertEqual(out["flags"], ["eligibility"])
        code, out = self.run_cli("evaluate", key, "--language", "fail")
        self.assertEqual((out["score"], out["state"]), (None, "skipped"))
        self.assertIn("language gate", out["verdict"])
        other = self.add(title="Analytics Engineer")
        self.assertEqual(self.run_cli("evaluate", other, "--skills", "80")[0], 2)

    def test_keywords_report_coverage_and_honest_gaps(self):
        key = self.add()
        cv = self.file("cv.md", "Built Python and SQL pipelines with Airflow.")
        code, out = self.run_cli("keywords", key, "--cv", cv)
        self.assertIn("python", out["covered"])
        self.assertIn("snowflake", out["missing"])
        self.assertIn("gap stays a gap", out["note"])

    def test_facts_flags_unbacked_numbers_and_names(self):
        key = self.add(company="Globex")
        profile = self.file("profile.md", "Data engineer at Acme since 2021. Cut costs 30%. Python, AWS.")
        draft = self.file("letter.md", "At Acme I cut costs 30% and then 45% at Initech, using AWS. Globex needs this.")
        code, out = self.run_cli("facts", draft, "--profile", profile, "--posting", key)
        self.assertEqual(code, 1)
        self.assertEqual(out["numbers"], ["45%"])
        self.assertEqual(out["names"], ["Initech"])
        clean = self.file("clean.md", "At Acme I cut costs 30% using AWS.")
        self.assertEqual(self.run_cli("facts", clean, "--profile", profile)[0], 0)

    def test_ats_check_finds_what_parsers_drop(self):
        body = "".join(f"<w:p><w:r><w:t>{t}</w:t></w:r></w:p>" for t in
                       ["Experience", "Built data pipelines for analytics teams. " * 30, "Education", "Skills"])
        archive = io.BytesIO()
        with zipfile.ZipFile(archive, "w") as z:
            z.writestr("word/document.xml", f"<w:document><w:body>{body}<w:txbxContent>x</w:txbxContent></w:body></w:document>")
            z.writestr("word/header1.xml", "<w:hdr><w:t>user_a@example.com</w:t></w:hdr>")
        code, out = self.run_cli("ats", self.file("cv.docx", archive.getvalue()))
        self.assertEqual(code, 1)
        self.assertTrue(any("email" in p for p in out["problems"]))
        self.assertTrue(any("text boxes" in p for p in out["problems"]))
        self.assertTrue(any("header or footer" in w for w in out["warnings"]))

    def test_lint_limits_and_placeholders(self):
        draft = self.file("followup.md", "Hi {{name}}, just checking in! " + "word " * 130)
        code, out = self.run_cli("lint", draft, "--kind", "followup")
        self.assertEqual(code, 1)
        self.assertTrue(any("placeholders" in e for e in out["errors"]))
        self.assertTrue(any("under 120" in e for e in out["errors"]))
        answer = self.file("answer.md", "I build reliable data pipelines.")
        self.assertEqual(self.run_cli("lint", answer, "--kind", "answer", "--limit", "20")[0], 1)

    def test_states_move_forward_and_follow_ups_come_due(self):
        a, b = self.add(), self.add(title="Analytics Engineer")
        self.run_cli("status", a, "applied", "--on", "2026-10-01")
        self.run_cli("status", b, "applied", "--on", "2026-10-10")
        self.run_cli("status", b, "interview", "--on", "2026-10-13")
        due = {d["key"]: d["action"] for d in self.run_cli("due")[1]["due"]}
        self.assertEqual(due[a], "follow-up 1 of 2")
        self.assertEqual(due[b], "thank-you note for the interview")
        self.run_cli("log", b, "followup", "--on", "2026-10-14", "--note", "thank-you note")
        self.run_cli("log", a, "followup", "--on", "2026-10-08")
        self.run_cli("log", a, "followup", "--on", "2026-10-09")
        out = self.run_cli("due")[1]
        self.assertEqual([d["key"] for d in out["due"]], [])
        late = self.jobs.due_items(self.jobs.store(), self.jobs.date(2026, 10, 20))
        self.assertEqual([d["action"] for d in late][:1], ["no reply after two follow-ups: mark it expired or keep waiting"])
        code, out = self.run_cli("status", b, "applied")
        self.assertEqual((code, out["code"]), (1, "bad_transition"))
        self.run_cli("status", a, "rejected", "--on", "2026-10-15")
        self.assertEqual(self.run_cli("status", a, "interview")[0], 1)
        summary = self.run_cli("pipeline")[1]["summary"]
        self.assertEqual(summary, "2 applied, 1 with a reply, 1 interviewing, 0 offers")

    def test_reposts_count_as_a_ghost_signal(self):
        db = self.jobs.store()
        for day, url in (("2026-08-01", "a"), ("2026-09-01", "b"), ("2026-09-01", "c")):
            job = self.jobs.posting("Example Co", "Data Engineer", url, f"https://example.com/{url}", "manual")
            self.jobs.save_postings(db, [job])
            db.execute("UPDATE postings SET first_seen = ? WHERE key = ?", (f"{day}T00:00:00+00:00", job["key"]))
        db.commit()
        row = db.execute("SELECT * FROM postings WHERE location = 'b'").fetchone()
        self.assertEqual(self.jobs.reposts(db, row), 1)

    def test_errors_inside_a_command_print_its_full_usage(self):
        key = self.add()
        code, out = self.run_cli("status", key, "nowhere")
        self.assertEqual(code, 2)
        self.assertIn("key state", out["usage"])
        self.assertIn("--on ON", out["usage"])

    def test_export_and_program_exit_codes(self):
        key = self.add()
        self.run_cli("status", key, "applied")
        code, output = self.text("export")
        self.assertEqual(output.splitlines()[0].split(",")[:5], ["key", "company", "title", "location", "state"])
        self.assertIn("applied", output.splitlines()[1])
        result = subprocess.run([sys.executable, str(SCRIPT), "status"], capture_output=True, text=True,
                                env={**os.environ, "XDG_STATE_HOME": self.state.name})
        self.assertEqual(result.returncode, 2)
        self.assertIn("code: usage", result.stdout)


if __name__ == "__main__":
    unittest.main()
