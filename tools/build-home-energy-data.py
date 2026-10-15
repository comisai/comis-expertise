#!/usr/bin/env python3
"""Builds the home-energy skill's generated data files.

  tools/build-home-energy-data.py --ra <checkout> --estar <pdf> --eia <html>
      [--heat <checkout>] [--checked YYYY-MM-DD] [--until YYYY-MM-DD]

--ra     a checkout of Rewiring America's incentive data
         (https://github.com/rewiringamerica/api.rewiringamerica.org,
         Apache License 2.0). Writes references/data/incentives/<ST>.json:
         each state's incentives, programs, authorities, income limits and
         relationships, reshaped into dated rule files.
--estar  the ENERGY STAR "County-Level Design Temperature Reference Guide"
         (2015-06-24), a US government work. Needs pypdf. Writes
         references/data/design-temps.json.
--heat   optional: a checkout of Code for Boston's home-energy-analysis-tool
         (MIT). Its design_temp/design_temp_by_county.csv, made from the same
         guide, is compared value by value and any difference stops the build.
--eia    a saved copy of EIA Electric Power Monthly Table 5.6.B (residential
         price by state, year to date). Writes references/data/prices.json.

Hand-written files (federal.json, state-programs.json, constants.json) are
not touched. This tool is not part of the skill and is not imported into
Comis.
"""

from __future__ import annotations

import argparse
import calendar
import csv
import html
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "skills" / "home-energy" / "references" / "data"
RA_URL = "https://github.com/rewiringamerica/api.rewiringamerica.org"
ESTAR_URL = ("https://www.energystar.gov/ia/partners/bldrs_lenders_raters/downloads/"
             "County%20Level%20Design%20Temperature%20Reference%20Guide%20-%202015-06-24.pdf")
EIA_URL = "https://www.eia.gov/electricity/monthly/epm_table_grapher.php?t=epmt_5_06_b"

STATES = {
    "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California", "CO": "Colorado",
    "CT": "Connecticut", "DE": "Delaware", "DC": "District of Columbia", "FL": "Florida", "GA": "Georgia",
    "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois", "IN": "Indiana", "IA": "Iowa", "KS": "Kansas",
    "KY": "Kentucky", "LA": "Louisiana", "ME": "Maine", "MD": "Maryland", "MA": "Massachusetts",
    "MI": "Michigan", "MN": "Minnesota", "MS": "Mississippi", "MO": "Missouri", "MT": "Montana",
    "NE": "Nebraska", "NV": "Nevada", "NH": "New Hampshire", "NJ": "New Jersey", "NM": "New Mexico",
    "NY": "New York", "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio", "OK": "Oklahoma",
    "OR": "Oregon", "PA": "Pennsylvania", "RI": "Rhode Island", "SC": "South Carolina", "SD": "South Dakota",
    "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont", "VA": "Virginia", "WA": "Washington",
    "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming",
}
BY_NAME = {name: code for code, name in STATES.items()}


# ── Rewiring America ─────────────────────────────────────────────────────

def first_day(value: str | None) -> str | None:
    """The first day of an RA period: a year, half, quarter, month or day."""
    if not value:
        return None
    value = str(value)
    if re.fullmatch(r"\d{4}", value):
        return f"{value}-01-01"
    if m := re.fullmatch(r"(\d{4})([HQ])([1-4])", value):
        months = {"H": 6, "Q": 3}[m.group(2)]
        return f"{m.group(1)}-{(int(m.group(3)) - 1) * months + 1:02d}-01"
    if re.fullmatch(r"\d{4}-\d{2}", value):
        return f"{value}-01"
    return clamp(value)


def last_day(value: str | None) -> str | None:
    """The last day of an RA period, as RA's lastDayOf computes it."""
    if not value:
        return None
    value = str(value)
    if re.fullmatch(r"\d{4}", value):
        return f"{value}-12-31"
    if m := re.fullmatch(r"(\d{4})([HQ])([1-4])", value):
        months = {"H": 6, "Q": 3}[m.group(2)]
        month = int(m.group(3)) * months
        return f"{m.group(1)}-{month:02d}-{calendar.monthrange(int(m.group(1)), month)[1]:02d}"
    if re.fullmatch(r"\d{4}-\d{2}", value):
        year, month = map(int, value.split("-"))
        return f"{value}-{calendar.monthrange(year, month)[1]:02d}"
    return clamp(value)


def clamp(value: str) -> str:
    """A day the month lacks (RA's format allows 2024-09-31) becomes its last day."""
    year, month, day = map(int, value[:10].split("-"))
    return date(year, month, min(day, calendar.monthrange(year, month)[1])).isoformat()


def load_geographies(ra: Path) -> dict[int, dict]:
    csv.field_size_limit(1 << 30)
    out = {}
    with open(ra / "scripts" / "data" / "geographies.csv", newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            out[int(row["id"])] = {"key": row["key"], "type": row["type"], "name": row["name"],
                                   "state": row["state"], "fips": row["county_fips"]}
    return out


def describe_area(ids: list[int], geos: dict[int, dict]) -> dict:
    """Where an authority or geo group applies, in names the owner knows."""
    area: dict = {}
    for gid in ids:
        geo = geos.get(gid)
        if not geo:
            continue
        if geo["type"] == "state":
            area["statewide"] = True
        elif geo["type"] == "county":
            area.setdefault("counties", []).append(geo["name"])
        elif geo["type"] in ("electric_territory", "gas_territory"):
            kind = "utilities" if geo["type"] == "electric_territory" else "gas_utilities"
            area.setdefault(kind, []).append(geo["key"] or geo["name"])
        else:
            area.setdefault("places", []).append(geo["name"])
    return {k: (sorted(set(v)) if isinstance(v, list) else v) for k, v in area.items()}


def build_state(ra: Path, code: str, geos, thresholds, geo_groups, commit, commit_date, checked, until):
    folder = ra / "data" / code
    incentives = json.loads((folder / "incentives.json").read_text(encoding="utf-8"))
    programs = json.loads((folder / "programs.json").read_text(encoding="utf-8"))
    authorities = json.loads((folder / "authorities.json").read_text(encoding="utf-8"))
    rel_path = folder / "incentive_relationships.json"
    relationships = json.loads(rel_path.read_text(encoding="utf-8")) if rel_path.exists() else {}

    auth_out = {}
    for kind, entries in authorities.items():
        for key, value in entries.items():
            auth_out[key] = {"name": value["name"], "type": kind,
                             "area": describe_area(value.get("geography_ids", []), geos)}
    prog_out = {}
    for key, value in programs.items():
        prog_out[key] = {"name": value["name"]["en"].strip(), "url": (value.get("url") or {}).get("en", "").strip(),
                         "authority": value.get("authority"), "authority_type": value.get("authority_type")}
    rules, used_thresholds, used_groups = [], set(), set()
    for record in incentives:
        end = last_day(record.get("end_date"))
        if end and end < commit_date:
            continue  # ended before the snapshot; it cannot apply in the window
        program = prog_out.get(record["program"], {})
        rule = {"id": record["id"], "in_force_from": first_day(record.get("start_date")), "in_force_until": end,
                "program": record["program"], "items": record["items"], "owner_status": record["owner_status"],
                "payment_methods": record["payment_methods"], "amount": record["amount"],
                "text": record["short_description"]["en"].strip(),
                "source": {"cite": (program.get("name") or record["program"]).strip(),
                           "url": ((record.get("url") or {}).get("en") or program.get("url", "")).strip()}}
        if record.get("low_income"):
            rule["low_income"] = record["low_income"]
            used_thresholds.add(record["low_income"])
        if record.get("paused"):
            rule["paused"] = True
        if record.get("eligible_geo_group"):
            rule["eligible_geo_group"] = record["eligible_geo_group"]
            used_groups.add(record["eligible_geo_group"])
        rules.append(rule)
    keep = {r["id"] for r in rules}
    rel_out = {}
    for kind, entries in relationships.items():
        if isinstance(entries, list):  # combinations: [{"ids": [...], "max_value": n}]
            kept = [e for e in entries if any(i in keep for i in e.get("ids", []))]
        else:  # exclusions and prerequisites, keyed by incentive id
            kept = {k: v for k, v in entries.items() if k in keep}
        if kept:
            rel_out[kind] = kept
    counties = {g["name"]: g["fips"] for g in geos.values() if g["state"] == code and g["type"] == "county"}
    groups = {}
    for key in sorted(used_groups):
        group = (geo_groups.get(code) or {}).get(key, {})
        groups[key] = {"description": group.get("description", ""),
                       "area": describe_area(group.get("geographies", []), geos)}
    return {
        "about": (f"Rewiring America incentive data for {STATES[code]}, reshaped for the home-energy skill from "
                  f"{RA_URL} at commit {commit[:12]} ({commit_date}). Apache License 2.0; changed: fields "
                  "renamed, Spanish text dropped, incentives that ended before the snapshot removed, areas "
                  "resolved to names. Amounts and eligibility change weekly upstream: confirm at the link."),
        "checked": checked,
        "covers": {"from": commit_date, "until": until},
        "snapshot": {"source": RA_URL, "commit": commit, "date": commit_date, "license": "Apache-2.0"},
        "authorities": dict(sorted(auth_out.items())),
        "programs": dict(sorted(prog_out.items())),
        "income_limits": {k: thresholds[k] for k in sorted(used_thresholds) if k in thresholds},
        "geo_groups": groups,
        "counties": dict(sorted(counties.items())),
        "relationships": rel_out,
        "rules": rules,
    }


def write_rules(path: Path, data: dict) -> None:
    """JSON with one rule per line, so a reviewer can read and diff it."""
    head = {k: v for k, v in data.items() if k != "rules"}
    text = json.dumps(head, ensure_ascii=False, indent=1)[:-2]
    lines = [json.dumps(rule, ensure_ascii=False, separators=(",", ":")) for rule in data["rules"]]
    text += ',\n "rules": [\n' + ",\n".join(lines) + "\n ]\n}\n"
    path.write_text(text, encoding="utf-8")


def build_ra(ra: Path, checked: str, until: str) -> None:
    commit = subprocess.run(["git", "-C", str(ra), "log", "-1", "--format=%H"], capture_output=True,
                            text=True, check=True).stdout.strip()
    commit_date = subprocess.run(["git", "-C", str(ra), "log", "-1", "--format=%cs"], capture_output=True,
                                 text=True, check=True).stdout.strip()
    geos = load_geographies(ra)
    thresholds = json.loads((ra / "data" / "low_income_thresholds.json").read_text(encoding="utf-8"))
    geo_groups = json.loads((ra / "data" / "geo_groups.json").read_text(encoding="utf-8"))
    poverty = json.loads((ra / "data" / "federal_poverty_levels.json").read_text(encoding="utf-8"))
    folder = OUT / "incentives"
    folder.mkdir(parents=True, exist_ok=True)
    counts = {}
    for code in sorted(STATES):
        data = build_state(ra, code, geos, thresholds, geo_groups, commit, commit_date, checked, until)
        write_rules(folder / f"{code}.json", data)
        counts[code] = len(data["rules"])
    common = {
        "about": "Shared tables for the incentive files, from the same Rewiring America snapshot.",
        "snapshot": {"source": RA_URL, "commit": commit, "date": commit_date, "license": "Apache-2.0"},
        "poverty_levels": {"about": "HHS poverty guidelines as carried in the snapshot (2025 figures), used "
                                    "only for incentives whose income limit is a percent of the poverty level.",
                           "source": f"{RA_URL}/blob/{commit[:12]}/data/federal_poverty_levels.json",
                           "tables": poverty},
        "rules_per_state": counts,
    }
    (folder / "common.json").write_text(json.dumps(common, indent=1) + "\n", encoding="utf-8")
    print(f"incentives: {sum(counts.values())} rules in {len(counts)} files, snapshot {commit[:12]} {commit_date}")


# ── ENERGY STAR design temperatures ──────────────────────────────────────

def build_estar(pdf: Path, heat: Path | None, checked: str) -> None:
    from pypdf import PdfReader

    text = "\n".join(page.extract_text() or "" for page in PdfReader(str(pdf)).pages)
    names = sorted(map(re.escape, STATES.values()), key=len, reverse=True)
    row = re.compile(r"^\s*(" + "|".join(names) + r")\s+([A-Za-z][A-Za-z \-.']*?)\s+(-?\d+)\s+(-?\d+)\s+(\d+(?:\.\d+)?)\b")
    lines, merged = text.splitlines(), []
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        # A long county name wraps: "Alaska" / "Anchorage" / "Municipality 72 -14 ...".
        if line in STATES.values() and i + 2 < len(lines) and not row.match(lines[i + 1]):
            merged.append(f"{line} {lines[i + 1].strip()} {lines[i + 2].strip()}")
            i += 3
            continue
        merged.append(line)
        i += 1
    table: dict[str, dict[str, list[int]]] = {}
    for line in merged:
        if m := row.match(line):
            table.setdefault(BY_NAME[m.group(1)], {})[m.group(2).strip()] = [int(m.group(4)), int(m.group(3))]
    total = sum(map(len, table.values()))
    if total != 3142:
        sys.exit(f"design temperatures: parsed {total} counties, the guide lists 3142")
    if heat:
        with open(heat / "design_temp" / "design_temp_by_county.csv", newline="", encoding="utf-8") as handle:
            for r in csv.DictReader(handle):
                mine = table[BY_NAME[r["state"]]].get(r["county"])
                if not mine or mine[0] != int(r["design_temp"]):
                    sys.exit(f"design temperatures differ from HEAT for {r['county']}, {r['state']}")
        print("design temperatures: all 3142 heating values match HEAT's CSV")
    out = {
        "about": ("Outdoor design temperatures by county: [99% heating, 1% cooling] in degrees F. From the ENERGY "
                  "STAR Certified Homes County-Level Design Temperature Reference Guide (EPA, 2015-06-24), whose "
                  "values come from the ASHRAE 2013 Handbook of Fundamentals and ACCA Manual J 8th edition design "
                  "conditions; a US government work. Where several weather stations fall in a county, the guide "
                  "takes the lowest heating value."),
        "source": {"cite": "ENERGY STAR Certified Homes County-Level Design Temperature Reference Guide, 2015-06-24",
                   "url": ESTAR_URL},
        "checked": checked,
        "states": {code: dict(sorted(table[code].items())) for code in sorted(table)},
    }
    head = json.dumps({k: v for k, v in out.items() if k != "states"}, ensure_ascii=False, indent=1)[:-2]
    lines = [f' "{code}": ' + json.dumps(temps, separators=(",", ":")) for code, temps in out["states"].items()]
    (OUT / "design-temps.json").write_text(head + ',\n "states": {\n' + ",\n".join(lines) + "\n }\n}\n",
                                           encoding="utf-8")
    print(f"design temperatures: {total} counties")


# ── EIA prices ───────────────────────────────────────────────────────────

def build_eia(page: Path, checked: str) -> None:
    raw = page.read_text(encoding="utf-8", errors="replace")
    raw = re.sub(r"(?s)<script.*?</script>|<style.*?</style>", " ", raw)
    text = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", raw)))
    released = re.search(r"Release Date:\s*([A-Za-z]+ \d+, \d{4})", text)
    title = re.search(r"Table 5\.6\.B\..*?\(Cents per Kilowatthour\)", text)
    prices = {}
    for name, code in sorted(BY_NAME.items(), key=lambda kv: -len(kv[0])):
        m = re.search(r"(?<![A-Za-z])" + re.escape(name) + r" (\d+\.\d+) (\d+\.\d+) ", text)
        if m and code not in prices:
            prices[code] = {"latest": float(m.group(1)), "year_before": float(m.group(2))}
    us = re.search(r"U\.S\. Total (\d+\.\d+) (\d+\.\d+) ", text)
    if len(prices) != 51 or not us or not released or not title:
        sys.exit(f"EIA table: found {len(prices)} states; is this Table 5.6.B?")
    period = re.search(r"Year-to-Date through (\w+ \d{4})", title.group())
    out = {
        "about": ("Average residential electricity price by state, cents per kWh, from EIA Electric Power "
                  f"Monthly Table 5.6.B (year to date through {period.group(1)}; 'year_before' is the same months "
                  "a year earlier). Preliminary EIA estimates. A default only: the owner's bill gives the real rate."),
        "source": {"cite": f"EIA, Electric Power Monthly, {title.group().strip()}, released {released.group(1)}",
                   "url": EIA_URL},
        "period": f"year to date through {period.group(1)}",
        "released": released.group(1),
        "checked": checked,
        "unit": "cents per kWh",
        "us": {"latest": float(us.group(1)), "year_before": float(us.group(2))},
        "states": dict(sorted(prices.items())),
    }
    (OUT / "prices.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(f"prices: 51 states, {out['period']}, released {out['released']}")


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description="Build the home-energy skill's generated data files.")
    p.add_argument("--ra", type=Path)
    p.add_argument("--estar", type=Path)
    p.add_argument("--heat", type=Path)
    p.add_argument("--eia", type=Path)
    p.add_argument("--checked", default=date.today().isoformat())
    p.add_argument("--until", default="2026-12-31", help="the last day the incentive snapshot is used")
    args = p.parse_args(argv)
    if not (args.ra or args.estar or args.eia):
        p.error("give --ra, --estar or --eia")
    OUT.mkdir(parents=True, exist_ok=True)
    if args.ra:
        build_ra(args.ra, args.checked, args.until)
    if args.estar:
        build_estar(args.estar, args.heat, args.checked)
    if args.eia:
        build_eia(args.eia, args.checked)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
