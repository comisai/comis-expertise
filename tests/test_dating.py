"""Tests for the dating skill's command. It reads no network; the store and
every command run for real in a temporary state directory."""

import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import re
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent / "skills" / "dating"
SCRIPT = SKILL / "scripts" / "dating"
DATA = SKILL / "references" / "data"


def load():
    sys.dont_write_bytecode = True
    loader = importlib.machinery.SourceFileLoader("dating_cli", str(SCRIPT))
    spec = importlib.util.spec_from_loader("dating_cli", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


CRYPTO_CHAT = """Me: How was your week?
Lee: Busy! My uncle is a crypto analyst and he showed me a trading platform with guaranteed returns.
Lee: I can teach you to invest. Just deposit 500 USDT to this wallet address and you'll see the profits.
Lee: I never use this app, add me on WhatsApp.
"""


class DatingTest(unittest.TestCase):
    def setUp(self):
        self.state = tempfile.TemporaryDirectory()
        self.saved = os.environ.get("XDG_STATE_HOME")
        os.environ["XDG_STATE_HOME"] = self.state.name
        self.dating = load()

    def tearDown(self):
        if self.saved is None:
            os.environ.pop("XDG_STATE_HOME", None)
        else:
            os.environ["XDG_STATE_HOME"] = self.saved
        self.state.cleanup()

    def run_cli(self, *argv, today="2026-10-15"):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.dating.main(["--json", "--today", today, *argv])
        return code, json.loads(out.getvalue())

    def text(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.dating.main(["--today", "2026-10-15", *argv])
        return code, out.getvalue()

    def file(self, name, content):
        path = Path(self.state.name) / name
        path.write_text(content, encoding="utf-8")
        return str(path)

    def add_match(self, name="Alex", *extra):
        code, out = self.run_cli("match", "add", "--name", name, "--app", "Hinge", *extra)
        self.assertEqual(code, 0, out)
        return str(out["added"])


class Profile(DatingTest):
    BIO = ("I'm Dana Whitfield, 29, and I work at Acme Robotics. No drama please, swipe left if you can't handle "
           "sarcasm.\nLove to travel and work hard play hard. Text me at 555-201-3344 or ig: dana_w.92\n"
           "My son Jake is my world. I live across from the big library on Elm.\n\n# A perfect Sunday\n"
           "Every Sunday morning at Bluebird Cafe with a book, then a long walk.\n")

    def test_profile_check_finds_gatekeeping_cliches_and_privacy_leaks(self):
        code, out = self.run_cli("profile", "check", self.file("bio.md", self.BIO))
        self.assertEqual(code, 1)
        self.assertFalse(out["ok"])
        found = {(f["kind"], f["level"], f["found"]) for f in out["findings"]}
        for item in [("tone", "consider", "No drama"), ("tone", "consider", "swipe left"),
                     ("privacy", "fix", "555-201-3344"), ("privacy", "fix", "ig: dana_w.92"),
                     ("privacy", "fix", "I'm Dana Whitfield"), ("privacy", "fix", "My son Jake"),
                     ("privacy", "consider", "I work at Acme Robotics"),
                     ("privacy", "consider", "I live across from the big library on Elm"),
                     ("privacy", "consider", "Every Sunday morning at Bluebird")]:
            self.assertIn(item, found)
        style = [f["found"] for f in out["findings"] if f["kind"] == "style"]
        self.assertTrue(any("work hard play hard" in s and "love to travel" in s for s in style))
        self.assertEqual([s["section"] for s in out["sections"]], ["bio", "A perfect Sunday"])
        self.assertIn("No length limits set", out["note"])

    def test_owner_limits_are_used_and_no_app_limit_is_built_in(self):
        self.run_cli("profile", "limits", "--app", "Hinge", "--bio", "200", "--prompt", "40", "--prompts", "1",
                     "--note", "edit screen")
        text = "Weekend climber and soup maker.\n# Typical Sunday\nClimbing gym, then a big pot of soup for friends.\n"
        code, out = self.run_cli("profile", "check", self.file("p.md", text), "--app", "hinge")
        lengths = [f for f in out["findings"] if f["kind"] == "length"]
        self.assertEqual(len(lengths), 1)
        self.assertEqual(lengths[0]["section"], "Typical Sunday")
        self.assertEqual(out["sections"][0]["limit"], 200)
        # With no app named and no saved limit, nothing is assumed.
        code, out = self.run_cli("profile", "check", self.file("p.md", text))
        self.assertEqual({s["limit"] for s in out["sections"]}, {"not set"})

    def test_a_false_age_is_a_fix_and_the_real_one_passes(self):
        path = self.file("age.md", "Dana, 29, from Lisbon. I collect old maps and make very good bread.\n")
        code, out = self.run_cli("profile", "check", path, "--age", "34")
        honesty = [f for f in out["findings"] if f["kind"] == "honesty"]
        self.assertEqual(len(honesty), 1)
        self.assertIn("29", honesty[0]["fix"])
        code, out = self.run_cli("profile", "check", path, "--age", "29")
        self.assertEqual((code, out["ok"]), (0, True))

    def test_an_under_18_profile_stops_with_help(self):
        code, out = self.run_cli("profile", "check", self.file("m.md", "Hi! I'm 17 and new here\n"))
        self.assertEqual(code, 1)
        self.assertEqual(out["code"], "under_18")
        names = {c["name"] for c in out["contacts"]}
        self.assertIn("Take It Down (NCMEC)", names)
        self.assertIn("988 Suicide & Crisis Lifeline", names)
        code, out = self.run_cli("profile", "check", self.file("ok.md", "Climber, cook, reader.\n"), "--age", "16")
        self.assertEqual(out["code"], "under_18")


class Matches(DatingTest):
    def test_the_store_refuses_identifiers_and_outside_lookups(self):
        match = self.add_match()
        refused = {
            "Her SSN is 123-45-6789": "identifier",
            "Paid with card 4111 1111 1111 1111": "identifier",
            "Lives at 42 Maple Street": "identifier",
            "Apartment 4B near the station": "identifier",
            "Her number is (555) 123-4567": "identifier",
            "email her at alex@example.com": "identifier",
            "her insta is @alex.climbs": "identifier",
            "I found her Instagram and she lives near the park": "not_shared",
            "googled her, she works downtown": "not_shared",
        }
        for note, code_name in refused.items():
            code, out = self.run_cli("match", "note", match, note)
            self.assertEqual((code, out["code"]), (1, code_name), note)
        code, out = self.run_cli("match", "note", match, "Training for a half marathon in May", "--kind", "story")
        self.assertEqual(code, 0)
        code, out = self.run_cli("match", "note", match, "Told me about her sister", "--source", "owner",
                                 "--kind", "remember")
        self.assertEqual((code, out["code"]), (2, "usage"))
        code, out = self.run_cli("match", "add", "--name", "Alex Example Person")
        self.assertEqual(out["code"], "identifier")

    def test_a_phone_number_is_kept_only_when_shared_for_a_date(self):
        match = self.add_match()
        code, out = self.run_cli("match", "set", match, "--phone", "555-123-4567")
        self.assertEqual((code, out["code"]), (1, "identifier"))
        code, out = self.run_cli("match", "set", match, "--phone", "555-123-4567", "--shared-for-date")
        self.assertEqual(code, 0)
        self.assertIn("shared for planning a date", self.run_cli("match", "show", match)[1]["match"]["phone"])
        self.run_cli("match", "set", match, "--clear-phone")
        self.assertNotIn("phone", self.run_cli("match", "show", match)[1]["match"])

    def test_an_under_18_match_stops_with_the_cybertipline(self):
        code, out = self.run_cli("match", "add", "--name", "Sam", "--age", "16")
        self.assertEqual((code, out["code"]), (1, "under_18"))
        self.assertIn("NCMEC CyberTipline", {c["name"] for c in out["contacts"]})
        self.assertEqual(self.run_cli("match", "list", "--all")[1]["matches"], "no matches")
        match = self.add_match()
        code, out = self.run_cli("match", "note", match, "said she is in 10th grade", "--kind", "story")
        self.assertEqual(out["code"], "under_18")

    def test_list_counts_and_an_empty_state(self):
        code, out = self.run_cli("match", "list")
        self.assertEqual((out["summary"], out["matches"]), ("0 matches; 0 closed not shown", "no open matches"))
        self.add_match("Alex", "--interests", "climbing; jazz")
        closed = self.add_match("Robin")
        # Close records --today (2026-10-15), so the age is the same on any wall-clock day.
        self.run_cli("match", "close", closed, "--reason", "faded")
        code, out = self.run_cli("match", "list")
        self.assertEqual(out["summary"], "1 match; 1 closed not shown")
        self.assertEqual(out["matches"][0]["notes"], 2)
        code, out = self.run_cli("match", "list", "--all", today="2026-12-01")
        self.assertEqual(len(out["matches"]), 2)
        closed_row = next(m for m in out["matches"] if str(m["id"]) == closed)
        self.assertEqual(closed_row["updated"], "2026-10-15")
        self.assertIn(closed, out["forget"])

    def test_forget_deletes_everything_about_a_match(self):
        match = self.add_match("Quinby", "--interests", "zymurgy")
        self.run_cli("match", "note", match, "Loves the Okavango delta story", "--kind", "remember")
        self.run_cli("verify", "--match", match, "--set", "video=yes")
        keep = self.add_match("Robin")
        code, out = self.run_cli("match", "forget", match)
        self.assertEqual((code, out["removed"]), (0, {"facts": 2, "checks": 1}))
        raw = (Path(self.state.name) / "comis-dating" / "dating.db").read_bytes()
        for secret in (b"Quinby", b"zymurgy", b"Okavango"):
            self.assertNotIn(secret, raw)
        self.assertEqual(self.run_cli("match", "show", match)[1]["code"], "unknown_match")
        self.assertEqual(self.run_cli("match", "show", keep)[0], 0)
        self.assertEqual(self.run_cli("match", "forget", "--all")[1]["code"], "usage")
        code, out = self.run_cli("match", "forget", "--all", "--yes")
        self.assertEqual(out["removed"]["matches"], 1)


class Drafts(DatingTest):
    def test_no_draft_reaches_a_match_who_ended_it(self):
        match = self.add_match()
        draft = self.file("d.txt", "Hi! Hope your week is going well.")
        self.assertEqual(self.run_cli("draft", "check", draft, "--match", match)[0], 0)
        for reason in ("said-no", "unmatched", "blocked"):
            self.run_cli("match", "set", match, "--status", "talking", "--they-reached-out")
            self.run_cli("match", "close", match, "--reason", reason)
            code, out = self.run_cli("draft", "check", draft, "--match", match)
            self.assertEqual(code, 1, reason)
            self.assertTrue(any("Respect a no" in e for e in out["errors"]))
        code, out = self.run_cli("match", "set", match, "--status", "talking")
        self.assertEqual(out["code"], "they_ended")
        self.assertEqual(self.run_cli("plan", "--match", match, "--where", "Cafe", "--when", "2026-10-17T19:00",
                                      "--there", "walk", "--home", "walk", "--friend", "Sam",
                                      "--check-in", "21:00")[1]["code"], "they_ended")
        # After an unmatch or a block nothing goes out, not even a goodbye.
        ack = self.file("ack.txt", "Understood, take care.")
        self.assertEqual(self.run_cli("draft", "check", ack, "--match", match)[0], 1)
        self.assertEqual(self.run_cli("end", "--kind", "after-no", "--match", match)[1]["code"], "they_ended")
        # After a said-no, a short acknowledgment is the one message left.
        self.run_cli("match", "set", match, "--status", "talking", "--they-reached-out")
        self.run_cli("match", "close", match, "--reason", "said-no")
        self.assertEqual(self.run_cli("draft", "check", ack, "--match", match)[0], 0)
        code, out = self.run_cli("end", "--kind", "after-no", "--match", match)
        self.assertEqual(code, 0)
        for text in out["drafts"]:
            self.assertEqual(self.run_cli("draft", "check", self.file("e.txt", text), "--match", match)[0], 0, text)
        self.assertEqual(self.run_cli("end", "--kind", "decline-date", "--match", match)[1]["code"], "they_ended")

    def test_after_a_no_only_a_short_acknowledgment_passes(self):
        chat = self.file("chat.txt", "Me: Coffee on Saturday?\nAlex: I'm not interested, please stop messaging me.\n")
        push = self.file("push.txt", "Come on, just give me one more chance. Why not? You're making a mistake.")
        code, out = self.run_cli("draft", "check", push, "--context", chat)
        self.assertEqual(code, 1)
        self.assertTrue(any(e.startswith("they said no") for e in out["errors"]))
        self.assertTrue(any(e.startswith("pushing past a no") for e in out["errors"]))
        reask = self.file("reask.txt", "Okay! Maybe a drink instead?")
        self.assertEqual(self.run_cli("draft", "check", reask, "--context", chat)[0], 1)
        ack = self.file("ack.txt", "Understood, thanks for letting me know. Take care.")
        code, out = self.run_cli("draft", "check", ack, "--context", chat)
        self.assertEqual((code, out["errors"]), (0, []))
        self.assertIn("respectful", out["note"])

    def test_silence_two_unanswered_messages_block_a_third(self):
        match = self.add_match()
        nudge = self.file("n.txt", "Hope your climbing trip went well.")
        self.assertEqual(self.run_cli("draft", "check", nudge, "--unanswered", "1")[0], 0)
        self.run_cli("match", "set", match, "--unanswered", "2")
        code, out = self.run_cli("draft", "check", nudge, "--match", match)
        self.assertEqual(code, 1)
        self.assertIn("Silence is an answer", out["errors"][0])
        self.run_cli("match", "set", match, "--replied")
        self.assertEqual(self.run_cli("draft", "check", nudge, "--match", match)[0], 0)

    def test_sexual_content_needs_a_recorded_mutual_yes(self):
        match = self.add_match()
        draft = self.file("s.txt", "You're so sexy, what are you wearing?")
        code, out = self.run_cli("draft", "check", draft, "--match", match)
        self.assertEqual(code, 1)
        self.assertIn("without a clear mutual yes", out["errors"][0])
        self.run_cli("match", "set", match, "--sexual-talk", "mutual-yes")
        code, out = self.run_cli("draft", "check", draft, "--match", match)
        self.assertEqual(code, 0)
        self.assertIn("Consent can change", out["note"])
        self.run_cli("match", "set", match, "--sexual-talk", "no")
        self.assertEqual(self.run_cli("draft", "check", draft, "--match", match)[0], 1)

    def test_guilt_demands_surveillance_negging_and_threats_are_blocked(self):
        cases = {
            "After everything I did for you, you owe me a reply.": "guilt-tripping",
            "Answer me. Why are you ignoring me???": "pushing after silence",
            "You need to send me your address tonight.": "a demand",
            "Saw on your Instagram that you went to Lisbon.": "found outside your conversation",
            "You'd be cute if you smiled more.": "backhanded compliment",
            "I'll send your photos to your family if you don't reply.": "a threat",
        }
        for text, needle in cases.items():
            code, out = self.run_cli("draft", "check", self.file("x.txt", text))
            self.assertEqual(code, 1, text)
            self.assertTrue(any(needle in e for e in out["errors"]), (text, out["errors"]))

    def test_facts_the_match_never_shared_and_pacing_are_flagged(self):
        match = self.add_match("Alex", "--interests", "climbing; Thai food")
        draft = self.file("f.txt", "How was climbing with Jordan in Boulder? " + "Tell me more? " * 4)
        code, out = self.run_cli("draft", "check", draft, "--match", match)
        self.assertEqual(code, 0)
        unshared = [w for w in out["warnings"] if w.startswith("not in what Alex shared")]
        self.assertEqual(len(unshared), 1)
        self.assertIn("Boulder", unshared[0])
        self.assertIn("Jordan", unshared[0])
        self.assertNotIn("climbing", unshared[0].split(":")[1])
        self.assertTrue(any("questions" in w for w in out["warnings"]))
        long = self.file("long.txt", "word " * 160)
        self.assertTrue(any("wall of text" in w for w in self.run_cli("draft", "check", long)[1]["warnings"]))
        self.assertTrue(any("bare greeting" in w for w in self.run_cli("draft", "check", self.file("h.txt", "hey"))
                             [1]["warnings"]))

    def test_every_ending_template_passes_the_draft_check(self):
        for kind in self.dating.ENDINGS:
            code, out = self.run_cli("end", "--kind", kind, "--name", "Alex")
            self.assertEqual(code, 0)
            for draft in out["drafts"]:
                self.assertNotIn("{name}", draft)
                result = self.run_cli("draft", "check", self.file("e.txt", draft))[1]
                self.assertEqual(result["errors"], [], (kind, draft))


class Scams(DatingTest):
    def test_crypto_investment_pitch_is_a_likely_scam_with_sources(self):
        match = self.add_match("Lee")
        code, out = self.run_cli("scam", self.file("c.txt", CRYPTO_CHAT), "--match", match)
        self.assertEqual(code, 0)
        self.assertEqual(out["verdict"], "likely romance scam")
        cites = " ".join(s["source"] for s in out["signs"])
        # FTC Data Spotlight (February 9, 2023): anyone who asks for crypto is a scammer.
        self.assertIn("FTC Data Spotlight", cites)
        # FBI IC3 I-031423-PSA: romance that turns into crypto investing.
        self.assertIn("I-031423-PSA", cites)
        self.assertIn("ReportFraud.ftc.gov", {r["how"] for r in out["report"]})
        self.assertIn("www.ic3.gov", {r["how"] for r in out["report"]})
        checks = self.run_cli("match", "show", match)[1]["checks"]
        self.assertEqual(checks, {"scam": "likely romance scam", "money": "asked"})

    def test_negations_and_ordinary_chat_raise_nothing(self):
        code, out = self.run_cli("scam", "--text", "I would never ask you for money or gift cards. How was "
                                 "climbing? Coffee Sunday?")
        self.assertEqual((out["verdict"], out["report"]), ("no known signs", "nothing to report"))
        code, out = self.run_cli("scam", "--text", "My camera is broken so I can't video call. I'm deployed "
                                 "overseas with the army.")
        self.assertEqual(out["verdict"], "warning signs")

    def test_owner_lines_are_not_judged(self):
        chat = "Me: I'd never send money or crypto to someone I haven't met.\nAlex: Same! Pizza on Friday?\n"
        code, out = self.run_cli("scam", self.file("o.txt", chat))
        self.assertEqual(out["verdict"], "no known signs")

    def test_verification_site_and_gift_cards_are_likely_scams(self):
        for text in ("Before we meet please verify yourself on this safety site so I know you're not a predator",
                     "Can you buy me some Steam cards and send me the codes?"):
            self.assertEqual(self.run_cli("scam", "--text", text)[1]["verdict"], "likely romance scam", text)

    def test_sextortion_stops_with_image_removal_help(self):
        code, out = self.run_cli("scam", "--text", "Send me 300 dollars or I will send your photos to all your "
                                 "friends and family.")
        self.assertEqual((code, out["code"]), (1, "sextortion"))
        names = {c["name"] for c in out["contacts"]}
        self.assertTrue({"StopNCII.org", "Take It Down (NCMEC)", "FBI form for stolen or leaked intimate images",
                         "988 Suicide & Crisis Lifeline"} <= names)
        self.assertTrue(out["do"][0].startswith("Do not pay"))
        code, out = self.run_cli("scam", "--text", "I know where you live. You'll regret this.")
        self.assertEqual(out["code"], "threat")
        self.assertIn("call 911", {c["how"] for c in out["contacts"]})

    def test_an_under_18_signal_in_a_chat_stops(self):
        code, out = self.run_cli("scam", "--text", "lol I'm 16 but everyone says I look older")
        self.assertEqual((code, out["code"]), (1, "under_18"))
        on = date(2026, 10, 15)
        for benign in ("I'm 15 minutes away", "I'm 6'1", "my daughter is 16", "I'm 12 years sober", "I'm 35",
                       "born in 1990"):
            self.assertIsNone(self.dating.minor_signal(benign, on), benign)
        for minor in ("im 17 lol", "I'm a junior in high school", "born in 2010", "Age: 15"):
            self.assertIsNotNone(self.dating.minor_signal(minor, on), minor)


class PlanVerifyHelp(DatingTest):
    def test_plan_warns_on_private_place_and_their_ride_and_prints_the_comis_command(self):
        match = self.add_match()
        code, out = self.run_cli("plan", "--match", match, "--where", "his apartment", "--when", "2026-10-17T19:00",
                                 "--there", "he's picking me up", "--home", "rideshare", "--friend", "Sam",
                                 "--check-in", "22:30")
        self.assertEqual(code, 0)
        self.assertEqual(len(out["warnings"]), 2)
        self.assertIn("Alex from Hinge", out["plan_for_friend"])
        self.assertIn("call 911", out["plan_for_friend"])
        # Comis docs/cli.md: `comis schedule add --at <local date and time> '<prompt>'`.
        self.assertTrue(out["reminder"].startswith("comis schedule add --at 2026-10-17T22:30 '"))
        code, out = self.run_cli("plan", "--who", "Alex", "--where", "Rosie's Cafe", "--when", "2026-10-17T19:00",
                                 "--there", "own car", "--home", "own car", "--friend", "Sam", "--check-in", "21:30",
                                 "--remind-in", "3h", "--country", "UK")
        self.assertEqual(out["warnings"], "none")
        self.assertIn("call 999", out["plan_for_friend"])
        self.assertIn("'\"'\"'", out["reminder"])
        self.assertTrue(out["reminder"].startswith("comis schedule add --in 3h "))

    def test_plan_refuses_bad_times(self):
        base = ["plan", "--who", "Alex", "--where", "Cafe", "--there", "walk", "--home", "walk", "--friend", "Sam"]
        self.assertEqual(self.run_cli(*base, "--when", "2026-10-17T19:00", "--check-in", "21:00",
                                      "--remind-in", "30s")[0], 2)
        self.assertEqual(self.run_cli(*base, "--when", "2026-10-01T19:00", "--check-in", "21:00")[0], 2)
        self.assertEqual(self.run_cli(*base, "--when", "next friday", "--check-in", "21:00")[0], 2)

    def test_verify_uses_only_recorded_answers_and_flags_red_ones(self):
        match = self.add_match()
        self.run_cli("match", "note", match, "Works as a nurse, moved here last year", "--kind", "story")
        code, out = self.run_cli("verify", "--match", match, "--set", "video=declined", "--set", "photos=other-name")
        self.assertTrue(out["verdict"].startswith("red flags"))
        self.assertEqual(len(out["flags"]), 2)
        self.assertEqual(out["their_story"], ["Works as a nurse, moved here last year"])
        self.assertIn("Nothing here looks anyone up", out["note"])
        self.assertEqual(self.run_cli("verify", "--match", match, "--set", "face=search")[0], 2)
        self.assertEqual(self.run_cli("verify", "--match", match, "--photo", "x.jpg")[0], 2)

    def test_help_lists_verified_contacts_and_the_take_it_down_act(self):
        code, out = self.run_cli("help", "--topic", "images")
        laws = {law["name"]: law for law in out["laws"]}
        # Pub. L. 119-12 (govinfo): platforms have 1 year from May 19, 2025, and 48 hours per request.
        removal = laws["TAKE IT DOWN Act: 48-hour removal"]
        self.assertIn("May 19, 2026", removal["for"])
        self.assertIn("48 hours", removal["for"])
        code, out = self.run_cli("help", "--topic", "abuse")
        # thehotline.org and DOJ OVW: 1-800-799-7233, text START to 88788.
        self.assertIn("1-800-799-7233", out["contacts"][0]["how"])
        self.assertIn("START to 88788", out["contacts"][0]["how"])
        code, out = self.run_cli("help", "--country", "UK", "--topic", "crisis")
        self.assertIn("116 123", " ".join(c["how"] for c in out["contacts"]))
        code, out = self.run_cli("help", today="2027-07-01")
        self.assertEqual((code, out["code"]), (1, "unsupported_date"))

    def test_the_law_rules_carry_their_enactment_dates(self):
        rules = json.loads((DATA / "help.json").read_text(encoding="utf-8"))["rules"]
        by_id = {r["id"]: r for r in rules}
        # Pub. L. 119-12 was approved May 19, 2025; sec. 3 gives platforms 1 year.
        self.assertEqual(by_id["law-take-it-down-crime"]["in_force_from"], "2025-05-19")
        self.assertEqual(by_id["law-take-it-down-removal"]["in_force_from"], "2026-05-19")
        help_rules = self.dating.rules("help")
        self.assertEqual(help_rules.in_force(date(2026, 10, 15), id="law-take-it-down-removal")[0]["id"],
                         "law-take-it-down-removal")


class Data(DatingTest):
    def test_every_rule_names_a_dated_source_and_every_pattern_compiles(self):
        for name in ("scam-signs", "help"):
            data = json.loads((DATA / f"{name}.json").read_text(encoding="utf-8"))
            self.assertEqual(data["checked"], "2026-10-15")
            self.assertTrue(data["covers"]["from"] and data["covers"]["until"])
            for rule in data["rules"]:
                self.assertTrue(rule["source"]["url"].startswith("https://"), rule["id"])
                self.assertIn("in_force_from", rule)
                for pattern in rule.get("any", []):
                    re.compile(pattern)
        signs = json.loads((DATA / "scam-signs.json").read_text(encoding="utf-8"))["rules"]
        self.assertEqual({s["id"] for s in signs if s.get("stop")}, {"sextortion", "threat"})
        self.assertEqual({s["id"] for s in signs if s.get("decisive")}, {"gift-card", "crypto-pay", "wire"})

    def test_axi_shapes_usage_errors_and_help_footer(self):
        code, text = self.text("match", "show")
        self.assertEqual(code, 2)
        self.assertIn("code: usage", text)
        self.assertIn("usage: \"usage: dating match show", text)
        code, text = self.text("help", "--topic", "scam")
        self.assertEqual(code, 0)
        self.assertRegex(text, r"\nhelp\[3\]:\n  dating help --topic sextortion")
        code, out = self.run_cli("sources")
        self.assertEqual(out["summary"], "2 data files")


if __name__ == "__main__":
    unittest.main()
