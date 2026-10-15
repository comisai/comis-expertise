#!/usr/bin/env python3
"""Rebuilds skills/personal-finance/references/data/cpi-u.json from a BLS
flat file the maintainer saved by hand.

  tools/build-personal-finance-data.py <cu.data.1.AllItems> [--checked YYYY-MM-DD]

Get the file from https://download.bls.gov/pub/time.series/cu/ (BLS asks for
a User-Agent that names a contact). The series is CUUR0000SA0: CPI for All
Urban Consumers (CPI-U), U.S. city average, all items, not seasonally
adjusted, 1982-84=100. BLS data are in the public domain.

This script reads no network. It keeps every monthly value, every annual
average (period M13), and every month BLS marks as unavailable, with the
footnote text, so the command can refuse that month by name.
"""

import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "skills" / "personal-finance" / "references" / "data" / "cpi-u.json"
SERIES = "CUUR0000SA0"
FOOTNOTES = {"X": "Data unavailable due to the 2025 lapse in appropriations", "R": "Revised"}


def main(argv: list[str]) -> int:
    if not argv or argv[0].startswith("-"):
        print(__doc__.strip().splitlines()[3])
        return 2
    checked = date.today().isoformat()
    if "--checked" in argv:
        checked = argv[argv.index("--checked") + 1]
    monthly, annual, unavailable = {}, {}, {}
    for line in Path(argv[0]).read_text(encoding="utf-8").splitlines()[1:]:
        parts = [p.strip() for p in line.split("\t")]
        if len(parts) < 4 or parts[0] != SERIES:
            continue
        year, period, value = parts[1], parts[2], parts[3]
        note = parts[4] if len(parts) > 4 else ""
        if period == "M13":
            if value not in ("", "-"):
                annual[year] = float(value)
            continue
        month = f"{year}-{period[1:]}"
        if value in ("", "-"):
            unavailable[month] = FOOTNOTES.get(note, note or "not published")
        else:
            monthly[month] = float(value)
    if not monthly:
        print(f"No {SERIES} rows in {argv[0]}.")
        return 1
    first, last = min(monthly), max(monthly)
    end_year, end_month = map(int, last.split("-"))
    following = date(end_year + (end_month == 12), end_month % 12 + 1, 1)
    data = {
        "about": "CPI-U, U.S. city average, all items, not seasonally adjusted (1982-84=100), monthly and annual "
                 "averages, for inflation adjustment. A month not listed is refused.",
        "checked": checked,
        "covers": {"from": f"{first}-01", "until": date.fromordinal(following.toordinal() - 1).isoformat()},
        "rules": [{
            "id": "cpi-u-us-city-average",
            "in_force_from": None,
            "in_force_until": None,
            "series": SERIES,
            "base": "1982-84=100",
            "latest": last,
            "source": {"cite": "U.S. Bureau of Labor Statistics, Consumer Price Index, series CUUR0000SA0 "
                               "(public domain), flat file cu.data.1.AllItems",
                       "url": "https://download.bls.gov/pub/time.series/cu/cu.data.1.AllItems"},
            "unavailable": unavailable,
            "annual": annual,
            "monthly": monthly,
        }],
    }
    OUT.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(monthly)} months {first} to {last}, "
          f"{len(annual)} annual averages, {len(unavailable)} unavailable")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
