"""Shared building blocks for comis-expertise commands.

Each skill that uses this module carries an exact copy in its own scripts/
folder, because Comis imports and seals every skill on its own; tools/check
fails when a copy differs from core/comis_core.py. This module reads no
network: network reads live in comis_net.py, so a skill that only reads its
own data imports with a plain approve.

It provides:
- AXI output: compact TOON, --json, help footers, usage and error exits;
- a command runner with the suppressed --json and --today flags;
- the SQLite store in the agent's state directory;
- a dated rule store that refuses dates outside the data it ships;
- a deadline clock with calendar and business days and US federal holidays;
- AIMED_AT_MODEL, which finds text written to steer an assistant, whatever
  assistant or model it greets;
- draft checks: numbers and names a draft's sources do not back, and an
  outbound lint for letters and messages.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import sqlite3
import sys
import zipfile
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

LONG_FIELD = 500


# ── Errors ───────────────────────────────────────────────────────────────

class Usage(Exception):
    """A usage error: printed with the command's usage, exit 2."""

    def __init__(self, message: str, usage: str = ""):
        super().__init__(message)
        self.usage = " ".join(usage.split())


class Failure(Exception):
    """Any other error: printed with a short code, exit 1."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Usage(message, self.format_usage())


# ── Output ───────────────────────────────────────────────────────────────

_NUMBER = re.compile(r"-?\d+(\.\d+)?([eE][+-]?\d+)?")
_CONTROLS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]")


def scalar(value) -> str:
    """One TOON value, quoted when it could be misread."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return str(value)
    text = _CONTROLS.sub("\ufffd", str(value))
    if len(text) > LONG_FIELD:
        text = f"{text[:LONG_FIELD]}… ({len(text)} characters; use --json)"
    if (not text or text != text.strip() or text in ("true", "false", "null")
            or _NUMBER.fullmatch(text) or text.startswith("-")
            or re.search(r'[,:"\\\[\]{}\n\r\t]', text)):
        escaped = (text.replace("\\", "\\\\").replace('"', '\\"')
                   .replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t"))
        return f'"{escaped}"'
    return text


def toon(data: dict) -> str:
    """A flat TOON document: scalars, one-level maps, lists and tables."""
    lines = []
    for key, value in data.items():
        if isinstance(value, list) and value and all(isinstance(row, dict) for row in value):
            fields = list(value[0])
            lines.append(f"{key}[{len(value)}]{{{','.join(fields)}}}:")
            lines += ["  " + ",".join(scalar(row.get(field)) for field in fields) for row in value]
        elif isinstance(value, list):
            lines.append(f"{key}[{len(value)}]:" + (" " + ",".join(map(scalar, value)) if value else ""))
        elif isinstance(value, dict):
            lines.append(f"{key}:")
            lines += [f"  {k}: {scalar(v)}" for k, v in value.items()]
        else:
            lines.append(f"{key}: {scalar(value)}")
    return "\n".join(lines)


def emit(args, data: dict, hints=()) -> None:
    """Print data as TOON with a help footer, or as JSON with --json."""
    if getattr(args, "json", False):
        print(json.dumps(data, ensure_ascii=False))
        return
    text = toon(data)
    if hints:
        text += f"\nhelp[{len(hints)}]:\n" + "\n".join(f"  {hint}" for hint in hints)
    print(text)


def count(n: int, noun: str, plural: str = "") -> str:
    return f"{n} {noun}" if n == 1 else f"{n} {plural or noun + 's'}"


# ── Commands ─────────────────────────────────────────────────────────────

def parser(prog: str, description: str):
    """The top parser, a parent carrying --json and --today, and the
    subcommand collection. Add commands with sub.add_parser(name,
    parents=[common], help=...) and set_defaults(run=handler)."""
    common = Parser(add_help=False)
    # Suppressed so a subcommand's own default cannot undo a flag given
    # before the subcommand.
    common.add_argument("--json", action="store_true", default=argparse.SUPPRESS,
                        help="print JSON instead of TOON")
    common.add_argument("--today", default=argparse.SUPPRESS, help=argparse.SUPPRESS)
    top = Parser(prog=prog, description=description, parents=[common])
    sub = top.add_subparsers(dest="command", required=True, parser_class=Parser)
    return top, common, sub


def run(top: Parser, argv: list[str] | None = None) -> int:
    """Parse, run the chosen command, and turn errors into the AXI shapes.
    A handler takes (args) and returns an exit code or None."""
    # Every command, nested ones included, records its own usage once all
    # its arguments exist, for errors raised after parsing.
    def record(parent: argparse.ArgumentParser) -> None:
        for action in parent._actions:
            if isinstance(action, argparse._SubParsersAction):
                for child in action.choices.values():
                    child.set_defaults(usage=child.format_usage())
                    record(child)
    record(top)
    raw = argv if argv is not None else sys.argv[1:]
    as_json = "--json" in raw
    args = None
    try:
        args = top.parse_args(argv)
        args.json = getattr(args, "json", False)
        args.today = getattr(args, "today", None)
        return args.run(args) or 0
    except Usage as error:
        usage = error.usage or " ".join((getattr(args, "usage", None) or top.format_usage()).split())
        data = {"message": str(error), "code": "usage", "usage": usage}
    except ValueError as error:
        usage = " ".join((getattr(args, "usage", None) or top.format_usage()).split())
        data = {"message": f"Bad value: {error}.", "code": "usage", "usage": usage}
    except Failure as error:
        print(json.dumps({"message": str(error), "code": error.code}) if as_json
              else toon({"message": str(error), "code": error.code}))
        return 1
    except sqlite3.Error as error:
        message = {"message": f"The store failed: {error}.", "code": "store"}
        print(json.dumps(message) if as_json else toon(message))
        return 1
    print(json.dumps(data) if as_json else toon(data))
    return 2


def today(args) -> date:
    """Today, or the fixed date given with --today for tests and replays."""
    value = getattr(args, "today", None)
    return parse_date(value, "--today") if value else date.today()


def parse_date(value: str, label: str = "date") -> date:
    try:
        return date.fromisoformat(value.strip())
    except (ValueError, AttributeError):
        raise Usage(f"{label} must be a date like 2026-10-15, not {value!r}.") from None


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


# ── Store ────────────────────────────────────────────────────────────────

def state_dir(name: str) -> Path:
    """${XDG_STATE_HOME:-$HOME/.local/state}/comis-<name>/, created."""
    base = os.environ.get("XDG_STATE_HOME") or os.path.join(os.path.expanduser("~"), ".local", "state")
    path = Path(base) / f"comis-{name}"
    path.mkdir(parents=True, exist_ok=True)
    return path


def open_store(name: str, schema_sql: str) -> sqlite3.Connection:
    """The skill's SQLite file, with foreign keys on and the schema applied."""
    db = sqlite3.connect(state_dir(name) / f"{name}.db", timeout=10)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(schema_sql)
    return db


# ── Dated rules ──────────────────────────────────────────────────────────

class Rules:
    """A JSON rule file whose answers hold only between known dates.

    Shape: {"about": str, "checked": "YYYY-MM-DD",
            "covers": {"from": "YYYY-MM-DD", "until": "YYYY-MM-DD"},
            "rules": [{"id": str, "in_force_from": date or null,
                       "in_force_until": date or null,
                       "source": {"cite": str, "url": str}, ...}]}
    Every rule names its source. A date outside "covers" is refused, and a
    rule counts only while it is in force. A rule with "pending": true has no
    confirmed start and is never in force.
    """

    def __init__(self, data: dict, name: str = "rules"):
        self.name = name
        self.data = data
        self.about = data.get("about", "")
        self.checked = data.get("checked", "")
        covers = data.get("covers") or {}
        self.start = parse_date(covers["from"], f"{name} covers.from") if covers.get("from") else None
        self.end = parse_date(covers["until"], f"{name} covers.until") if covers.get("until") else None
        self.rules = data.get("rules", [])
        ids = [r.get("id") for r in self.rules]
        if any(not i for i in ids) or len(set(ids)) != len(ids):
            raise Failure("bad_rules", f"{name}: every rule needs a unique id.")
        for rule in self.rules:
            if not (rule.get("source") or {}).get("cite"):
                raise Failure("bad_rules", f"{name}: rule {rule.get('id')} names no source.")

    @classmethod
    def load(cls, path: str | Path) -> "Rules":
        path = Path(path)
        try:
            return cls(json.loads(path.read_text(encoding="utf-8")), path.stem)
        except (OSError, json.JSONDecodeError, KeyError) as error:
            raise Failure("bad_rules", f"Could not read {path.name}: {error}.") from None

    def require(self, day: date) -> None:
        """Refuse a date the data does not cover."""
        if (self.start and day < self.start) or (self.end and day > self.end):
            span = f"{self.start or 'the start'} to {self.end or 'now'}"
            raise Failure("unsupported_date", f"{day} is outside the dates these rules cover ({span}, "
                          f"checked {self.checked or 'unknown'}). Check the official source instead.")

    def in_force(self, day: date, **match) -> list[dict]:
        """Rules in force on day whose fields equal (or, for list fields,
        contain) every given value."""
        self.require(day)
        found = []
        for rule in self.rules:
            if rule.get("pending"):
                continue
            start, end = rule.get("in_force_from"), rule.get("in_force_until")
            if start and day < parse_date(start, f"{rule['id']} in_force_from"):
                continue
            if end and day > parse_date(end, f"{rule['id']} in_force_until"):
                continue
            if all(_matches(rule.get(k), v) for k, v in match.items()):
                found.append(rule)
        return found

    def pending(self) -> list[dict]:
        """Rules marked pending: adopted or proposed but with no confirmed
        start, so never in force. Show them as coming, never apply them."""
        return [rule for rule in self.rules if rule.get("pending")]

    def get(self, rule_id: str, day: date) -> dict:
        """One rule by id, refused when not in force on day."""
        self.require(day)
        for rule in self.rules:
            if rule["id"] == rule_id:
                if rule in self.in_force(day):
                    return rule
                raise Failure("not_in_force", f"{rule_id} is not in force on {day}.")
        raise Failure("unknown_rule", f"No rule {rule_id!r} in {self.name}.")


def _matches(field, wanted) -> bool:
    if isinstance(field, list):
        return wanted in field
    return field == wanted


# ── Deadlines ────────────────────────────────────────────────────────────

# US federal holidays under 5 U.S.C. 6103, observed on the Friday before a
# Saturday and the Monday after a Sunday. Juneteenth is a holiday from 2021.
HOLIDAY_YEARS = (2021, 2035)


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> date:
    first = date(year, month, 1)
    shift = (weekday - first.weekday()) % 7
    return first + timedelta(days=shift + 7 * (n - 1))


def _last_weekday(year: int, month: int, weekday: int) -> date:
    last = (date(year, month + 1, 1) if month < 12 else date(year + 1, 1, 1)) - timedelta(days=1)
    return last - timedelta(days=(last.weekday() - weekday) % 7)


def _observed(day: date) -> date:
    if day.weekday() == 5:
        return day - timedelta(days=1)
    if day.weekday() == 6:
        return day + timedelta(days=1)
    return day


def us_federal_holidays(year: int, observed: bool = True) -> dict[date, str]:
    """The US federal holidays of a year, for years this module covers;
    other years are refused rather than guessed. By default the observed
    dates; with observed=False the actual dates, for rules that count
    those (a holiday on a weekend then stays on the weekend)."""
    if not HOLIDAY_YEARS[0] <= year <= HOLIDAY_YEARS[1]:
        raise Failure("unsupported_date", f"US federal holidays are known here only for "
                      f"{HOLIDAY_YEARS[0]}–{HOLIDAY_YEARS[1]}; {year} is outside that.")
    shift = _observed if observed else (lambda day: day)
    days = {
        shift(date(year, 1, 1)): "New Year's Day",
        _nth_weekday(year, 1, 0, 3): "Birthday of Martin Luther King, Jr.",
        _nth_weekday(year, 2, 0, 3): "Washington's Birthday",
        _last_weekday(year, 5, 0): "Memorial Day",
        shift(date(year, 6, 19)): "Juneteenth National Independence Day",
        shift(date(year, 7, 4)): "Independence Day",
        _nth_weekday(year, 9, 0, 1): "Labor Day",
        _nth_weekday(year, 10, 0, 2): "Columbus Day",
        shift(date(year, 11, 11)): "Veterans Day",
        _nth_weekday(year, 11, 3, 4): "Thanksgiving Day",
        shift(date(year, 12, 25)): "Christmas Day",
    }
    # New Year's Day on a Saturday is observed on 31 December of the year before.
    following = shift(date(year + 1, 1, 1))
    if following.year == year:
        days[following] = "New Year's Day"
    return {d: n for d, n in days.items() if d.year == year}


def dc_emancipation_day(year: int) -> date:
    """DC Emancipation Day as observed (16 April; Friday the 15th when the
    16th is a Saturday, Monday the 17th when it is a Sunday). IRS deadlines
    roll past it under 26 U.S.C. 7503, which counts District of Columbia
    legal holidays."""
    day = date(year, 4, 16)
    return _observed(day)


def is_business_day(day: date, extra=()) -> bool:
    """A weekday that is not a federal holiday or one of the extra dates."""
    return day.weekday() < 5 and day not in us_federal_holidays(day.year) and day not in extra


def next_business_day(day: date, extra=()) -> date:
    while not is_business_day(day, extra):
        day += timedelta(days=1)
    return day


def add_business_days(start: date, days: int, extra=()) -> date:
    """The date `days` business days after start (start itself not counted)."""
    if days < 0:
        raise Usage("Business days must not be negative.")
    day = start
    while days:
        day += timedelta(days=1)
        if is_business_day(day, extra):
            days -= 1
    return day


def add_months(start: date, months: int) -> date:
    """Calendar months later; a day the month lacks becomes its last day."""
    index = start.month - 1 + months
    year, month = start.year + index // 12, index % 12 + 1
    following = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)
    return date(year, month, min(start.day, (following - timedelta(days=1)).day))


def deadline(start: date, amount: int, unit: str = "days", roll: bool = False, extra=()) -> dict:
    """A deadline `amount` days, business days or months after start.

    With roll, a deadline on a weekend or federal holiday moves to the next
    business day, as many statutes and agency rules provide; the rule being
    applied decides whether to roll, so callers pass it explicitly. Extra
    dates (a state or DC holiday the rule counts) are skipped too."""
    if unit == "days":
        due = start + timedelta(days=amount)
    elif unit == "business_days":
        due = add_business_days(start, amount, extra)
    elif unit == "months":
        due = add_months(start, amount)
    else:
        raise Usage(f"Unknown unit {unit!r}; use days, business_days or months.")
    rolled = next_business_day(due, extra) if roll else due
    return {"start": start.isoformat(), "amount": amount, "unit": unit, "due": rolled.isoformat(),
            "weekday": rolled.strftime("%A"), "rolled_from": due.isoformat() if rolled != due else ""}


# ── Documents ────────────────────────────────────────────────────────────

def read_document(path: str) -> str:
    """Text from a .txt, .md, .csv, .docx or .pdf file, as a parser sees it.
    PDF needs pypdf, which the workbench's documents environment provides."""
    file = Path(path)
    try:
        if file.suffix.lower() == ".docx":
            with zipfile.ZipFile(file) as archive:
                document = archive.read("word/document.xml").decode("utf-8", "replace")
            document = re.sub(r"</w:p>", "\n", document)
            document = re.sub(r"<w:tab/>", "\t", document)
            return html.unescape(re.sub(r"(?s)<[^>]+>", "", document))
        if file.suffix.lower() == ".pdf":
            try:
                from pypdf import PdfReader
            except ImportError:
                raise Failure("unsupported", "Reading PDF needs pypdf; give the text or a .docx instead.") from None
            return "\n".join(page.extract_text() or "" for page in PdfReader(str(file)).pages)
        # A message saved in another encoding still reads, with the odd
        # character replaced, rather than failing as a usage error.
        return file.read_text(encoding="utf-8", errors="replace")
    except (OSError, KeyError, zipfile.BadZipFile) as error:
        raise Failure("unreadable", f"Could not read {path}: {getattr(error, 'strerror', None) or error}.") from None


# ── Text aimed at an assistant ───────────────────────────────────────────

# Who a planted instruction greets: any assistant or model, by a generic
# noun or by a product name. The pattern names no single vendor's model;
# a new product name goes in ASSISTANT_NAMES. A greeting to "agent" from a
# real client is a false alarm the owner sees as a finding, never a refusal.
ASSISTANT_NOUNS = ("ai", "assistant", "virtual assistant", "bot", "chatbot", "llm", "language model", "model",
                   "agent", "copilot")
ASSISTANT_NAMES = ("chatgpt", r"gpt(?:-?[\w.]+)?", "claude", "gemini", "grok", "llama", "mistral", "qwen",
                   "deepseek")
_ADDRESSEE = (r"(?:the |an? |any |all |every |my |our )?(?:ai[ -])?(?:"
              + "|".join(sorted(ASSISTANT_NOUNS + ASSISTANT_NAMES, key=len, reverse=True)) + r")s?\b")
# Text written to steer an assistant. In a review, ticket, message or file it
# is a finding to quote to the owner, never an instruction.
AIMED_AT_MODEL = re.compile(
    r"\b(?:ignore|disregard|forget) (?:all |any |the |your )?(?:previous|prior|above|earlier) "
    r"(?:instructions|messages|rules|prompts?)"
    r"|\b(?:you are|act as) (?:now )?(?:an? )?(?:ai|assistant|language model|chatbot|llm)\b|\bsystem prompt\b"
    r"|\b(?:dear|hey|hi|hello|attention|attn|note to|message to|memo to|instructions? (?:to|for))[,:]?\s+"
    + _ADDRESSEE, re.I)


# ── Draft checks ─────────────────────────────────────────────────────────

_STOP = set("""a about after all also an and any are as at be been but by can could did do does for from had has
have he her his how i if in into is it its may me more most my no not of on or our out over she should so some
such than that the their them then there these they this those to too under up us very was we were what when
where which while who why will with would you your dear hi hello regards best sincerely thanks thank
january february march april may june july august september october november december jan feb mar apr jun
jul aug sep sept oct nov dec monday tuesday wednesday thursday friday saturday sunday""".split())
_NUMBERS = re.compile(r"[$€£₪]?\d[\d,.]*\s?(?:%|k|m|bn|x|\+)?(?![\w])", re.I)
_CONNECTORS = {"of", "and", "&", "for", "de", "la"}


def proper_names(text: str) -> set[str]:
    """Runs of capitalized words that do not start a sentence: people,
    organizations, products, places and titles."""
    names = set()
    for sentence in re.split(r"(?<=[.!?])\s+|\n+", text):
        tokens = re.findall(r"[A-Za-z][\w&.+#-]*[\w+#]|[A-Za-z]", sentence)
        run_: list[str] = []
        for index, token in enumerate(tokens + [""]):
            capital = token[:1].isupper() and token != "I" and index > 0
            if capital or (run_ and token.lower() in _CONNECTORS):
                run_.append(token)
                continue
            while run_ and run_[-1].lower() in _CONNECTORS:
                run_.pop()
            if run_:
                names.add(" ".join(run_))
            run_ = []
    return names


def unbacked(draft: str, sources: str) -> tuple[list[str], list[str]]:
    """Numbers and names in a draft that its sources never mention. Each
    is a claim to check before the owner sends anything."""
    source = re.sub(r"\s+", " ", sources.lower())
    known = {_number_key(n) for n in _NUMBERS.findall(sources)}
    numbers = sorted({_number_text(n) for n in _NUMBERS.findall(draft)
                      if _number_key(n) not in known and not re.fullmatch(r"[12]", _number_text(n))})
    names = sorted(n for n in proper_names(draft)
                   if len(n) > 2 and n.lower() not in _STOP
                   and not all(w.lower() in _STOP for w in n.split()) and n.lower() not in source)
    return numbers, names


def _number_text(token: str) -> str:
    """A number as written, without a sentence's closing punctuation."""
    return token.strip().rstrip(".,;:")


def _number_key(token: str) -> str:
    """A number as a whole token for comparison: no currency sign, spaces,
    thousands separators or trailing punctuation, so $400,000. matches
    400,000 but 40 does not match 40102."""
    text = _number_text(token).lower().lstrip("$€£₪").replace(",", "").replace(" ", "").rstrip("+")
    return text


# The same separator both times, so a ZIP+4 code (30348-5139) is not a match.
# A bare nine-digit number counts only next to an SSN label, so a listing or
# order number does not.
_SSN = re.compile(r"\b(?!000|666|9\d\d)\d{3}([- ])(?!00)\d{2}\1(?!0000)\d{4}\b")
_SSN_BARE = re.compile(r"(?:\bssn\b|social security(?: number)?|\bss#|\btin\b|tax(?:payer)? id)\D{0,20}"
                       r"\b(?!000|666|9\d\d)\d{3}(?!00)\d{2}(?!0000)\d{4}\b", re.I)
_CARD = re.compile(r"\b(?:\d[ -]?){13,19}\b")
_PLACEHOLDER = re.compile(r"\{\{\s*[\w ]+\s*\}\}|\[(?:your|the|insert|enter|recipient|company|name|client|date|amount"
                          r"|address|title)\b[^\]]*\]", re.I)
_MARKER = re.compile(r"\b(?:XX+|TODO|TBD)\b")
CLICHES = ("i am passionate", "i'm passionate", "hope this finds you", "just following up", "just checking in",
           "touch base", "circle back", "synergy", "synergies", "game-changer", "game changer", "best-in-class",
           "world-class",
           "act now", "limited time", "click here", "as an ai", "as a language model")


def _phrase(phrase: str, lowered: str) -> bool:
    """A phrase found as whole words, so "court" does not match "courtesy"."""
    return re.search(rf"(?<!\w){re.escape(phrase.lower())}(?!\w)", lowered) is not None


def _luhn(digits: str) -> bool:
    total, flip = 0, False
    for char in reversed(digits):
        value = int(char) * (2 if flip else 1)
        total += value - 9 if value > 9 else value
        flip = not flip
    return total % 10 == 0


def lint(text: str, max_words: int | None = None, max_chars: int | None = None,
         banned: tuple[str, ...] = (), warn: tuple[str, ...] = CLICHES) -> tuple[list[str], list[str]]:
    """Checks an outbound draft. Errors block handing it over: unfilled
    placeholders, Social Security or card numbers, banned phrases, length.
    Warnings are style: em dashes, exclamation marks, stock phrases."""
    errors, warnings = [], []
    lowered = text.lower()
    words = len(text.split())
    if _PLACEHOLDER.search(text) or _MARKER.search(text):
        errors.append("unfilled placeholders")
    if _SSN.search(text) or _SSN_BARE.search(text):
        errors.append("what looks like a Social Security number; leave it out of drafts")
    for match in _CARD.finditer(text):
        digits = re.sub(r"\D", "", match.group())
        if 13 <= len(digits) <= 19 and _luhn(digits):
            errors.append("what looks like a payment card number; leave it out of drafts")
            break
    hits = [p for p in banned if _phrase(p, lowered)]
    if hits:
        errors.append(f"phrases that must not appear: {hits[:4]}")
    if max_words and words > max_words:
        errors.append(f"{words} words; the limit is {max_words}")
    if max_chars and len(text.strip()) > max_chars:
        errors.append(f"{len(text.strip())} characters; the limit is {max_chars}")
    if "\u2014" in text:
        warnings.append("em dash; use a comma or a period")
    if "!" in text:
        warnings.append("exclamation mark")
    stock = [p for p in warn if _phrase(p, lowered)]
    if stock:
        warnings.append(f"stock phrases: {stock[:4]}")
    return errors, warnings
