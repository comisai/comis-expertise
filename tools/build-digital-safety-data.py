#!/usr/bin/env python3
"""Build the digital-safety skill's data snapshots from local copies of
their public sources.

    tools/build-digital-safety-data.py \
        --phishing <active_domains.txt, or a folder holding it> --phishing-commit <sha> --phishing-date <date> \
        --twofa <twofactorauth checkout> --jdm <jdm checkout> \
        --checklist <personal-security-checklist.yml> --checklist-commit <sha> --checklist-date <date>

Sources, all read from files the caller downloaded (this tool reads no
network):
- PhishDestroy Destroylist (https://github.com/phishdestroy/destroylist,
  MIT): dns/active_domains.txt, the curated Primary Live feed of phishing
  domains that resolve in DNS. Filtered to hosts that use the name of a
  brand in brands.json, because the whole list is larger than a skill may
  be. Brands' own domains and shared platforms themselves are dropped.
  The community feed is not read: it aggregates OpenPhish and other lists
  whose terms do not allow this skill to ship a copy.
- 2FA Directory (https://github.com/2factorauth/twofactorauth, MIT):
  entries/*/*.json, the fields the skill shows.
- jdm (https://github.com/jdm-contrib/jdm, MIT): _data/sites.json, the
  English fields the skill uses.
- Personal Security Checklist by Alicia Sykes
  (https://github.com/Lissy93/personal-security-checklist, CC BY 4.0):
  personal-security-checklist.yml, with the changes listed in CHANGES.

It writes skills/digital-safety/references/data/{hosts,brands,twofa,jdm,
checklist}.json and phishing-domains.txt. rules.json, signs.json and
steps.json are written by hand. Lines that would trip the Comis importer's
runtime-fetch or hidden-Unicode findings are left out and counted.

This tool is not part of the skill and is not imported into Comis.
"""

from __future__ import annotations

import argparse
import glob
import importlib.machinery
import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "skills" / "digital-safety" / "references" / "data"
BUILT = "2026-11-29"
sys.dont_write_bytecode = True


def load(name: str, path: Path):
    loader = importlib.machinery.SourceFileLoader(name, str(path))
    spec = importlib.util.spec_from_loader(name, loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


CHECK = load("comis_check", ROOT / "tools" / "check")


def flagged(text: str) -> bool:
    return bool(CHECK.FETCH.search(text) or CHECK.hidden(text) or CHECK.CONTROLS.search(text))


def git_version(checkout: Path) -> tuple[str, str]:
    run = lambda *a: subprocess.run(["git", *a], cwd=checkout, capture_output=True, text=True, check=True).stdout.strip()
    return run("rev-parse", "HEAD"), run("log", "-1", "--format=%cs")


# PhishDestroy Destroylist, Primary Live: curated phishing domains that still
# resolve. The file at a pinned commit is dns/active_domains.txt.
PHISH_NAME = "PhishDestroy Destroylist"
PHISH_URL = "https://github.com/phishdestroy/destroylist"
PHISH_FILE = "active_domains.txt"
PHISH_FEED = "dns/active_domains.txt"
PHISH_LICENSE = "MIT, Copyright (c) 2019 PhishDestroy"


def read_phishing_hosts(path: Path) -> list[str]:
    """Hosts from a Destroylist domain file, one per line.

    `path` may be that file or a directory holding active_domains.txt.
    Blank lines and comments are skipped. Nothing is downloaded.
    """
    if path.is_dir():
        path = path / PHISH_FILE
    if not path.is_file():
        raise SystemExit(f"No phishing domain list at {path}. Download {PHISH_FEED} from {PHISH_URL}.")
    hosts = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip().lower()
        if line and not line.startswith("#") and not line.startswith("!"):
            hosts.append(line)
    return hosts


def select_phishing_hosts(hosts: list[str], script=None) -> tuple[list[str], int]:
    """Hosts that use a brand name, minus the brands' own domains and the
    shared platforms themselves. The second value counts hosts left out
    because they would trip the importer's checks."""
    if script is None:
        script = load("safety_cli", ROOT / "skills" / "digital-safety" / "scripts" / "safety")
    script._CACHE.clear()
    official = {d for b in script.brands() for d in b["domains"]}
    kept, dropped = [], 0
    for host in sorted(set(hosts)):
        if host in SHARED or script.registrable(host) in official or not script.brand_mentions(host):
            continue
        if flagged(host):
            dropped += 1
            continue
        kept.append(host)
    return kept, dropped


def phishing_header(commit: str, day: str, raw: int, kept: list[str], dropped: int) -> list[str]:
    return [
        "# Phishing domains that use the name of a brand in brands.json.",
        f"# name: {PHISH_NAME}",
        f"# source: {PHISH_URL}",
        f"# feed: {PHISH_FEED}",
        f"# commit: {commit}",
        f"# snapshot: {day}",
        f"# license: {PHISH_LICENSE}",
        f"# filter: {PHISH_FEED} ({raw} hosts) cut to {len(kept)} that use a brand name; "
        f"brands' own domains and shared platforms left out; {dropped} left out for the importer's checks",
        f"# entries: {len(kept)}",
    ]


# Platforms where anyone can publish under a subdomain. Counts come from the
# phishing snapshot.
SHARED = {
    "000webhostapp.com": "free web host", "amazonaws.com": "Amazon Web Services storage and hosting",
    "appspot.com": "Google App Engine", "azurewebsites.net": "Microsoft Azure web apps",
    "blogspot.com": "Blogger", "carrd.co": "site builder", "cf-ipfs.com": "IPFS gateway",
    "ddns.net": "dynamic DNS", "duckdns.org": "dynamic DNS", "dweb.link": "IPFS gateway",
    "firebaseapp.com": "Firebase hosting", "framer.app": "site builder", "framer.website": "site builder",
    "github.io": "GitHub Pages", "gitbook.io": "GitBook", "glitch.me": "Glitch", "godaddysites.com": "site builder",
    "herokuapp.com": "Heroku", "myshopify.com": "Shopify stores", "netlify.app": "Netlify", "ngrok-free.app": "ngrok tunnels",
    "notion.site": "Notion pages", "onrender.com": "Render", "pages.dev": "Cloudflare Pages",
    "pantheonsite.io": "Pantheon", "plesk.page": "Plesk", "r2.dev": "Cloudflare R2 storage", "repl.co": "Replit",
    "square.site": "Square Online", "vercel.app": "Vercel", "web.app": "Firebase hosting", "webflow.io": "Webflow",
    "weebly.com": "site builder", "weeblysite.com": "site builder", "wixsite.com": "site builder",
    "wordpress.com": "WordPress.com", "workers.dev": "Cloudflare Workers",
}
SHORTENERS = ["bit.ly", "bitly.com", "buff.ly", "cutt.ly", "is.gd", "lnkd.in", "ow.ly", "rb.gy", "rebrand.ly",
              "s.id", "shorturl.at", "t.co", "t.ly", "tiny.cc", "tinyurl.com", "v.gd"]
FREE_MAIL = ["aol.com", "gmail.com", "gmx.com", "googlemail.com", "hotmail.com", "icloud.com", "live.com", "mail.com",
             "me.com", "outlook.com", "proton.me", "protonmail.com", "yahoo.com", "yandex.com", "zoho.com"]
# Under a two-letter country code, these second-level labels are public
# suffixes (example.co.uk, example.com.au), so the owner's part is one more.
SECOND_LEVEL = ["ac", "co", "com", "edu", "go", "gob", "gov", "ltd", "mil", "ne", "net", "nic", "or", "org", "plc", "sch"]

# Brands often impersonated. tokens find the name in a host; edge tokens need
# a non-letter on both sides; not_in lists ordinary words holding a token.
# Domains come from the named 2FA Directory and jdm entries; "hand" lists the
# few added from general knowledge of the brand's own sites.
BRANDS = [
    ("PayPal", ["paypal"], [], [], ["PayPal"], ["PayPal"], ["paypal.me", "paypalobjects.com"]),
    ("Apple", ["apple", "icloud", "itunes"], [], ["pineapple", "snapple"], ["Apple", "Apple iCloud"],
     ["Apple Account / iTunes"], ["me.com", "mac.com"]),
    ("Microsoft", ["microsoft", "office365", "outlook", "hotmail", "onedrive", "sharepoint"], [], [],
     ["Microsoft Copilot", "Outlook.com", "Microsoft Teams", "Microsoft Azure", "Microsoft To-Do"], ["Microsoft Account"],
     ["sharepoint.com"]),
    ("Amazon", ["amazon"], [], [], ["Amazon", "Amazon Web Services"], ["Amazon / Audible"], []),
    ("Netflix", ["netflix"], [], [], ["Netflix"], ["Netflix"], []),
    ("Google", ["google", "gmail"], [], [], ["Gmail", "Google Drive", "Google Pay", "Google Play"], ["Google"],
     ["googleusercontent.com", "googleapis.com", "gstatic.com", "youtube.com"]),
    ("Facebook", ["facebook"], [], [], ["Facebook", "Meta"], ["Facebook"], ["fb.com", "fbcdn.net"]),
    ("Instagram", ["instagram"], [], [], ["Instagram"], ["Instagram"], []),
    ("WhatsApp", ["whatsapp"], [], [], ["WhatsApp"], ["WhatsApp"], []),
    ("USPS", ["usps"], [], [], ["US Postal Service"], [], []),
    ("UPS", ["ups"], ["ups"], [], ["UPS"], ["UPS"], []),
    ("FedEx", ["fedex"], [], [], ["FedEx"], ["FedEx"], []),
    ("DHL", ["dhl"], [], [], ["DHL [DE]"], ["DHL"], ["dhl.com"]),
    ("IRS", ["irs"], ["irs"], [], ["US Internal Revenue Service"], [], []),
    ("Social Security Administration", ["ssa", "socialsecurity"], ["ssa"], [], ["US Social Security Administration"], [], []),
    ("Chase", ["chase"], [], ["purchase"], ["Chase"], [], []),
    ("Bank of America", ["bankofamerica", "bofa"], ["bofa"], [], ["Bank of America"], [], []),
    ("Wells Fargo", ["wellsfargo"], [], [], ["Wells Fargo"], [], []),
    ("Citi", ["citibank", "citi"], ["citi"], [], ["Citibank"], [], []),
    ("Capital One", ["capitalone"], [], [], ["Capital One"], [], []),
    ("American Express", ["americanexpress", "amex"], ["amex"], [], ["American Express Cards"], [], []),
    ("Navy Federal", ["navyfederal"], [], [], ["Navy Federal Credit Union"], [], []),
    ("USAA", ["usaa"], [], [], ["USAA"], [], []),
    ("Coinbase", ["coinbase"], [], [], ["Coinbase"], ["Coinbase"], []),
    ("Binance", ["binance"], [], [], ["Binance"], ["Binance"], []),
    ("MetaMask", ["metamask"], [], [], ["MetaMask"], [], []),
    ("Venmo", ["venmo"], [], [], ["Venmo"], ["Venmo"], []),
    ("Cash App", ["cashapp"], [], [], ["Cash App"], [], []),
    ("Zelle", ["zelle"], [], ["gazelle"], [], [], ["zellepay.com"]),
    ("Docusign", ["docusign"], [], [], ["Docusign"], ["DocuSign"], []),
    ("Dropbox", ["dropbox"], [], [], ["Dropbox"], ["Dropbox"], []),
    ("Adobe", ["adobe"], [], [], ["Adobe"], ["Adobe"], []),
    ("LinkedIn", ["linkedin"], [], [], ["LinkedIn"], ["LinkedIn"], []),
    ("Steam", ["steamcommunity", "steampowered"], [], [], ["Steam"], ["Steam"], []),
    ("Roblox", ["roblox"], [], [], ["Roblox"], ["Roblox"], []),
    ("eBay", ["ebay"], [], [], ["eBay"], ["eBay"], []),
    ("Walmart", ["walmart"], [], [], ["Walmart"], ["Walmart"], []),
    ("Costco", ["costco"], [], [], ["Costco"], [], []),
    ("AT&T", ["att"], ["att"], [], ["AT&T"], [], []),
    ("Verizon", ["verizon"], [], [], ["Verizon"], [], []),
    ("T-Mobile", ["tmobile", "t-mobile"], [], [], ["T-Mobile"], ["T-Mobile"], []),
    ("Xfinity", ["xfinity", "comcast"], [], [], ["Xfinity"], [], []),
    ("Spotify", ["spotify"], [], [], ["Spotify"], ["Spotify"], []),
    ("Disney+", ["disneyplus"], [], [], ["Disney+"], ["Disney+"], []),
    ("Norton", ["norton"], [], [], ["Norton"], ["Norton"], []),
    ("McAfee", ["mcafee"], [], [], ["McAfee"], ["McAfee"], []),
    ("Best Buy", ["bestbuy", "geeksquad"], [], [], ["Best Buy"], ["Best Buy"], []),
    ("Booking.com", ["booking"], ["booking"], [], ["Booking.com"], ["Booking"], []),
    ("Airbnb", ["airbnb"], [], [], ["Airbnb"], ["Airbnb"], []),
    ("Yahoo", ["yahoo"], [], [], ["Yahoo"], ["Yahoo!"], []),
    ("AOL", ["aol"], ["aol"], [], ["Aol Mail"], ["AOL / Instant Messenger"], []),
    ("Telegram", ["telegram"], [], [], ["Telegram"], ["Telegram"], []),
    ("X (Twitter)", ["twitter"], [], [], ["X (Twitter)"], ["X"], []),
    ("TikTok", ["tiktok"], [], [], ["TikTok"], ["TikTok"], []),
    ("Snapchat", ["snapchat"], [], [], ["Snapchat"], ["Snapchat"], []),
    ("Discord", ["discord"], [], [], ["Discord"], ["Discord"], []),
]

SECTION_CODES = {"authentication": "auth", "web-browsing": "web", "email": "email", "messaging": "msg",
                 "social-media": "social", "networks": "net", "mobile-devices": "mobile",
                 "personal-computers": "pc", "smart-home": "home", "personal-finance": "money",
                 "human-aspect": "human", "physical-security": "physical", "team": "team"}
NIST = "NIST SP 800-63B-4 (July 2025), sec. 3.1.1.2, https://pages.nist.gov/800-63-4/sp800-63b.html"
CHANGES = {
    ("authentication", "Use a Strong Password"): {
        "replace": ("making it long (12+ characters)",
                    "making it long (at least 15 characters, the minimum NIST SP 800-63B-4 sets for a password "
                    "used on its own)"),
        "changed": f"Length raised from 12+ to at least 15 characters to match {NIST}.",
    },
    ("authentication", "Update Critical Passwords Periodically"): {
        "point": "Change a Password When There Is a Sign It Leaked",
        "details": ("Routine password changes are not needed for long, unique passwords: NIST SP 800-63B-4 says "
                    "sites must not require periodic changes, but must force a change when there is evidence a "
                    "password was compromised. Change a password at once after a breach notice, a breach alert or "
                    "any sign of misuse, and change it everywhere it was reused."),
        "changed": f"Rewritten to follow {NIST}, which drops routine password changes.",
    },
}
LEAVE_OUT = {
    ("personal-finance", "Tumble/ Mix Coins"): "coin mixing can break money-transmission and sanctions rules",
}
FTC_SB = {"cite": "FTC, Cybersecurity for Small Business (September 2025)",
          "url": "https://www.ftc.gov/business-guidance/small-businesses/cybersecurity"}
LISSY_URL = "https://github.com/Lissy93/personal-security-checklist"
TEAM = [
    ("Require Two-Factor Sign-In for Everyone", "Essential",
     "Require multi-factor authentication for everyone who signs in to work accounts, contractors included: an "
     "authenticator app code, a security key or a smartcard. Start with email, the password manager, banking, the "
     "domain registrar and cloud storage.", FTC_SB),
    ("Share Logins Only Through the Password Manager", "Essential",
     "When the team must share an account, share it with the password manager's sharing feature, never by chat, "
     "email or a document. Give each person their own login wherever the service allows it.",
     {"cite": "Personal Security Checklist by Alicia Sykes (CC BY 4.0), item 'Avoid Sharing Passwords'", "url": LISSY_URL}),
    ("Remove Access the Day Someone Leaves", "Essential",
     "Keep a list of who can reach which account. When someone leaves, remove their accounts, take back devices and "
     "keys, and change any shared password they knew.", FTC_SB),
    ("Turn On Automatic Updates and Back Up Files", "Essential",
     "Turn on automatic updates for every work device and app, and back up important files regularly to the cloud "
     "or an external drive kept apart from the office network.", FTC_SB),
    ("Secure the Office Router", "Optional",
     "Change the router's default admin login, turn off remote management, use WPA2 or WPA3 encryption, and keep "
     "visitors on a separate guest network.", FTC_SB),
    ("Encrypt Devices That Hold Sensitive Data", "Optional",
     "Turn on full-disk encryption on laptops and phones that hold customer or financial data, and encrypt data "
     "sent outside the business.", FTC_SB),
    ("Teach the Team to Spot Phishing and Verify Payment Changes", "Essential",
     "Train the team regularly. Any request to pay urgently, buy gift cards or change bank details is confirmed by "
     "phone at a number already on file, never by replying to the message.", FTC_SB),
    ("Write a Short Plan for a Breach", "Optional",
     "Write down who to call, how to keep working, how to restore data and how to tell customers if an account or "
     "device is breached. Keep it where the team can find it offline.", FTC_SB),
]


# ── The checklist YAML ───────────────────────────────────────────────────

def scalar(value: str, following: list[str], indent: int) -> tuple[str, int]:
    """One YAML value: block (>- or |), quoted or plain, possibly spanning
    the following lines. Returns the text and the lines consumed."""
    value = value.strip()
    used = 0
    if value in (">", ">-", "|", "|-"):
        lines = []
        for line in following:
            if line.strip() and len(line) - len(line.lstrip()) <= indent:
                break
            lines.append(line.strip())
            used += 1
        while lines and not lines[-1]:
            lines.pop()
        if value.startswith("|"):
            return "\n".join(lines), used
        text, paragraph = [], []
        for line in lines:
            if line:
                paragraph.append(line)
            else:
                text.append(" ".join(paragraph))
                paragraph = []
        text.append(" ".join(paragraph))
        return "\n".join(t for t in text if t), used
    if value[:1] in ("'", '"'):
        quote = value[0]
        while not (len(value) > 1 and value.endswith(quote) and not value.endswith("\\" + quote)) and used < len(following):
            value += " " + following[used].strip()
            used += 1
        inner = value[1:-1]
        return (inner.replace("''", "'") if quote == "'" else inner.replace('\\"', '"')), used
    for line in following:
        stripped = line.strip()
        if not stripped or len(line) - len(line.lstrip()) <= indent or re.match(r"^-?\s*[\w-]+:\s", stripped + " "):
            break
        value += " " + stripped
        used += 1
    return value, used


def parse_checklist(text: str) -> list[dict]:
    lines = text.splitlines()
    sections, section, item, in_list = [], None, None, False
    i = 0
    while i < len(lines):
        line = lines[i]
        i += 1
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent = len(line) - len(line.lstrip())
        match = re.match(r"^- title:\s*(.*)$", line)
        if match:
            section = {"title": scalar(match.group(1), [], 0)[0], "slug": "", "items": []}
            sections.append(section)
            in_list, item = False, None
            continue
        if section is None:
            continue
        match = re.match(r"^  (\w+):\s*(.*)$", line)
        if match and indent == 2:
            key, value = match.groups()
            in_list = key == "checklist"
            if key == "slug":
                section["slug"] = scalar(value, [], 2)[0]
            continue
        if not in_list:
            continue
        match = re.match(r"^(\s*)- point:\s*(.*)$", line)
        if match:
            value, used = scalar(match.group(2), lines[i:], len(match.group(1)) + 2)
            i += used
            item = {"point": value}
            section["items"].append(item)
            continue
        match = re.match(r"^(\s+)(priority|details):\s*(.*)$", line)
        if match and item is not None:
            value, used = scalar(match.group(3), lines[i:], len(match.group(1)))
            i += used
            item[match.group(2)] = value
    return sections


def slug(point: str) -> str:
    words = [w for w in re.findall(r"[a-z0-9]+", point.lower().replace("'", ""))
             if w not in {"a", "an", "the", "your", "of", "to", "and", "for", "on", "in", "with", "you", "is"}]
    return "-".join(words[:4])


def build_checklist(path: Path, commit: str, day: str) -> dict:
    sections = parse_checklist(path.read_text(encoding="utf-8"))
    items, seen, dropped, left_out = [], set(), 0, []
    for section in sections:
        for raw in section["items"]:
            if (section["slug"], raw["point"]) in LEAVE_OUT:
                left_out.append({"point": raw["point"], "why": LEAVE_OUT[(section["slug"], raw["point"])]})
                continue
            item = {"section": section["slug"], "priority": raw.get("priority", "Optional"),
                    "point": raw["point"], "details": raw.get("details", "")}
            change = CHANGES.get((section["slug"], raw["point"]))
            if change:
                if "replace" in change:
                    old, new = change["replace"]
                    if old not in item["details"]:
                        raise SystemExit(f"The checklist no longer says {old!r}; review CHANGES.")
                    item["details"] = item["details"].replace(old, new)
                item["point"] = change.get("point", item["point"])
                item["details"] = change.get("details", item["details"])
                item["changed"] = change["changed"]
            if flagged(item["point"] + item["details"]):
                dropped += 1
                continue
            item["source"] = {"cite": f"Personal Security Checklist by Alicia Sykes (CC BY 4.0), section {section['title']}",
                              "url": LISSY_URL}
            items.append(item)
    for point, priority, details, source in TEAM:
        items.append({"section": "team", "priority": priority, "point": point, "details": details, "source": source})
    for item in items:
        base = f"{SECTION_CODES[item['section']]}-{slug(item['point'])}"
        ident, n = base, 2
        while ident in seen:
            ident, n = f"{base}-{n}", n + 1
        seen.add(ident)
        item["id"] = ident
    ordered = [{k: item[k] for k in ("id", "section", "priority", "point", "details", "source", "changed") if k in item}
               for item in items]
    titles = [{"slug": s["slug"], "title": s["title"]} for s in sections] + [{"slug": "team", "title": "Small Team"}]
    missing = [k for k in CHANGES if not any(s["slug"] == k[0] and any(i["point"] == k[1] for i in s["items"])
                                             for s in sections)]
    if missing:
        raise SystemExit(f"Checklist items to change were not found: {missing}")
    return {
        "about": "The security checkup's items. All but the Small Team section are adapted from the Personal Security "
                 "Checklist; the Small Team items are written here from FTC guidance.",
        "source": {"repository": LISSY_URL, "commit": commit, "date": day, "license": "CC BY 4.0"},
        "credit": (f"Checklist adapted from the Personal Security Checklist by Alicia Sykes ({LISSY_URL}, commit "
                   f"{commit[:12]}), licensed CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Changes: ids "
                   "added, password length raised to NIST's 15 characters, the periodic-change item rewritten to "
                   "follow NIST SP 800-63B-4, the coin-mixing item left out, and Small Team items added from FTC "
                   "guidance."),
        "left_out": left_out,
        "left_out_for_importer_checks": dropped,
        "sections": titles,
        "items": ordered,
    }


# ── The rest ─────────────────────────────────────────────────────────────

def dump(doc: dict) -> str:
    """JSON with one list entry per line: small, and easy to read and diff."""
    parts = []
    for key, value in doc.items():
        if isinstance(value, list) and value and isinstance(value[0], dict):
            rows = ",\n  ".join(json.dumps(row, ensure_ascii=False) for row in value)
            parts.append(f" {json.dumps(key)}: [\n  {rows}\n ]")
        else:
            parts.append(f" {json.dumps(key)}: {json.dumps(value, ensure_ascii=False)}")
    return "{\n" + ",\n".join(parts) + "\n}\n"


def write(name: str, doc) -> None:
    path = OUT / name
    path.write_text(doc if isinstance(doc, str) else dump(doc), encoding="utf-8")
    print(f"wrote {path.relative_to(ROOT)} ({path.stat().st_size} bytes)")


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--phishing", required=True, type=Path)
    ap.add_argument("--phishing-commit", required=True)
    ap.add_argument("--phishing-date", required=True)
    ap.add_argument("--twofa", required=True, type=Path)
    ap.add_argument("--jdm", required=True, type=Path)
    ap.add_argument("--checklist", required=True, type=Path)
    ap.add_argument("--checklist-commit", required=True)
    ap.add_argument("--checklist-date", required=True)
    args = ap.parse_args(argv)

    phish = read_phishing_hosts(args.phishing)
    counts = {p: sum(1 for h in phish if h.endswith("." + p)) for p in SHARED}
    write("hosts.json", {
        "about": "Lists the link check uses: platforms where anyone can publish under a subdomain (snapshot_hosts counts "
                 "the phishing snapshot's hosts on each), link shorteners, free mail providers, and the second-level "
                 "labels that make a country-code suffix two labels long. Written here from general knowledge; the "
                 "counts come from the PhishDestroy Destroylist snapshot.",
        "built": BUILT,
        "shared": [{"host": h, "kind": SHARED[h], "snapshot_hosts": counts[h]} for h in sorted(SHARED)],
        "shorteners": SHORTENERS, "free_mail": FREE_MAIL, "second_level": SECOND_LEVEL,
    })

    script = load("safety_cli", ROOT / "skills" / "digital-safety" / "scripts" / "safety")
    twofa_entries = []
    for path in sorted(glob.glob(str(args.twofa / "entries" / "*" / "*.json"))):
        (name, entry), = json.loads(Path(path).read_text(encoding="utf-8")).items()
        twofa_entries.append((name, entry))
    by_twofa = {name: entry for name, entry in twofa_entries}
    sites = json.loads((args.jdm / "_data" / "sites.json").read_text(encoding="utf-8"))
    by_jdm = {site["name"]: site for site in sites}
    twofa_commit, twofa_date = git_version(args.twofa)
    jdm_commit, jdm_date = git_version(args.jdm)

    brands = []
    for name, tokens, edge, not_in, twofa_names, jdm_names, hand in BRANDS:
        domains = set()
        for n in twofa_names:
            entry = by_twofa[n]
            domains |= {entry["domain"], *entry.get("additional-domains", [])}
        for n in jdm_names:
            domains |= set(by_jdm[n]["domains"])
        regs = sorted({script.registrable(d) for d in domains} | set(hand))
        brand = {"name": name, "tokens": tokens, "labels": [t for t in tokens if len(t) >= 4], "domains": regs}
        if edge:
            brand["edge"] = edge
        if not_in:
            brand["not_in"] = not_in
        brand["from"] = {"2fa_directory": twofa_names, "jdm": jdm_names, "hand": hand}
        brands.append(brand)
    write("brands.json", {
        "about": "Brands scammers often imitate. A link that uses a brand's name on a domain not listed here is a "
                 "reason for caution, never proof. Domains come from the named 2FA Directory and jdm entries; 'hand' "
                 "lists domains added from general knowledge of the brand's own sites.",
        "source": {"repository": "github.com/2factorauth/twofactorauth and github.com/jdm-contrib/jdm",
                   "commit": f"{twofa_commit[:12]} and {jdm_commit[:12]}", "date": max(twofa_date, jdm_date),
                   "license": "MIT (both)"},
        "brands": brands,
    })

    kept, dropped = select_phishing_hosts(phish, script)
    header = phishing_header(args.phishing_commit, args.phishing_date, len(set(phish)), kept, dropped)
    write("phishing-domains.txt", "\n".join(header + kept) + "\n")

    entries, notes_dropped = [], 0
    for name, entry in twofa_entries:
        row = {"name": name, "domain": entry["domain"]}
        for src, dst in (("additional-domains", "additional_domains"), ("tfa", "tfa"),
                         ("custom-software", "custom_software"), ("custom-hardware", "custom_hardware"),
                         ("documentation", "documentation"), ("recovery", "recovery"), ("notes", "notes"),
                         ("categories", "categories")):
            if entry.get(src):
                row[dst] = entry[src]
        if flagged(json.dumps(row, ensure_ascii=False)):
            row.pop("notes", None)
            notes_dropped += 1
            if flagged(json.dumps(row, ensure_ascii=False)):
                continue
        entries.append(row)
    write("twofa.json", {
        "about": "Two-factor methods per service from the 2FA Directory. No tfa field means the directory lists no "
                 "two-factor sign-in for that service.",
        "source": {"repository": "https://github.com/2factorauth/twofactorauth", "commit": twofa_commit,
                   "date": twofa_date, "license": "MIT"},
        "left_out_notes": notes_dropped,
        "entries": entries,
    })

    rows, skipped = [], 0
    for site in sites:
        row = {"name": site["name"], "url": site["url"], "domains": site["domains"], "difficulty": site["difficulty"]}
        for key in ("notes", "email", "email_subject"):
            if site.get(key):
                row[key] = site[key]
        if flagged(json.dumps(row, ensure_ascii=False)):
            row.pop("notes", None)
            skipped += 1
            if flagged(json.dumps(row, ensure_ascii=False)):
                continue
        rows.append(row)
    write("jdm.json", {
        "about": "How to delete accounts at web services, from jdm (justdeleteme). difficulty is jdm's rating: easy, "
                 "medium, hard, limited or impossible. English notes only.",
        "source": {"repository": "https://github.com/jdm-contrib/jdm", "commit": jdm_commit, "date": jdm_date,
                   "license": "MIT"},
        "left_out_notes": skipped,
        "entries": rows,
    })

    write("checklist.json", build_checklist(args.checklist, args.checklist_commit, args.checklist_date))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
