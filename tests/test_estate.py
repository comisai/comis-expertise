"""Tests for the estate skill's command. It reads no network; the store and
every command run for real in a temporary state directory. Expected dates
and figures cite the official source they come from."""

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

SKILL = Path(__file__).resolve().parent.parent / "skills" / "estate"
SCRIPT = SKILL / "scripts" / "estate"
DATA = SKILL / "references" / "data"


def load():
    sys.dont_write_bytecode = True
    loader = importlib.machinery.SourceFileLoader("estate_cli", str(SCRIPT))
    spec = importlib.util.spec_from_loader("estate_cli", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


class EstateTest(unittest.TestCase):
    def setUp(self):
        self.state = tempfile.TemporaryDirectory()
        self.saved = os.environ.get("XDG_STATE_HOME")
        os.environ["XDG_STATE_HOME"] = self.state.name
        self.estate = load()

    def tearDown(self):
        if self.saved is None:
            os.environ.pop("XDG_STATE_HOME", None)
        else:
            os.environ["XDG_STATE_HOME"] = self.saved
        self.state.cleanup()

    def run_cli(self, *argv, day="2026-10-15"):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.estate.main(["--json", "--today", day, *argv])
        return code, json.loads(out.getvalue())

    def text(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.estate.main(list(argv))
        return code, out.getvalue()

    def path(self, name):
        return os.path.join(self.state.name, name)

    def write(self, name, body):
        with open(self.path(name), "w", encoding="utf-8") as handle:
            handle.write(body)
        return self.path(name)

    def by_id(self, rows):
        return {row["id"]: row for row in rows}


class Data(EstateTest):
    def test_every_rule_names_an_https_source_and_files_are_dated(self):
        for name in ("us", "uk", "platforms", "states"):
            data = json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))
            self.assertEqual(data["checked"], "2026-10-15", name)
            self.assertTrue(data["covers"]["from"] and data["covers"]["until"], name)
            ids = [rule["id"] for rule in data["rules"]]
            self.assertEqual(len(ids), len(set(ids)), name)
            for rule in data["rules"]:
                self.assertTrue(rule["source"]["cite"], rule["id"])
                self.assertTrue(rule["source"]["url"].startswith("https://"), rule["id"])
                for clock in (rule.get("clock"), rule.get("second_clock")):
                    if clock:
                        self.assertIn(clock["from"], self.estate.ANCHORS, rule["id"])

    def test_account_snapshot_is_attributed_and_plain_ascii(self):
        raw = (DATA / "accounts.json").read_bytes()
        raw.decode("ascii")  # no hidden Unicode can survive ASCII escaping
        data = json.loads(raw)
        self.assertEqual(data["source"]["license"], "MIT")
        self.assertEqual(len(data["source"]["commit"]), 40)
        self.assertEqual(data["count"], len(data["sites"]))
        self.assertGreater(data["count"], 2000)
        self.assertTrue(all(site["url"] and site["domains"] for site in data["sites"]))


class AfterADeathUS(EstateTest):
    def test_checklist_is_dated_sourced_and_follows_the_conditions(self):
        code, out = self.run_cli("steps", "--country", "us", "--death-date", "2026-10-10")
        self.assertEqual(code, 0)
        steps = self.by_id(out["steps"])
        self.assertIn("us-ssa-report", steps)
        self.assertNotIn("us-va-notify", steps)
        self.assertIn("veteran", out["also_ask_about"])
        self.assertTrue(all(row["source"] for row in out["steps"]))
        # IRS Pub. 559: the final return is due 15 April after the year of death.
        self.assertEqual(steps["us-final-1040"]["due"], "2027-04-15")
        _, out = self.run_cli("steps", "--country", "us", "--death-date", "2026-10-10",
                              "--with", "veteran", "got-benefits")
        steps = self.by_id(out["steps"])
        self.assertIn("us-va-notify", steps)
        self.assertIn("us-ssa-return-payment", steps)

    def test_final_return_dates_come_only_from_the_table(self):
        # Pub. 559 (2025) example: death on 21 March 2025, final return due 15 April 2026.
        _, out = self.run_cli("step", "us-final-1040", "--death-date", "2025-03-21")
        self.assertEqual(out["clock"]["due"], "2026-04-15")
        _, out = self.run_cli("step", "us-final-1040", "--death-date", "2027-02-01")
        self.assertEqual(out["clock"]["due"], "")
        self.assertIn("not in the data", out["clock"]["needs"])

    def test_lump_sum_and_va_burial_clocks(self):
        # SSA POMS RS 00210.001 and 20 CFR 404.392: $255, apply within 2 years of the death.
        # 38 CFR 3.1703: non-service-connected burial allowance within 2 years after burial.
        _, out = self.run_cli("benefits", "--country", "us", "--death-date", "2026-10-10",
                              "--with", "spouse", "veteran")
        benefits = self.by_id(out["benefits"])
        self.assertEqual(benefits["us-ssa-lump-sum"]["due"], "2028-10-10")
        self.assertIn("$255", benefits["us-ssa-lump-sum"]["detail"])
        self.assertEqual(benefits["us-va-burial"]["due"], "")
        self.assertEqual(benefits["us-va-burial"]["due_needs"], "--burial-date")
        _, out = self.run_cli("benefits", "--country", "us", "--death-date", "2026-10-10",
                              "--with", "veteran", "--burial-date", "2026-10-16")
        self.assertEqual(self.by_id(out["benefits"])["us-va-burial"]["due"], "2028-10-16")

    def test_estate_tax_return_follows_the_regulation_and_irs_holidays(self):
        # 26 CFR 20.6075-1: due on the numerically corresponding day of the ninth month, the last
        # day of the month if there is none, moved past a Saturday, Sunday or legal holiday.
        _, out = self.run_cli("step", "us-form-706", "--death-date", "2026-07-31")
        self.assertEqual(out["clock"]["due"], "2027-04-30")
        # Pub. 509: a legal holiday is any District of Columbia legal holiday, including
        # Emancipation Day on 16 April (a Friday in 2027).
        _, out = self.run_cli("step", "us-form-706", "--death-date", "2026-07-16")
        self.assertEqual((out["clock"]["due"], out["clock"]["rolled_from"]), ("2027-04-19", "2027-04-16"))
        # IRS Estate tax page: the filing threshold for deaths in 2026 is $15,000,000.
        self.assertEqual(out["threshold"], "$15,000,000")
        self.assertEqual(self.estate.irs_next_day(date(2026, 4, 16)), date(2026, 4, 17))
        self.assertEqual(self.estate.irs_next_day(date(2028, 4, 17)), date(2028, 4, 18))

    def test_cobra_window_counts_from_the_notice(self):
        # 26 CFR 54.4980B-6 Q&A-1: at least 60 days after the later of loss of coverage or notice.
        _, out = self.run_cli("step", "us-cobra", "--death-date", "2026-10-10", "--notice-date", "2026-10-28")
        self.assertEqual(out["clock"]["due"], "2026-12-27")
        self.assertTrue(out["clock"]["minimum"])

    def test_dates_outside_the_rules_are_refused(self):
        for day in ("2024-12-31", "2028-01-01"):
            code, out = self.run_cli("steps", "--country", "us", "--death-date", day)
            self.assertEqual((code, out["code"]), (1, "unsupported_date"))

    def test_unknown_condition_is_a_usage_error_with_the_choices(self):
        code, out = self.run_cli("steps", "--country", "us", "--death-date", "2026-10-10", "--with", "dragons")
        self.assertEqual((code, out["code"]), (2, "usage"))
        self.assertIn("veteran", out["message"])
        self.assertIn("estate steps", out["usage"])


class AfterADeathUK(EstateTest):
    def test_govuk_clocks(self):
        # GOV.UK: register within 5 days of the medical examiner's confirmation (8 in Scotland);
        # use Tell Us Once within 28 days of the reference number.
        _, out = self.run_cli("steps", "--country", "uk", "--death-date", "2026-09-20",
                              "--confirmation-date", "2026-09-23", "--reference-date", "2026-09-25")
        steps = self.by_id(out["steps"])
        self.assertEqual(steps["uk-register"]["due"], "2026-09-28")
        self.assertEqual(steps["uk-tell-us-once"]["due"], "2026-10-23")
        _, out = self.run_cli("steps", "--country", "uk", "--death-date", "2026-09-20",
                              "--confirmation-date", "2026-09-23", "--scotland")
        self.assertEqual(self.by_id(out["steps"])["uk-register"]["due"], "2026-10-01")

    def test_inheritance_tax_is_due_at_the_end_of_the_sixth_month(self):
        # GOV.UK Pay your Inheritance Tax bill: a death in January means paying by 31 July.
        _, out = self.run_cli("step", "uk-iht-pay", "--death-date", "2026-01-20")
        self.assertEqual(out["clock"]["due"], "2026-07-31")
        _, out = self.run_cli("step", "uk-iht-pay", "--death-date", "2026-08-31")
        self.assertEqual(out["clock"]["due"], "2027-02-28")

    def test_bereavement_support_payment_windows(self):
        # GOV.UK Bereavement Support Payment: 3 months for the full amount, usually 21 months at most.
        _, out = self.run_cli("step", "uk-bereavement-support", "--death-date", "2026-09-20")
        self.assertEqual(out["clock"]["due"], "2026-12-20")
        self.assertEqual(out["second_clock"]["due"], "2028-06-20")


class States(EstateTest):
    def test_court_facts_only_where_bundled(self):
        # California Courts self-help: small estate limit $184,500 for deaths 1 April 2022 to
        # 31 March 2025 and $208,850 from 1 April 2025, after 40 days.
        _, out = self.run_cli("state", "CA", "--death-date", "2025-03-01")
        facts = self.by_id(out["facts"])
        self.assertEqual(facts["ca-small-estate-2022"]["limit"], "$184,500")
        _, out = self.run_cli("state", "ca", "--death-date", "2026-10-10")
        facts = self.by_id(out["facts"])
        self.assertEqual(facts["ca-small-estate-2025"]["limit"], "$208,850")
        self.assertEqual(facts["ca-small-estate-2025"]["earliest"], "2026-11-19")
        # New York Courts: a small estate is personal property under $50,000.
        _, out = self.run_cli("state", "NY")
        self.assertEqual(self.by_id(out["facts"])["ny-small-estate"]["limit"], "$50,000")
        _, out = self.run_cli("state", "TX")
        self.assertEqual(out["facts"], [])
        self.assertIn("No court facts", out["summary"])


class Accounts(EstateTest):
    def test_close_matches_domains_senders_and_names_with_deceased_processes(self):
        _, out = self.run_cli("close", "https://www.google.com/", "user_a@twitter.com", "Netflix", "nothing-here.example")
        matches = {m["name"]: m for m in out["matches"]}
        self.assertIn("support.google.com", matches["Google"]["deceased_process"])
        self.assertIn("help.x.com", matches["X"]["deceased_process"])
        self.assertTrue(matches["Netflix"]["deletion_page"].startswith("https://"))
        self.assertEqual(out["not_found"], ["nothing-here.example"])
        self.assertIn("jdm (MIT)", out["note"])

    def test_password_export_is_refused_unread(self):
        export = self.write("export.csv", "name,url,username,password\nExample,example.com,user_a,Tr0ub4dor&3\n")
        code, out = self.run_cli("close", "--file", export)
        self.assertEqual((code, out["code"]), (1, "password_export"))
        self.assertNotIn("Tr0ub4dor", out["message"])
        senders = self.write("senders.txt", "sender\nnews@example.com\ngoogle.com\n")
        code, out = self.run_cli("close", "--file", senders)
        self.assertEqual(code, 0)
        self.assertEqual(out["not_found"], ["news@example.com"])

    def test_platform_pointers_expire(self):
        _, out = self.run_cli("platforms", "apple")
        self.assertIn("Keychain", out["plan"])
        self.assertEqual(out["after_url"], "https://support.apple.com/en-us/102431")
        code, out = self.run_cli("platforms", day="2027-10-16")
        self.assertEqual((code, out["code"]), (1, "unsupported_date"))


class Secrets(EstateTest):
    def test_secret_like_refuses_credentials_and_accepts_locations(self):
        bad = ["password: hunter2", "PIN 4821", "Tr0ub4dor&3", "P@ssw0rd!x",
               "abandon ability able about above absent absorb abstract absurd abuse access accident",
               "SSN 123-45-6789", "card 4111 1111 1111 1111", "account 123456789012",
               "codes 4821 9930 1177 2045", "sk_live_51HxY2eZvKYlo2C9a8b7c6d5",
               "abandon, ability, able, about, above, absent, absorb, abstract, absurd, abuse, access, accident"]
        for value in bad:
            self.assertTrue(self.estate.secret_like(value), value)
        good = ["1Password, Family vault, entry 'Chase'", "notebook in the home safe, top drawer",
                "Password: in the fireproof safe", "YubiKey5C on the key ring", "iPhone15 passcode is known to user_b",
                "Bitwarden emergency access for user_b", "Equifax, P.O. Box 105139, Atlanta, GA 30348-5139",
                "https://example.com/account/settings", "authenticator app on the phone"]
        for value in good:
            self.assertEqual(self.estate.secret_like(value), "", value)
        self.assertEqual(self.estate.secret_like("+1 555 010 0199", "contact"), "")
        self.assertEqual(self.estate.secret_like("5550100199", "contact"), "")
        self.assertTrue(self.estate.secret_like("5550100199"))  # outside a contact field it is an account number

    def test_plan_add_refuses_a_password_and_saves_nothing(self):
        code, out = self.run_cli("plan", "add", "--service", "Example Bank", "--category", "money",
                                 "--credentials-at", "password: Tr0ub4dor&3")
        self.assertEqual((code, out["code"]), (1, "looks_like_secret"))
        self.assertNotIn("Tr0ub4dor", out["message"])
        _, out = self.run_cli("plan", "list", "--what", "accounts")
        self.assertEqual(out["accounts"], [])


class Plan(EstateTest):
    def test_inventory_gaps_and_executor_brief(self):
        self.run_cli("plan", "add", "--service", "Gmail", "--url", "gmail.com", "--category", "keys",
                     "--credentials-at", "1Password, Private vault", "--second-factor", "authenticator app")
        code, out = self.run_cli("plan", "add", "--service", "Example Power", "--category", "subscriptions",
                                 "--credentials-at", "1Password, Family vault", "--wish", "transfer", "--essential")
        self.assertEqual(code, 0)
        self.run_cli("plan", "person", "--name", "user_b", "--role", "executor", "--contact", "+1 555 010 0199")
        self.run_cli("plan", "doc", "--kind", "will", "--location", "Example Law, vault")
        _, out = self.run_cli("plan", "gaps")
        items = " ".join(g["item"] for g in out["gaps"])
        self.assertIn("Gmail: no wish recorded", items)
        self.assertIn("Gmail: legacy setting not confirmed", items)
        self.assertIn("user_b (executor) does not know yet", items)
        self.assertIn("power of attorney", items)
        code, out = self.run_cli("plan", "set", "1", "--wish", "download-then-close", "--legacy", "set")
        self.assertEqual(code, 0)
        brief = self.path("brief.md")
        _, out = self.run_cli("plan", "brief", "--out", brief, "--owner", "user_a")
        text = Path(brief).read_text(encoding="utf-8")
        self.assertIn("# Executor brief for user_a", text)
        self.assertIn("| Gmail | keys | 1Password, Private vault | set | download then close |", text)
        self.assertIn("- Example Power", text)  # keep paid
        self.assertEqual(self.estate.secret_like(text), "")


class Letters(EstateTest):
    def test_bureau_letter_uses_equifax_and_never_holds_the_ssn(self):
        out_file = self.path("bureau.txt")
        code, out = self.run_cli("letter", "bureau", "--out", out_file, "--deceased", "user_a",
                                 "--death-date", "2026-10-10", "--sender", "user_b", "--role", "spouse",
                                 "--sender-address", "1 Example Street, Springfield, IL 62701",
                                 "--birth-date", "March 3, 1950")
        self.assertEqual(code, 0)
        self.assertTrue(out["ready"], out)
        text = Path(out_file).read_text(encoding="utf-8")
        # Equifax help article: the deceased-notice address and the documents it asks for.
        self.assertIn("P.O. Box 105139\nAtlanta, GA 30348-5139", text)
        self.assertIn("added by hand on the signed copy", text)
        self.assertNotIn("court documents", text)  # a spouse does not need them

    def test_card_letter_cites_the_estate_rule_and_flags_missing_fields(self):
        out_file = self.path("card.txt")
        code, out = self.run_cli("letter", "card", "--out", out_file, "--deceased", "user_a",
                                 "--death-date", "2026-10-10", "--role", "executor", "--account-last4", "1234",
                                 "--to", "Example Card Services")
        self.assertEqual(code, 0)
        self.assertFalse(out["ready"])
        self.assertEqual(out["missing"], ["your name", "your mailing address"])
        text = Path(out_file).read_text(encoding="utf-8")
        self.assertIn("12 CFR 1026.11(c)", text)
        self.assertIn("within 30 days", text)
        self.assertIn("account ending 1234", text)
        code, out = self.run_cli("letter", "card", "--out", out_file, "--death-date", "2026-10-10",
                                 "--account-last4", "1234567890")
        self.assertEqual((code, out["code"]), (2, "usage"))
        code, out = self.run_cli("letter", "card", "--out", out_file, "--death-date", "2026-10-10", "--country", "uk")
        self.assertEqual((code, out["code"]), (2, "usage"))

    def test_lint_flags_numbers_and_ignores_zip_plus_four(self):
        draft = self.write("draft.txt", "Dear Example Bank,\n\nAccount 123456789012 held $4,500. Please close it!\n")
        _, out = self.run_cli("lint", draft)
        self.assertFalse(out["passed"])
        self.assertTrue(any("account number" in e for e in out["errors"]))
        self.assertIn("exclamation mark", out["warnings"])
        checks = self.estate.check_letter("Equifax Information Services LLC\nAtlanta, GA 30348-5139\n")
        self.assertEqual(checks["errors"], [])


class Tracker(EstateTest):
    def test_case_seed_event_owner_deadline_and_due(self):
        _, out = self.run_cli("track", "new", "--label", "Estate of user_a", "--country", "us",
                              "--death-date", "2026-10-10", "--state", "CA", "--with", "veteran", "spouse")
        case = str(out["case"])
        _, first = self.run_cli("track", "seed", case)
        _, again = self.run_cli("track", "seed", case)
        self.assertGreater(first["added"], 10)
        self.assertEqual(again["added"], 0)
        _, out = self.run_cli("track", "event", case, "--burial-date", "2026-10-16")
        self.assertEqual(out["updated"][0]["due"], "2028-10-16")
        _, out = self.run_cli("track", "add", case, "--task", "Court hearing", "--due", "2026-11-02")
        self.assertIn("no source", out["warning"])
        _, out = self.run_cli("track", "add", case, "--task", "Inventory due", "--due", "2026-12-01",
                              "--source-url", "https://example.com/court/rule")
        self.assertNotIn("warning", out)
        _, out = self.run_cli("track", "due", "--within", "40")
        titles = [row["title"] for row in out["due"]]
        self.assertIn("Court hearing", titles)
        self.assertIn("Small estate affidavit (Probate Code 13100, 13101)", titles)  # earliest, 40 days
        hearing = next(row for row in out["due"] if row["title"] == "Court hearing")
        self.run_cli("track", "done", str(hearing["id"]))
        _, out = self.run_cli("track", "due", "--within", "40")
        self.assertNotIn("Court hearing", [row["title"] for row in out["due"]])
        code, out = self.run_cli("track", "add", case, "--task", "x", "--source-url", "http://example.com")
        self.assertEqual(code, 2)

    def test_text_output_has_help_footer_and_explicit_empty_state(self):
        code, text = self.text("--today", "2026-10-15", "track", "list")
        self.assertEqual(code, 0)
        self.assertIn("cases[0]:", text)
        self.assertIn("help[1]:\n  estate track new", text)


if __name__ == "__main__":
    unittest.main()
