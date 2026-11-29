#!/usr/bin/env python3
"""Rebuilds skills/personal-finance/references/data/cpi-u.json from BLS
files the maintainer saved by hand.

  tools/build-personal-finance-data.py <file>... --checked YYYY-MM-DD

Each file is either the flat file cu.data.1.AllItems from
https://download.bls.gov/pub/time.series/cu/ (BLS asks for a User-Agent that
names a contact), or a saved answer from BLS's keyless public API, which
needs no contact. The API gives at most ten years per request, so save one
answer per decade from 1913, for example:

  curl -X POST -H 'Content-Type: application/json' \\
    -d '{"seriesid":["CUUR0000SA0"],"startyear":"2023","endyear":"2026","annualaverage":true}' \\
    https://api.bls.gov/publicAPI/v1/timeseries/data/ > api-2023.json

The series is CUUR0000SA0: CPI for All Urban Consumers (CPI-U), U.S. city
average, all items, not seasonally adjusted, 1982-84=100. BLS data are in
the public domain.

This script reads no network. It keeps every monthly value, every annual
average (period M13), and every month BLS marks as unavailable, with the
footnote text, so the command can refuse that month by name. A month or
annual average the shipped table already holds must keep its value; a
changed one stops the build, because BLS does not revise this series, and
so does one the new files leave out.
"""

import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "skills" / "personal-finance" / "references" / "data" / "cpi-u.json"
SERIES = "CUUR0000SA0"
FOOTNOTES = {"X": "Data unavailable due to the 2025 lapse in appropriations", "R": "Revised"}
API_URL = "https://api.bls.gov/publicAPI/v1/timeseries/data/CUUR0000SA0"
FLAT_URL = "https://download.bls.gov/pub/time.series/cu/cu.data.1.AllItems"

Table = tuple[dict[str, float], dict[str, float], dict[str, str]]


def add(table: Table, year: str, period: str, value: str, note: str) -> None:
    monthly, annual, unavailable = table
    if period == "M13":
        if value not in ("", "-"):
            annual[year] = float(value)
        return
    month = f"{year}-{period[1:]}"
    if value in ("", "-"):
        unavailable[month] = note or "not published"
    else:
        monthly[month] = float(value)


def read_flat(text: str) -> Table:
    table: Table = ({}, {}, {})
    for line in text.splitlines()[1:]:
        parts = [p.strip() for p in line.split("\t")]
        if len(parts) < 4 or parts[0] != SERIES:
            continue
        note = parts[4] if len(parts) > 4 else ""
        add(table, parts[1], parts[2], parts[3], FOOTNOTES.get(note, note))
    return table


def read_api(text: str) -> Table:
    answer = json.loads(text)
    if answer.get("status") != "REQUEST_SUCCEEDED":
        sys.exit(f"BLS API answer was {answer.get('status')}: {'; '.join(answer.get('message', []))}")
    table: Table = ({}, {}, {})
    for series in answer["Results"]["series"]:
        if series["seriesID"] != SERIES:
            continue
        for row in series["data"]:
            notes = [n for n in row.get("footnotes", []) if n]
            code = notes[0].get("code", "") if notes else ""
            text = notes[0].get("text", "") if notes else ""
            add(table, row["year"], row["period"], row["value"].strip(), FOOTNOTES.get(code) or text or code)
    return table


def revisions(old: dict, monthly: dict[str, float], annual: dict[str, float]) -> list[str]:
    """Published values that a new file changes."""
    changed = []
    for kind, new in (("monthly", monthly), ("annual", annual)):
        for key, value in sorted(new.items()):
            before = old.get(kind, {}).get(key)
            if before is not None and before != value:
                changed.append(f"{key}: {before} became {value}")
    return changed


def omissions(old: dict, monthly: dict[str, float], annual: dict[str, float], unavailable: dict[str, str]) -> list[str]:
    """Shipped months and annual averages the new files leave out. A month
    BLS now marks unavailable counts as present."""
    missing = [f"{key}: in the shipped table but in none of the new files"
               for key in sorted(old.get("monthly", {})) if key not in monthly and key not in unavailable]
    missing += [f"annual {key}: in the shipped table but in none of the new files"
                for key in sorted(old.get("annual", {})) if key not in annual]
    return missing


def main(argv: list[str]) -> int:
    files = [a for a in argv if not a.startswith("--")]
    if "--checked" in argv:
        checked = argv[argv.index("--checked") + 1]
        files.remove(checked)
    else:
        checked = None
    if not files or not checked:
        print(__doc__.strip().splitlines()[3])
        return 2
    monthly, annual, unavailable = {}, {}, {}
    sources = set()
    for name in files:
        text = Path(name).read_text(encoding="utf-8")
        api = text.lstrip().startswith("{")
        sources.add("api" if api else "flat")
        part = read_api(text) if api else read_flat(text)
        monthly.update(part[0])
        annual.update(part[1])
        unavailable.update(part[2])
    for month in monthly:
        unavailable.pop(month, None)
    if not monthly:
        print(f"No {SERIES} rows in {', '.join(files)}.")
        return 1
    if OUT.exists():
        shipped = json.loads(OUT.read_text(encoding="utf-8"))["rules"][0]
        changed = revisions(shipped, monthly, annual)
        if changed:
            print("Published values changed, so nothing was written:\n  " + "\n  ".join(changed))
            return 1
        missing = omissions(shipped, monthly, annual, unavailable)
        if missing:
            print("The new files leave out shipped figures, so nothing was written; save every ten-year "
                  "answer from 1913:\n  " + "\n  ".join(missing[:20]) + (f"\n  ... {len(missing) - 20} more" if len(missing) > 20 else ""))
            return 1
    first, last = min(monthly), max(monthly)
    end_year, end_month = map(int, last.split("-"))
    following = date(end_year + (end_month == 12), end_month % 12 + 1, 1)
    cite = ("U.S. Bureau of Labor Statistics, Consumer Price Index, series CUUR0000SA0 (public domain), "
            + ("public data API" if sources == {"api"} else
               "flat file cu.data.1.AllItems" if sources == {"flat"} else
               "flat file cu.data.1.AllItems and public data API"))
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
            "source": {"cite": cite, "url": API_URL if sources == {"api"} else FLAT_URL},
            "unavailable": dict(sorted(unavailable.items())),
            "annual": dict(sorted(annual.items())),
            "monthly": dict(sorted(monthly.items())),
        }],
    }
    OUT.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(monthly)} months {first} to {last}, "
          f"{len(annual)} annual averages, {len(unavailable)} unavailable")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
