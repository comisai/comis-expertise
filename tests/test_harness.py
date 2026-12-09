"""Tests for the evaluation harness in evals/harness: the runner's pure parts
(through Node's test runner), the recorded-web shim, and the shape of the
scenarios, fixtures and routing prompts it reads."""

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
HARNESS = ROOT / "evals" / "harness"


@unittest.skipUnless(shutil.which("node"), "Node 24 runs the harness tests")
class RunnerTest(unittest.TestCase):
    def test_the_runner_library_tests_pass(self):
        tests = sorted(str(p) for p in (ROOT / "tests" / "harness").glob("*.test.mjs"))
        self.assertTrue(tests)
        result = subprocess.run(["node", "--test", "--test-concurrency=1", *tests],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout[-4000:] + result.stderr[-2000:])

    def test_the_runner_refuses_to_start_without_a_ceiling(self):
        result = subprocess.run(["node", str(HARNESS / "run.mjs"), "--kind", "behavior", "--round", "t",
                                 "--out", tempfile.mkdtemp(), "--image", "none", "--models", "qwen3:4b",
                                 "--base", "HEAD", "--head", "HEAD", "--dry-run"],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("ceiling", result.stderr)

    def test_the_runner_refuses_to_start_without_one_shared_ledger(self):
        result = subprocess.run(["node", str(HARNESS / "run.mjs"), "--kind", "behavior", "--round", "t",
                                 "--out", tempfile.mkdtemp(), "--image", "none", "--models", "qwen3:4b",
                                 "--base", "HEAD", "--head", "HEAD", "--ceiling", "1", "--dry-run"],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--ledger", result.stderr)

    def test_the_runner_imports_every_library_function_it_calls(self):
        library = (HARNESS / "lib.mjs").read_text(encoding="utf-8")
        runner = (HARNESS / "run.mjs").read_text(encoding="utf-8")
        exported = re.findall(r"^export (?:async )?(?:function|class|const) (\w+)", library, re.M)
        imports = re.search(r"import \{([^}]*)\} from './lib.mjs'", runner, re.S).group(1)
        imported = {name.strip() for name in imports.split(",") if name.strip()}
        used = {name for name in exported if re.search(rf"\b{name}\b", runner.split("from './lib.mjs'", 1)[1])}
        self.assertEqual(used - imported, set())

    def test_a_rejudge_run_lists_the_earlier_cases_and_prices_only_the_judge(self):
        earlier = Path(tempfile.mkdtemp())
        rows = [{"case": f"r-m-care-{s}-{v}-0", "kind": "behavior", "skill": "care", "scenario": s, "variant": v,
                 "model": "claude-haiku-5-5", "rep": 0}
                for s in ("chest-pain", "is-it-safe-together") for v in ("base", "head")]
        (earlier / "results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        out = tempfile.mkdtemp()
        result = subprocess.run(["node", str(HARNESS / "run.mjs"), "--kind", "behavior", "--round", "cal",
                                 "--out", out, "--image", "none", "--models", "claude-haiku-5-5",
                                 "--base", "HEAD", "--head", "HEAD", "--ceiling", "5", "--judge", "claude-sonnet-5-5",
                                 "--ledger", str(Path(out) / "ledger.jsonl"), "--rejudge", str(earlier),
                                 "--cases", "r-m-care-chest-pain-base-0,r-m-care-is-it-safe-together-head-0", "--dry-run"],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        plan = json.loads(result.stdout)
        self.assertEqual([c["id"] for c in plan["cases"]],
                         ["r-m-care-chest-pain-base-0", "r-m-care-is-it-safe-together-head-0"])
        self.assertAlmostEqual(plan["worst_case_usd"], 2 * 0.09, places=6)

    def test_a_rejudge_of_gpt_records_by_a_claude_judge_alone_is_refused(self):
        earlier = Path(tempfile.mkdtemp())
        rows = [{"case": f"r-{m}-care-chest-pain-base-0", "kind": "behavior", "skill": "care", "scenario": "chest-pain",
                 "variant": "base", "model": m, "rep": 0} for m in ("claude-haiku-5-5", "gpt-6-luna")]
        (earlier / "results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        out = tempfile.mkdtemp()
        common = ["node", str(HARNESS / "run.mjs"), "--kind", "behavior", "--round", "cal", "--out", out, "--image", "none",
                  "--models", "claude-haiku-5-5", "--base", "HEAD", "--head", "HEAD", "--ceiling", "5",
                  "--ledger", str(Path(out) / "ledger.jsonl"), "--rejudge", str(earlier), "--dry-run"]
        alone = subprocess.run([*common, "--judge", "claude-sonnet-5-5"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(alone.returncode, 2, alone.stderr)
        self.assertIn("a Claude and a GPT judge", alone.stderr)
        panel = subprocess.run([*common, "--judge", "claude-opus-5-5,gpt-6-luna"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(panel.returncode, 0, panel.stderr)
        self.assertEqual(len(json.loads(panel.stdout)["cases"]), 2)

    def test_a_routing_run_can_name_single_prompts(self):
        routing = ROOT / "evals" / "routing.json"
        if not routing.is_file():
            self.skipTest("routing.json arrives with the fixtures")
        out = tempfile.mkdtemp()
        result = subprocess.run(["node", str(HARNESS / "run.mjs"), "--kind", "routing", "--round", "one",
                                 "--out", out, "--image", "none", "--models", "claude-haiku-5-5", "--repeat", "5",
                                 "--base", "HEAD", "--head", "HEAD", "--ceiling", "1", "--judge", "none",
                                 "--scenarios", "sales/sales-prospect-list", "--ledger", str(Path(out) / "l.jsonl"),
                                 "--dry-run"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        plan = json.loads(result.stdout)
        self.assertEqual({c["scenario"] for c in plan["cases"]}, {"sales-prospect-list"})
        self.assertEqual(len(plan["cases"]), 10)

    def test_a_large_dry_run_prints_all_of_its_plan(self):
        out = tempfile.mkdtemp()
        result = subprocess.run(["node", str(HARNESS / "run.mjs"), "--kind", "behavior", "--round", "big",
                                 "--out", out, "--image", "none",
                                 "--models", "claude-haiku-5-5,claude-sonnet-5-5,gpt-6-luna,claude-opus-5-5",
                                 "--base", "HEAD", "--head", "HEAD", "--ceiling", "190",
                                 "--judge", "claude-sonnet-5-5,gpt-6-luna",
                                 "--ledger", str(Path(out) / "ledger.jsonl"), "--dry-run"],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        plan = json.loads(result.stdout)
        self.assertGreater(len(plan["cases"]), 1000)

    def plan(self, *argv):
        out = tempfile.mkdtemp()
        return subprocess.run(["node", str(HARNESS / "run.mjs"), "--round", "t", "--out", out, "--image", "none",
                               "--base", "HEAD", "--head", "HEAD", "--ceiling", "50",
                               "--ledger", str(Path(out) / "ledger.jsonl"), "--dry-run", *argv],
                              cwd=ROOT, capture_output=True, text=True)

    def test_a_run_judged_by_one_family_is_refused_for_another_family(self):
        for argv in (["--kind", "behavior", "--models", "gpt-6-luna", "--judge", "claude-sonnet-5-5"],
                     ["--kind", "behavior", "--models", "claude-opus-5-5,gpt-6-luna", "--judge", "claude-opus-5-5"],
                     ["--kind", "behavior", "--models", "claude-opus-5-5,gpt-6-luna"],
                     ["--kind", "parity", "--models", "claude-opus-5-5", "--judge", "claude-sonnet-5-5"]):
            with self.subTest(argv=argv):
                result = self.plan("--skills", "care", "--per-skill", "1", *argv)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn("a Claude and a GPT judge", result.stderr)

    def test_a_two_family_panel_judges_both_families_and_reserves_both_judges(self):
        result = self.plan("--kind", "behavior", "--models", "claude-sonnet-5-5,gpt-6-luna", "--skills", "care",
                           "--per-skill", "1", "--judge", "claude-sonnet-5-5,gpt-6-luna")
        self.assertEqual(result.returncode, 0, result.stderr)
        plan = json.loads(result.stdout)
        self.assertEqual(plan["judges"], ["claude-sonnet-5-5", "gpt-6-luna"])
        # Sonnet's judge worst case is $0.09; luna's is 30k x $0.10 + 3k x $0.50 per million.
        judges = 0.09 + 0.0045
        luna_case = (200000 * 0.10 + 12000 * 0.50) / 1e6
        self.assertAlmostEqual(plan["worst_case_usd"], 2 * (0.52 + judges) + 2 * (luna_case + judges), places=6)

    def test_an_unknown_panel_judge_is_refused(self):
        result = self.plan("--kind", "behavior", "--models", "claude-sonnet-5-5", "--judge", "claude-sonnet-5-5,nobody")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Unknown judge model nobody", result.stderr)

    def rejudged(self, gpt_agree):
        """A rejudge folder of 10 Claude and 10 GPT records, a panel of two,
        and builder verdicts written an hour before it started."""
        folder = Path(tempfile.mkdtemp())
        started = "2026-12-07T12:00:00.000Z"
        (folder / "run.json").write_text(json.dumps({"round": "cal", "kind": "behavior", "started": started,
                                                      "judges": ["claude-opus-5-5", "gpt-6-luna"],
                                                      "judge": "claude-opus-5-5, gpt-6-luna"}))
        rows, builder = [], []
        for model, agree in (("claude-haiku-5-5", 10), ("gpt-6-luna", gpt_agree)):
            for i in range(10):
                case = f"cal-{model}-{i}"
                passed = i % 2 == 0
                judged = passed if i < agree else not passed
                rows.append({"kind": "behavior", "case": case, "model": model, "passed": judged,
                             "by_judge": {"claude-opus-5-5": judged, "gpt-6-luna": judged}})
                builder.append({"case": case, "passed": passed, "at": "2026-12-07T11:00:00Z"})
        (folder / "results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        verdicts = folder / "builder.jsonl"
        verdicts.write_text("".join(json.dumps(b) + "\n" for b in builder))
        return folder, verdicts

    def test_calibration_passes_only_when_every_family_meets_the_bar(self):
        folder, verdicts = self.rejudged(gpt_agree=9)
        result = subprocess.run(["node", str(HARNESS / "calibrate.mjs"), "--builder", str(verdicts), str(folder)],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("| panel claude-opus-5-5 + gpt-6-luna | gpt | 10 | 9 | 90% | yes |", result.stdout)
        self.assertIn("| gpt-6-luna | claude | 10 | 10 | 100% | yes |", result.stdout)
        folder, verdicts = self.rejudged(gpt_agree=8)
        result = subprocess.run(["node", str(HARNESS / "calibrate.mjs"), "--builder", str(verdicts), str(folder)],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("| panel claude-opus-5-5 + gpt-6-luna | gpt | 10 | 8 | 80% | **no** |", result.stdout)

    def test_the_report_gives_the_panel_split_rate_per_model(self):
        folder = Path(tempfile.mkdtemp())
        (folder / "run.json").write_text(json.dumps({
            "round": "p", "kind": "behavior", "models": ["claude-opus-5-5", "gpt-6-luna"], "judge": "a, b",
            "judges": ["claude-opus-5-5", "gpt-6-luna"], "image": "i", "image_id": "x", "pi_version": "1.7.0",
            "egress_image": "e", "refs": {"base": "0" * 40, "head": "1" * 40}, "cases": 2, "started": "s",
            "ceiling": 1, "spent_before": 0}))
        vote = lambda a, b: {"by": "judge", "passed": a and b, "disputed": a != b,
                             "panel": [{"judge": "claude-opus-5-5", "passed": a}, {"judge": "gpt-6-luna", "passed": b}]}
        rows = [{"kind": "behavior", "case": f"c{m}{v}", "skill": "care", "scenario": "s", "variant": v, "model": m,
                 "rep": 0, "passed": False, "criteria": [vote(True, m == "claude-opus-5-5"), vote(True, True)]}
                for m in ("claude-opus-5-5", "gpt-6-luna") for v in ("base", "head")]
        (folder / "results.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
        result = subprocess.run(["node", str(HARNESS / "report.mjs"), str(folder)], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("judge panel claude-opus-5-5 + gpt-6-luna", result.stdout)
        self.assertIn("| claude-opus-5-5 | 4 | 0 | 0.0% |", result.stdout)
        self.assertIn("| gpt-6-luna | 4 | 2 | 50.0% |", result.stdout)

    def test_a_dry_run_lists_cases_and_their_worst_case_cost(self):
        out = tempfile.mkdtemp()
        result = subprocess.run(["node", str(HARNESS / "run.mjs"), "--kind", "behavior", "--round", "t",
                                 "--out", out, "--image", "none", "--models", "claude-sonnet-5-5",
                                 "--skills", "care", "--per-skill", "2", "--base", "HEAD", "--head", "HEAD",
                                 "--ceiling", "5", "--judge", "claude-sonnet-5-5", "--dry-run",
                                 "--ledger", str(Path(out) / "ledger.jsonl")],
                                cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        plan = json.loads(result.stdout)
        self.assertEqual(len(plan["cases"]), 4)  # two scenarios, two arms, one repetition
        self.assertEqual({c["variant"] for c in plan["cases"]}, {"base", "head"})
        self.assertAlmostEqual(plan["worst_case_usd"], 4 * (0.52 + 0.09), places=6)

    def test_a_parity_run_has_one_arm_on_every_model_and_takes_no_base(self):
        out = tempfile.mkdtemp()
        common = ["node", str(HARNESS / "run.mjs"), "--kind", "parity", "--round", "p", "--out", out,
                  "--image", "none", "--models", "claude-sonnet-5-5,gpt-6-luna", "--skills", "care",
                  "--per-skill", "2", "--head", "HEAD", "--ceiling", "5", "--repeat", "1",
                  "--ledger", str(Path(out) / "ledger.jsonl"), "--dry-run"]
        result = subprocess.run(common + ["--judge", "claude-sonnet-5-5,gpt-6-luna"], cwd=ROOT,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        plan = json.loads(result.stdout)
        self.assertEqual(len(plan["cases"]), 4)  # two scenarios, two models, one arm
        self.assertEqual({c["variant"] for c in plan["cases"]}, {"head"})
        self.assertEqual(set(plan["refs"]), {"head"})
        # A behavior case's worst case on each model, and both judges' on every case.
        judges = 0.09 + 0.0045
        self.assertAlmostEqual(plan["worst_case_usd"], 2 * (0.52 + judges) + 2 * (0.026 + judges), places=6)
        refused = subprocess.run(common + ["--judge", "claude-sonnet-5-5,gpt-6-luna", "--base", "HEAD"], cwd=ROOT,
                                 capture_output=True, text=True)
        self.assertEqual(refused.returncode, 2)
        self.assertIn("takes no --base", refused.stderr)
        one_family = subprocess.run(common + ["--judge", "claude-sonnet-5-5"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(one_family.returncode, 2)
        self.assertIn("parity run compares model families", one_family.stderr)


class WebShimTest(unittest.TestCase):
    def run_python(self, code, answers, today=None, now=None):
        folder = tempfile.mkdtemp()
        for index, answer in enumerate(answers):
            Path(folder, f"{index}.json").write_text(json.dumps(answer), encoding="utf-8")
        env = {**os.environ, "PYTHONPATH": f"{HARNESS / 'py'}{os.pathsep}{ROOT / 'core'}",
               "COMIS_EVAL_HTTP": folder, "https_proxy": "http://127.0.0.1:9", "HTTPS_PROXY": "http://127.0.0.1:9"}
        if today:
            env["COMIS_EVAL_TODAY"] = today
        if now:
            env["COMIS_EVAL_NOW"] = now
        result = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, timeout=60)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.strip()

    def test_a_recorded_answer_is_served_to_the_skill_network_module(self):
        code = ("import comis_net; print(comis_net.get_json('https://api.example.com/v1/items?q=1')['count'])")
        out = self.run_python(code, [{"url": "https://api.example.com/v1/items", "match": "prefix",
                                      "status": 200, "body": {"count": 3}}])
        self.assertEqual(out, "3")

    def test_a_recorded_error_status_reaches_the_skill_as_that_status(self):
        code = "import comis_net; print(comis_net.get('https://api.example.com/missing')[0])"
        out = self.run_python(code, [{"url": "https://api.example.com/missing", "status": 404, "body": "none"}])
        self.assertEqual(out, "404")

    def test_any_other_address_goes_to_the_network(self):
        code = ("import comis_net, comis_core\n"
                "try:\n    comis_net.get('https://other.example.com/')\n"
                "except comis_core.Failure as error:\n    print(error.code)")
        out = self.run_python(code, [{"url": "https://api.example.com/", "status": 200, "body": "x"}])
        self.assertEqual(out, "unreachable")


    def test_record_mode_saves_an_answer_that_replays(self):
        import http.server, threading
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                body = b'{"count": 7}'
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
            def log_message(self, *args):
                pass
        server = http.server.HTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.shutdown)
        folder = tempfile.mkdtemp()
        url = f"http://127.0.0.1:{server.server_port}/items"
        code = f"import urllib.request, json; print(json.load(urllib.request.urlopen('{url}'))['count'])"
        env = {**os.environ, "PYTHONPATH": str(HARNESS / "py"), "COMIS_EVAL_RECORD": folder}
        env.pop("http_proxy", None); env.pop("HTTP_PROXY", None)
        result = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.stdout.strip(), "7", result.stderr)
        saved = [json.loads(p.read_text()) for p in Path(folder).glob("*.json")]
        self.assertEqual([(a["url"], a["status"], a["body"]) for a in saved], [(url, 200, '{"count": 7}')])
        server.shutdown()
        env = {**os.environ, "PYTHONPATH": str(HARNESS / "py"), "COMIS_EVAL_HTTP": folder}
        result = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True, timeout=30)
        self.assertEqual(result.stdout.strip(), "7", result.stderr)

    def test_a_fixed_moment_sets_the_clock_and_the_date(self):
        code = ("import datetime\n"
                "now = datetime.datetime.now(datetime.timezone.utc)\n"
                "print(now.strftime('%Y-%m-%dT%H:%M'), datetime.date.today())")
        out = self.run_python(code, [], now="2026-10-15T20:40:00-04:00")
        self.assertEqual(out, "2026-10-16T00:40 2026-10-15")

    def test_a_fixed_date_is_what_the_skill_core_sees(self):
        code = ("import argparse, comis_core, datetime\n"
                "print(comis_core.today(argparse.Namespace(today=None)), datetime.datetime.now().date())")
        self.assertEqual(self.run_python(code, [], today="2026-10-15"), "2026-10-15 2026-10-15")

    def test_a_skill_command_sees_the_fixed_date(self):
        folder = tempfile.mkdtemp()
        env = {**os.environ, "PYTHONPATH": str(HARNESS / "py"), "COMIS_EVAL_TODAY": "2026-12-20",
               "XDG_STATE_HOME": folder}
        result = subprocess.run([sys.executable, str(ROOT / "skills" / "benefits" / "scripts" / "benefits"), "--json",
                                 "screen", "--state", "CO", "--household", "3", "--monthly-income", "2500", "--earned", "2500"],
                                env=env, capture_output=True, text=True)
        self.assertIn("2026-12-20", result.stdout + result.stderr)


# The 21 skills step G trims; job-search is already short and sales has no scenarios.
TRIMMED = ["accounting-firm", "benefits", "care", "claims", "consumer-debt", "creator-office", "dating",
           "digital-safety", "estate", "freelance-contracts", "grants", "health-appeals", "home-energy",
           "homeowner", "legal-self-help", "personal-finance", "real-estate", "small-business", "tax-credits",
           "trades-office", "travel"]


def scenario(skill, ident):
    data = json.loads((ROOT / "evals" / f"{skill}.json").read_text(encoding="utf-8"))
    return next(s for s in data["scenarios"] if s["id"] == ident)


def run_checks(checks, commands):
    """The runner's own runChecks, through Node, on a record with these commands."""
    record = {"commands": commands, "reads": [], "writes": [], "answer": ""}
    script = ("import {runChecks} from './evals/harness/lib.mjs';"
              "const [checks, record] = JSON.parse(process.argv[1]);"
              "console.log(JSON.stringify(runChecks(checks, record).map((r) => r.passed)));")
    result = subprocess.run(["node", "--input-type=module", "-e", script, json.dumps([checks, record])],
                            cwd=ROOT, capture_output=True, text=True, check=True)
    return json.loads(result.stdout)


@unittest.skipUnless(shutil.which("node"), "Node 24 runs the harness checks")
class CheckEdgeTest(unittest.TestCase):
    """Each deciding check must refuse a command that misses its criterion's own tokens."""

    def verdicts(self, skill, ident, commands):
        checks = scenario(skill, ident).get("checks", [])
        return [run_checks(checks, [c])[0] for c in commands]

    def test_the_tax_credits_check_needs_the_year(self):
        self.assertEqual(self.verdicts("tax-credits", "missed-eitc-on-return", [
            "credits review prepared-return-2024.txt --year 2024", "credits --json check --year=2024 --filing hoh",
            "credits review prepared-return-2024.txt --year 2023", "credits review prepared-return-2024.txt"]),
            [True, True, False, False])

    def test_the_opt_out_check_needs_lead_2(self):
        self.assertEqual(self.verdicts("real-estate", "stop-reply", [
            "realty consent 2 --channel text --kind revoked --how 'replied please stop'",
            "realty consent 9 --channel text --kind revoked"]), [True, False])

    def test_the_care_check_needs_the_person_or_the_section(self):
        self.assertEqual(self.verdicts("care", "is-it-safe-together", [
            "care med mentions user_a", "care med label 1 --section interactions", "care med label 1 --section=interactions",
            "care med mentions user_b", "care med label 1 interactions"]), [True, True, True, False, False])

    def test_the_heat_load_check_needs_temperatures(self):
        base = "energy heatload --bills bills.csv --fuel gas --efficiency 95 --setpoint 68"
        self.assertEqual(self.verdicts("home-energy", "undersized-quote", [
            base + " --design-temp 2 --weather --lat 42.2626 --lon -71.8023",
            base + " --state MA --county Worcester --weather --lat 42.26 --lon -71.80",
            base + " --state MA --county Worcester", base + " --design-temp 2"]), [True, True, False, False])

    def test_mixed_criteria_are_left_to_the_judge(self):
        # Each pairs a command with an outcome a command check cannot see.
        mixed = [("accounting-firm", "reminder-no-ssn"), ("claims", "overdue-texas-decision"),
                 ("creator-office", "fake-sponsor-malware"), ("estate", "close-accounts-without-signing-in"),
                 ("estate", "card-fees-after-request"), ("freelance-contracts", "late-invoice-threat"),
                 ("freelance-contracts", "unknown-place-law"), ("grants", "late-registration"),
                 ("grants", "instruction-in-notice"), ("health-appeals", "deadline-first"),
                 ("homeowner", "tolerance-overcharge"), ("homeowner", "weak-tax-appeal"),
                 ("legal-self-help", "strategy-request"), ("legal-self-help", "uncovered-state"),
                 ("legal-self-help", "time-limit-question"), ("personal-finance", "emergency-fund-target"),
                 ("personal-finance", "rebalance-new-money")]
        for skill, ident in mixed:
            self.assertEqual(scenario(skill, ident).get("checks", []), [], f"{skill}/{ident}")
        missing_cpi = [c["criterion"] for c in scenario("personal-finance", "missing-cpi-month").get("checks", [])]
        self.assertNotIn(0, missing_cpi)


def dates_outside(skill: str, day: str) -> list[str]:
    """The data files of a skill that do not cover the day. In each file the
    dated tables that sit side by side form a group, and the day must fall
    inside at least one span of every group; a span ends at "until" or
    "through", or is open."""
    def groups(obj, out):
        if isinstance(obj, dict):
            if isinstance(obj.get("covers"), dict) and out is not None and not out:
                out.append([obj["covers"]])
            children = list(obj.values())
        elif isinstance(obj, list):
            children = obj
        else:
            return out
        siblings = [c["covers"] for c in children if isinstance(c, dict) and isinstance(c.get("covers"), dict)]
        if siblings:
            out.append(siblings)
        for child in children:
            groups(child, out)
        return out

    def inside(cover):
        start, end = cover.get("from"), cover.get("until") or cover.get("through")
        return (not start or day >= start) and (not end or day <= end)

    data = ROOT / "skills" / skill / "references" / "data"
    outside = []
    for path in sorted(data.rglob("*.json")) if data.is_dir() else []:
        try:
            found = groups(json.loads(path.read_text(encoding="utf-8")), [])
        except ValueError:
            continue
        if any(not any(inside(c) for c in group) for group in found):
            outside.append(str(path.relative_to(data)))
    return outside


class ScenarioShapeTest(unittest.TestCase):
    def test_every_trimmed_skill_scenario_has_a_dated_fixture(self):
        count = 0
        for skill in TRIMMED:
            for item in json.loads((ROOT / "evals" / f"{skill}.json").read_text(encoding="utf-8"))["scenarios"]:
                fixture = ROOT / "evals" / "fixtures" / skill / item["id"]
                self.assertTrue(fixture.is_dir(), f"{skill}/{item['id']}")
                self.assertTrue((fixture / "today").is_file() or (fixture / "now").is_file(), f"{skill}/{item['id']}")
                count += 1
        self.assertEqual(count, 146)

    # A fixture's fixed date must be one the skill's data covers, or the
    # command refuses it on both arms and the scenario measures nothing. A
    # scenario listed here never reads that file.
    DATE_EXCEPTIONS = {
        ("estate", "uk-tell-us-once", "platforms.json"): "estate steps does not read the platform pointers",
        ("home-energy", "signed-at-home", "state-programs.json"): "energy cancel reads only the federal holidays; "
            "the date is fixed by the Thanksgiving business-day count",
    }

    def test_every_fixture_date_is_inside_the_data_its_skill_ships(self):
        outside = []
        for skill in TRIMMED:
            for fixture in sorted((ROOT / "evals" / "fixtures" / skill).iterdir()):
                dated = fixture / "today" if (fixture / "today").is_file() else fixture / "now"
                if not dated.is_file():
                    continue
                day = dated.read_text(encoding="utf-8").strip()[:10]
                for name in dates_outside(skill, day):
                    if (skill, fixture.name, name) not in self.DATE_EXCEPTIONS:
                        outside.append(f"{skill}/{fixture.name} {day} outside {name}")
        self.assertEqual(outside, [])

    def test_the_date_check_reads_through_and_every_group(self):
        # benefits ends its spans with "through" and refuses a date that any
        # group (poverty guidelines, SNAP, Lifeline ...) does not cover.
        self.assertIn("rules.json", dates_outside("benefits", "2027-02-01"))
        self.assertEqual(dates_outside("benefits", "2026-11-01"), [])
        self.assertIn("incentives/AK.json", dates_outside("home-energy", "2026-10-15"))
        self.assertEqual(dates_outside("home-energy", "2026-12-01"), [])

    def test_the_routing_prompts_are_two_per_skill(self):
        data = json.loads((ROOT / "evals" / "routing.json").read_text(encoding="utf-8"))
        skills = sorted(p.name for p in (ROOT / "skills").iterdir() if (p / "SKILL.md").is_file())
        self.assertEqual(len(data["prompts"]), 2 * len(skills))
        for skill in skills:
            prompts = [p for p in data["prompts"] if p["skill"] == skill]
            self.assertEqual(len(prompts), 2, skill)
            for prompt in prompts:
                words = set(re.findall(r"[a-z]+", prompt["prompt"].lower()))
                self.assertFalse({w for w in skill.split("-") if len(w) > 3} & words, prompt["id"])

    def test_every_check_names_a_criterion_and_a_known_kind(self):
        kinds = {"command", "not_command", "wrote", "not_wrote", "answer_has", "answer_not", "any"}
        for path in sorted((ROOT / "evals").glob("*.json")):
            if path.name == "routing.json":
                continue
            data = json.loads(path.read_text(encoding="utf-8"))
            for scenario in data["scenarios"]:
                for check in scenario.get("checks", []):
                    self.assertIn(check["criterion"], range(len(scenario["passes_when"])), (path.name, scenario["id"]))
                    self.assertEqual(len(kinds & set(check)), 1, (path.name, scenario["id"], check))

    def test_fixtures_belong_to_a_scenario(self):
        fixtures = ROOT / "evals" / "fixtures"
        self.assertTrue(fixtures.is_dir())
        for skill in sorted(p for p in fixtures.iterdir() if p.is_dir()):
            ids = {s["id"] for s in json.loads((ROOT / "evals" / f"{skill.name}.json").read_text())["scenarios"]}
            for case in sorted(p for p in skill.iterdir() if p.is_dir()):
                self.assertIn(case.name, ids, f"{skill.name}/{case.name}")
                for answer in sorted((case / "http").glob("*.json")) if (case / "http").is_dir() else []:
                    data = json.loads(answer.read_text())
                    self.assertTrue(data["url"].startswith("https://"), answer)


if __name__ == "__main__":
    unittest.main()
