#!/usr/bin/env python3
"""Builds the travel skill's airport and country tables from local copies of
their public sources. It reads no network; fetch the inputs first.

  tools/build-travel-data.py --ourairports <checkout of davidmegginson/ourairports-data> \
      --state-info <CountryTravelInformation.json> --state-advisories <TravelAdvisories.json> \
      --fcdo-index <foreign-travel-advice.json> --canada <index-updated.json>

Inputs:
  OurAirports data (public domain): airports.csv and countries.csv from
    https://github.com/davidmegginson/ourairports-data
  US State Department consular data (US government work):
    https://cadataapi.state.gov/api/CountryTravelInformation
    https://cadataapi.state.gov/api/TravelAdvisories
  UK FCDO travel advice index (Open Government Licence v3.0):
    https://www.gov.uk/api/content/foreign-travel-advice
  Canada travel advice index (Open Government Licence - Canada):
    https://data.international.gc.ca/travel-voyage/index-updated.json

Writes skills/travel/references/data/airports.csv and countries.json. The
State Department and FCDO name countries in their own way, so names are
matched after normalising, with the overrides below for names that differ.
Unmatched names are printed; check them before committing.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
import unicodedata
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "skills" / "travel" / "references" / "data"

# State Department country name -> ISO 3166-1 alpha-2, where names differ.
STATE_OVERRIDES = {
    "BonaireSintEustatiusandSaba": "BQ", "FrenchWestIndies": "GP MQ BL MF", "Burma": "MM", "CaboVerde": "CV",
    "AntiguaandBarbuda": "AG", "BosniaandHerzegovina": "BA", "TrinidadandTobago": "TT", "FrenchGuiana": "GF",
    "RepublicoftheCongo": "CG", "DemocraticRepublicoftheCongoDRC": "CD", "CotedIvoire": "CI",
    "Czechia": "CZ", "FederatedStatesOfMicronesia": "FM", "TheGambia": "GM", "HongKong": "HK",
    "IsraeltheWestBankandGaza": "IL", "KoreaDemocraticPeoplesRepublicof": "KP", "SouthKorea": "KR",
    "Laos": "LA", "Macau": "MO", "Macedonia": "MK", "Moldova": "MD", "RussianFederation": "RU",
    "SyrianArabRepublic": "SY", "Turkey": "TR", "Vietnam": "VN", "Brunei": "BN", "Iran": "IR",
    "Bolivia": "BO", "Venezuela": "VE", "Tanzania": "TZ", "Eswatini": "SZ", "Kosovo": "XK",
    "Timor-Leste": "TL", "SaoTomeandPrincipe": "ST", "SaintKittsandNevis": "KN", "SaintLucia": "LC",
    "SaintVincentandtheGrenadines": "VC", "BritishVirginIslands": "VG", "Curacao": "CW",
    "SintMaarten": "SX", "TurksandCaicosIslands": "TC", "Bahamas": "BS",
}
# FCDO country slug -> ISO alpha-2, where names differ.
FCDO_OVERRIDES = {
    "the-gambia": "GM", "democratic-republic-of-the-congo": "CD", "congo": "CG", "cote-d-ivoire": "CI",
    "czech-republic": "CZ", "north-korea": "KP", "south-korea": "KR", "laos": "LA", "macao": "MO",
    "north-macedonia": "MK", "moldova": "MD", "russia": "RU", "syria": "SY", "turkey": "TR",
    "vietnam": "VN", "brunei": "BN", "iran": "IR", "bolivia": "BO", "venezuela": "VE", "tanzania": "TZ",
    "eswatini": "SZ", "kosovo": "XK", "timor-leste": "TL", "sao-tome-and-principe": "ST",
    "st-kitts-and-nevis": "KN", "st-lucia": "LC", "st-vincent-and-the-grenadines": "VC",
    "british-virgin-islands": "VG", "curacao": "CW", "st-maarten": "SX", "turks-and-caicos-islands": "TC",
    "bahamas": "BS", "cape-verde": "CV", "myanmar": "MM", "micronesia": "FM", "usa": "US",
    "palestine": "PS", "the-occupied-palestinian-territories": "PS", "hong-kong": "HK", "taiwan": "TW",
    "bonaire-st-eustatius-saba": "BQ", "st-helena-ascension-and-tristan-da-cunha": "SH",
    "st-pierre-and-miquelon": "PM", "st-barthelemy": "BL", "st-martin": "MF", "pitcairn-island": "PN",
    "south-georgia-and-the-south-sandwich-islands": "GS", "british-indian-ocean-territory": "IO",
    "british-antarctic-territory": "AQ", "falkland-islands": "FK", "wallis-and-futuna": "WF",
    "united-arab-emirates": "AE", "ireland": "IE", "netherlands": "NL", "philippines": "PH",
    "central-african-republic": "CF", "dominican-republic": "DO", "united-states": "US",
    "czechia": "CZ", "federated-states-of-micronesia": "FM", "western-sahara": "EH",
    "st-martin-and-st-barthelemy": "MF BL", "antarctica-british-antarctic-territory": "AQ",
    "cook-islands-tokelau-and-niue": "CK TK NU",
}


def norm(text: str) -> str:
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    text = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", text).lower()
    text = re.sub(r"\b(the|and|of|republic|islands?)\b", " ", text)
    return re.sub(r"[^a-z]", "", text)


def git_commit(path: Path) -> str:
    try:
        return subprocess.run(["git", "-C", str(path), "log", "-1", "--format=%H %cs"], capture_output=True,
                              text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ourairports", required=True, type=Path)
    ap.add_argument("--state-info", required=True, type=Path)
    ap.add_argument("--state-advisories", required=True, type=Path)
    ap.add_argument("--fcdo-index", required=True, type=Path)
    ap.add_argument("--canada", required=True, type=Path)
    args = ap.parse_args(argv)

    # Airports: every airport with an IATA code that is large, medium or has
    # scheduled service. Only the fields the distance and scope tests need.
    rows = []
    with open(args.ourairports / "airports.csv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            code = row["iata_code"].strip().upper()
            if not re.fullmatch(r"[A-Z]{3}", code) or row["type"] == "closed":
                continue
            if row["type"] not in ("large_airport", "medium_airport") and row["scheduled_service"] != "yes":
                continue
            name = re.sub(r"\s+", " ", row["name"]).strip()
            city = re.sub(r"\s+", " ", row["municipality"]).strip()
            rows.append((code, name, city, row["iso_country"], round(float(row["latitude_deg"]), 4),
                         round(float(row["longitude_deg"]), 4)))
    rows.sort()
    with open(OUT / "airports.csv", "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["iata", "name", "city", "country", "lat", "lon"])
        writer.writerows(rows)

    names = {}
    with open(args.ourairports / "countries.csv", encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            names[row["code"]] = row["name"]
    by_norm = {norm(name): code for code, name in names.items()}

    countries: dict[str, dict] = {code: {"name": name} for code, name in names.items()}
    unmatched = []
    for item in json.loads(args.state_info.read_text(encoding="utf-8")):
        area, tag = item["geopoliticalarea"].strip(), item["tag"]
        isos = (STATE_OVERRIDES.get(area) or by_norm.get(norm(area)) or "").split()
        if not isos:
            unmatched.append(f"state info: {area} ({tag})")
        for iso in isos:
            countries.setdefault(iso, {"name": area})["us"] = tag
    advisory_codes = set()
    for item in json.loads(args.state_advisories.read_text(encoding="utf-8")):
        advisory_codes.update(item.get("Category") or [])
    for iso, entry in countries.items():
        if entry.get("us") and entry["us"] not in advisory_codes:
            entry["us_no_advisory"] = True
    fcdo = json.loads(args.fcdo_index.read_text(encoding="utf-8"))
    for child in fcdo["links"]["children"]:
        slug, name = child["details"]["country"]["slug"], child["details"]["country"]["name"]
        isos = (FCDO_OVERRIDES.get(slug) or by_norm.get(norm(name)) or "").split()
        if not isos:
            unmatched.append(f"fcdo: {name} ({slug})")
        for iso in isos:
            countries.setdefault(iso, {"name": name})["uk"] = slug
    canada = json.loads(args.canada.read_text(encoding="utf-8"))["data"]
    for iso, entry in canada.items():
        # The feed also carries a few regional keys (for example the Azores);
        # only country codes are kept.
        if iso in countries:
            countries[iso]["ca"] = entry["eng"]["url-slug"]
        else:
            unmatched.append(f"canada: {iso} ({entry['eng']['name']}), left out")

    data = {
        "about": "Country codes for the advisory and entry sources: ISO 3166-1 alpha-2 keys and names "
                 "from OurAirports; 'us' is the State Department's own code, 'uk' the FCDO page slug, "
                 "'ca' the travel.gc.ca page slug.",
        "built": date.today().isoformat(),
        "sources": {
            "ourairports": f"https://github.com/davidmegginson/ourairports-data {git_commit(args.ourairports)} (public domain)",
            "us": "https://cadataapi.state.gov/api/CountryTravelInformation (US government work)",
            "uk": "https://www.gov.uk/api/content/foreign-travel-advice (Open Government Licence v3.0)",
            "ca": "https://data.international.gc.ca/travel-voyage/index-updated.json (Open Government Licence - Canada)",
        },
        "countries": {code: countries[code] for code in sorted(countries)},
    }
    (OUT / "countries.json").write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"airports.csv: {len(rows)} airports; countries.json: {len(countries)} countries")
    for line in unmatched:
        print(f"unmatched {line}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
