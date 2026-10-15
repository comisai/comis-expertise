#!/usr/bin/env python3
"""Builds skills/legal-self-help/references/data/companies.json from a
checkout of the Datenanfragen company database.

The database (https://github.com/datenanfragen/data) is released under
CC0 1.0: it holds privacy contacts of companies under the GDPR and the data
protection supervisory authorities. This tool keeps a subset: companies
marked relevant to all countries or to the United Kingdom, whose record
quality is "verified" or "tested", and every supervisory authority. It keeps
the contact fields a request needs, drops the rest (sources beyond the
first, free-text comments, custom templates), and refuses any record that
holds control characters or hidden Unicode.

Usage: tools/build-legal-self-help-data.py <path to datenanfragen/data> <commit>
It reads only the folder it is given and writes only companies.json.
"""

from __future__ import annotations

import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "skills" / "legal-self-help" / "references" / "data" / "companies.json"
SOURCE_URL = "https://github.com/datenanfragen/data"
COUNTRIES = {"all", "gb"}
QUALITY = {"verified", "tested"}
COMPANY_FIELDS = ("slug", "name", "runs", "relevant-countries", "categories", "address", "email", "webform",
                  "web", "phone", "fax", "suggested-transport-medium", "needs-id-document", "quality")
AUTHORITY_FIELDS = ("slug", "name", "relevant-countries", "address", "email", "webform", "web", "phone",
                    "complaint-language")


def clean(value):
    """The value, or an error when it holds characters a skill must not ship."""
    text = json.dumps(value, ensure_ascii=False)
    for char in text:
        if (unicodedata.category(char) in ("Cf", "Co", "Cc") and char not in "\n\t") or ord(char) in (0x2028, 0x2029):
            raise ValueError(f"character U+{ord(char):04X}")
    return value


def pick(record: dict, fields: tuple[str, ...]) -> dict:
    out = {field: record[field] for field in fields if field in record}
    elements = record.get("required-elements")
    if elements and "slug" in out and "complaint-language" not in fields:
        out["required-elements"] = [element.get("desc", element.get("type", "")) for element in elements]
    sources = record.get("sources") or []
    if sources:
        out["source"] = sources[0]
    return clean(out)


def main(argv: list[str]) -> int:
    if len(argv) != 2 or not re.fullmatch(r"[0-9a-f]{40}", argv[1]):
        print(__doc__.strip().splitlines()[-2])
        return 2
    base, commit = Path(argv[0]), argv[1]
    companies, authorities, skipped = [], [], []
    for path in sorted((base / "companies").glob("*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        if not COUNTRIES & set(record.get("relevant-countries", [])) or record.get("quality") not in QUALITY:
            continue
        try:
            companies.append(pick(record, COMPANY_FIELDS))
        except ValueError as error:
            skipped.append(f"{path.name}: {error}")
    for path in sorted((base / "supervisory-authorities").glob("*.json")):
        record = json.loads(path.read_text(encoding="utf-8"))
        try:
            authorities.append(pick(record, AUTHORITY_FIELDS))
        except ValueError as error:
            skipped.append(f"{path.name}: {error}")
    data = {
        "about": ("Privacy contacts for data-rights requests and the data protection supervisory authorities, "
                  "a subset of the Datenanfragen company database (CC0 1.0). Companies relevant to all countries "
                  "or the United Kingdom, record quality verified or tested. Contacts change: the company's own "
                  "privacy policy wins."),
        "source": {"url": SOURCE_URL, "commit": commit, "license": "CC0-1.0"},
        "selection": {"relevant_countries": sorted(COUNTRIES), "quality": sorted(QUALITY)},
        "companies": companies,
        "authorities": authorities,
    }
    lines = [json.dumps({k: v for k, v in data.items() if k not in ("companies", "authorities")},
                        ensure_ascii=False)[:-1] + ","]
    for key in ("companies", "authorities"):
        rows = [json.dumps(row, ensure_ascii=False, separators=(",", ":")) for row in data[key]]
        lines.append(f'"{key}":[')
        lines.append(",\n".join(rows))
        lines.append("]," if key == "companies" else "]")
    lines.append("}")
    OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    json.loads(OUT.read_text(encoding="utf-8"))
    print(f"wrote {OUT.relative_to(ROOT)}: {len(companies)} companies, {len(authorities)} authorities")
    for line in skipped:
        print(f"skipped {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
