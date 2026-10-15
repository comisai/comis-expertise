#!/usr/bin/env python3
"""Writes skills/estate/references/data/accounts.json from a local copy of
the jdm account-deletion directory (MIT, https://github.com/jdm-contrib/jdm).

  tools/build-estate-data.py <path to jdm/_data/sites.json> --commit <sha> --date <YYYY-MM-DD>

Read a fresh shallow copy of the repository into an empty folder first, and
pass the commit it is at. The tool keeps only the English fields the estate
command uses (name, url, difficulty, domains, notes, email), drops the
translations and the self-deletion email bodies, removes hidden or control
characters, and writes ASCII-escaped JSON so the file holds no hidden
Unicode. It reads no network.
"""

import argparse
import json
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "skills" / "estate" / "references" / "data" / "accounts.json"
KEEP = ("name", "url", "difficulty", "domains", "notes", "email")
DIFFICULTIES = {"easy", "medium", "hard", "limited", "impossible"}
COPYRIGHT = "Copyright (c) 2013-2020 Robb Lewis, The JDM Contrib Team, & various contributors"


def clean(text: str) -> str:
    """Drops format, private-use and control characters (keeps newlines)."""
    kept = []
    for char in str(text):
        category = unicodedata.category(char)
        if char == "\n" or not (category.startswith("C") or 0xFE00 <= ord(char) <= 0xFE0F):
            kept.append(char)
    return re.sub(r"[ \t]+", " ", "".join(kept)).strip()


def build(sites: list[dict]) -> list[dict]:
    rows = []
    for site in sites:
        row = {key: site[key] for key in KEEP if site.get(key)}
        if not row.get("name") or not row.get("url") or not row.get("domains"):
            continue
        row["name"] = clean(row["name"])
        row["url"] = clean(row["url"])
        if row.get("difficulty") not in DIFFICULTIES:
            row["difficulty"] = "unknown"
        row["domains"] = sorted({clean(d).lower() for d in row["domains"] if clean(d)})
        if "notes" in row:
            row["notes"] = clean(row["notes"])
        if "email" in row:
            row["email"] = clean(row["email"])
        rows.append(row)
    rows.sort(key=lambda r: r["name"].lower())
    return rows


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("sites", help="jdm/_data/sites.json from a fresh copy of the repository")
    parser.add_argument("--commit", required=True, help="the jdm commit the copy is at")
    parser.add_argument("--date", required=True, help="the commit date, YYYY-MM-DD")
    args = parser.parse_args(argv)
    sites = json.loads(Path(args.sites).read_text(encoding="utf-8"))
    rows = build(sites)
    data = {
        "about": ("Direct account-deletion pages for web services, from the jdm directory. "
                  "These are the pages an account holder uses to delete their own account; after a "
                  "death, a company's deceased-user process (see platforms.json) comes first where one exists."),
        "source": {"repository": "https://github.com/jdm-contrib/jdm", "file": "_data/sites.json",
                   "commit": args.commit, "commit_date": args.date, "license": "MIT", "copyright": COPYRIGHT,
                   "changes": "English fields only (name, url, difficulty, domains, notes, email); "
                              "translations and email bodies dropped; hidden characters removed."},
        "snapshot": date.today().isoformat(),
        "count": len(rows),
        "sites": rows,
    }
    OUT.write_text(json.dumps(data, ensure_ascii=True, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(rows)} sites from jdm {args.commit[:12]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
