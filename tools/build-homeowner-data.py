#!/usr/bin/env python3
"""Build the homeowner skill's conforming loan limit file from FHFA's lists.

FHFA publishes each year's county list as a spreadsheet (a US government
work, so public domain), linked from the year's news release:

  https://www.fhfa.gov/document/d/cll/fullcountyloanlimitlist<YEAR>_hera-based_final_flat.xlsx

Save each year's file locally, then run:

    tools/build-homeowner-data.py --year 2025=<file> --year 2026=<file> --checked YYYY-MM-DD

It reads the spreadsheets with the standard library, checks each year's
baseline and ceiling against the values written below (copied from FHFA's
news release for that year), and writes
skills/homeowner/references/data/loan-limits.json. Add a year to RELEASES
before building it.

This tool is not part of the skill and is not imported into Comis.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "skills" / "homeowner" / "references" / "data" / "loan-limits.json"
MAIN = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"

# One-unit figures as each year's FHFA news release states them.
RELEASES = {
    2025: {
        "baseline": 806500, "ceiling": 1209750, "special_baseline": 1209750, "special_ceiling": None,
        "announced": "2024-11-26",
        "cite": "FHFA, Conforming Loan Limit Values for 2025 (news release and county list)",
        "url": "https://www.fhfa.gov/news/news-release/fhfa-announces-conforming-loan-limit-values-for-2025",
        "list": "https://www.fhfa.gov/document/d/cll/fullcountyloanlimitlist2025_hera-based_final_flat.xlsx",
    },
    2026: {
        "baseline": 832750, "ceiling": 1249125, "special_baseline": 1249125, "special_ceiling": 1873675,
        "announced": "2025-11-25",
        "cite": "FHFA, Conforming Loan Limit Values for 2026 (news release of 2025-11-25 and county list)",
        "url": "https://www.fhfa.gov/news/news-release/fhfa-announces-conforming-loan-limit-values-for-2026",
        "list": "https://www.fhfa.gov/document/d/cll/fullcountyloanlimitlist2026_hera-based_final_flat.xlsx",
    },
    2027: {
        "baseline": 855400, "ceiling": 1283100, "special_baseline": 1283100, "special_ceiling": 1924650,
        "announced": "2026-11-24",
        "cite": "FHFA, Conforming Loan Limit for 2027 (news release of 2026-11-24 and county list)",
        "url": "https://www.fhfa.gov/news/news-release/fhfa-announces-conforming-loan-limit-for-2027",
        "list": "https://www.fhfa.gov/document/d/cll/fullcountyloanlimitlist2027_hera-based_final_flat.xlsx",
    },
}


def sheet_rows(path: Path) -> list[list[str]]:
    """The first worksheet's rows as lists of cell text, columns A to I."""
    with zipfile.ZipFile(path) as book:
        shared = []
        if "xl/sharedStrings.xml" in book.namelist():
            for item in ElementTree.fromstring(book.read("xl/sharedStrings.xml")).iter(MAIN + "si"):
                shared.append("".join(t.text or "" for t in item.iter(MAIN + "t")))
        sheet = sorted(n for n in book.namelist() if n.startswith("xl/worksheets/sheet"))[0]
        rows = []
        for row in ElementTree.fromstring(book.read(sheet)).iter(MAIN + "row"):
            cells = {}
            for cell in row.iter(MAIN + "c"):
                column = re.match(r"[A-Z]+", cell.get("r")).group()
                value = cell.find(MAIN + "v")
                if cell.get("t") == "s" and value is not None:
                    cells[column] = shared[int(value.text)]
                elif cell.get("t") == "inlineStr":
                    cells[column] = "".join(t.text or "" for t in cell.iter(MAIN + "t"))
                else:
                    cells[column] = value.text if value is not None else ""
            rows.append([cells.get(c, "") or "" for c in "ABCDEFGHI"])
        return rows


def build_year(year: int, path: Path) -> tuple[dict, dict]:
    release = RELEASES[year]
    counties = {}
    for row in sheet_rows(path):
        state_fips, county_fips, name, state = row[0], row[1], row[2], row[3]
        if not (re.fullmatch(r"\d{2}", state_fips) and re.fullmatch(r"\d{3}", county_fips)):
            continue
        limits = [int(float(v)) for v in row[5:9]]
        counties[state_fips + county_fips] = [name.strip(), state.strip(), *limits]
    one_unit = {v[2] for v in counties.values()}
    if min(one_unit) != release["baseline"] or max(one_unit) > max(release["ceiling"], release["special_ceiling"] or 0):
        sys.exit(f"{year}: the list's limits ({min(one_unit)} to {max(one_unit)}) do not match the release.")
    # The 2- to 4-unit baseline and ceiling rows, read from the list itself.
    baseline = next(v[2:] for v in counties.values() if v[2] == release["baseline"])
    ceiling = next(v[2:] for v in counties.values() if v[2] == release["ceiling"] and v[1] not in ("AK", "HI", "GU", "VI"))
    rule = {
        "id": f"cll-{year}", "year": year,
        "in_force_from": f"{year}-01-01", "in_force_until": f"{year}-12-31",
        "baseline": baseline, "ceiling": ceiling,
        "special_areas": ["AK", "HI", "GU", "VI"],
        "special_baseline_one_unit": release["special_baseline"],
        "special_ceiling_one_unit": release["special_ceiling"],
        "announced": release["announced"],
        "source": {"cite": release["cite"], "url": release["url"], "list": release["list"]},
    }
    return rule, counties


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--year", action="append", required=True, help="YEAR=path to that year's FHFA county list")
    ap.add_argument("--checked", required=True)
    args = ap.parse_args(argv)
    rules, tables = [], {}
    for item in args.year:
        year_text, _, file = item.partition("=")
        year = int(year_text)
        if year not in RELEASES:
            sys.exit(f"Add {year} to RELEASES first, from FHFA's news release.")
        rule, counties = build_year(year, Path(file))
        rules.append(rule)
        tables[str(year)] = counties
        print(f"{year}: {len(counties)} counties")
    years = sorted(r["year"] for r in rules)
    data = {
        "about": "Fannie Mae and Freddie Mac conforming loan limits by county, from FHFA's yearly lists. "
                 "Limits are for loans the two companies acquire in that calendar year. Built by "
                 "tools/build-homeowner-data.py.",
        "checked": args.checked,
        "covers": {"from": f"{years[0]}-01-01", "until": f"{years[-1]}-12-31"},
        "columns": ["county", "state", "one_unit", "two_unit", "three_unit", "four_unit"],
        "rules": sorted(rules, key=lambda r: r["year"]),
        "counties": tables,
    }
    # One county per line, so a reviewer can read and diff the file.
    head = json.dumps({k: v for k, v in data.items() if k != "counties"}, indent=1, ensure_ascii=False)[:-2]
    blocks = []
    for year, counties in tables.items():
        lines = ",\n".join(f"   {json.dumps(fips)}: {json.dumps(row, ensure_ascii=False)}" for fips, row in counties.items())
        blocks.append(f"  {json.dumps(year)}: {{\n{lines}\n  }}")
    text = head + ',\n "counties": {\n' + ",\n".join(blocks) + "\n }\n}\n"
    json.loads(text)
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
