#!/usr/bin/env python3
"""Builds skills/health-appeals/references/data/states.json from Fight Health
Insurance's static/state_help.json.

Fight Health Insurance (https://github.com/fighthealthinsurance/fighthealthinsurance)
is licensed under the Apache License 2.0. This tool reshapes its state data
(names, phone numbers and addresses of state regulators and help programs),
drops fields the skill does not use, and applies the corrections listed in
CORRECTIONS below, each checked against the agency's own site. The output is
a changed version of that file; NOTICE says so.

Usage: tools/build-health-appeals-data.py <path to state_help.json> <commit>
It reads only the file it is given and writes only the states.json file.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "skills" / "health-appeals" / "references" / "data" / "states.json"
SOURCE_URL = "https://github.com/fighthealthinsurance/fighthealthinsurance"

# Corrections checked on the agency's own site. Keys are state codes; each
# value maps a dotted field path to the corrected value and the page that
# shows it.
CORRECTIONS: dict[str, dict[str, tuple[object, str]]] = {
    "IL": {"consumer_help": ({"name": "Illinois Department of Insurance, Office of Consumer Health Insurance",
                              "phone": "877-527-9431", "url": "https://idoi.illinois.gov/aboutus/contactus.html"},
                             "https://idoi.illinois.gov/aboutus/contactus.html")},
    "NY": {"external_review.phone": ("800-400-8882", "https://www.dfs.ny.gov/complaints/file_external_appeal")},
    "CA": {"external_review.phone": ("888-466-2219",
                                     "https://www.dmhc.ca.gov/Portals/0/Docs/HC/IMRFactSheet-Accessible.pdf")},
}

# Phone numbers confirmed unchanged on the agency's own site on 2026-10-15.
CONFIRMED = {
    "CA": "insurance_department.consumer_line", "NY": "insurance_department.consumer_line",
    "TX": "insurance_department.consumer_line", "FL": "insurance_department.consumer_line",
    "PA": "insurance_department.consumer_line", "OH": "insurance_department.consumer_line",
    "WA": "insurance_department.consumer_line", "IL": "insurance_department.consumer_line",
}

# State external review filing windows for insured and individual plans,
# each read on the state's statute or insurance department page on
# 2026-10-15. A state missing here falls back to the federal floor of four
# months, which state processes must meet (45 CFR 147.136(c)(2)(vi)).
EXTERNAL_REVIEW_WINDOWS: dict[str, tuple[dict, str]] = {
    "CA": ({"months": 6}, "Cal. Health and Safety Code 1374.30(k); Cal. Insurance Code 10169(k)"),
    "NY": ({"months": 4}, "https://www.dfs.ny.gov/complaints/file_external_appeal"),
    "IL": ({"months": 4}, "https://idoi.illinois.gov/consumers/file-an-external-review.html"),
    "PA": ({"months": 4}, "https://www.pa.gov/services/insurance/request-a-review-if-your-health-insurance-denied-a-treatment-medication-or-service"),
    "NJ": ({"months": 4}, "https://www.nj.gov/dobi/division_insurance/managedcare/umappeal.htm"),
    "OH": ({"days": 180}, "Ohio Department of Insurance, External Review Procedures Summary"),
    "NC": ({"days": 120}, "https://www.ncdoi.gov/consumers/health-insurance/health-claim-denied/request-external-review"),
    "MI": ({"days": 127}, "https://www.michigan.gov/difs/consumers/insurance/health-insurance/individual/appealing"),
}

# The external review route for individual and fully insured group plans in
# each state, from the CMS list of state external review processes. Filled
# from that list; a state missing here shows no route, never a guess.
HHS_OR_IRO = ("AL", "FL", "GA", "TX", "WI")
STATE_PROCESS = ("AK", "AZ", "AR", "CA", "CO", "CT", "DE", "DC", "HI", "ID", "IL", "IA", "IN", "KS", "KY", "LA",
                 "ME", "MD", "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ", "NM", "NY", "NC", "ND",
                 "OH", "OK", "OR", "PA", "RI", "SC", "SD", "TN", "UT", "VT", "VA", "WA", "WV", "WY")
EXTERNAL_REVIEW_ROUTES: dict[str, str] = {
    **{code: "state process for insured and individual plans" for code in STATE_PROCESS},
    **{code: ("CMS lists no qualifying state process: insurers use the HHS-administered federal process or "
              "contract with accredited reviewers; the state may still run a review for some plans")
       for code in HHS_OR_IRO},
}
EXTERNAL_REVIEW_SOURCE = ("CMS, State external review processes table (updated 2024-07-09, page modified "
                          "2026-08-14), https://www.cms.gov/cciio/resources/files/external_appeals; "
                          "Arizona's process applies from 2025-01-01. Self-funded employer plans use the "
                          "federal process unless the state opens its process to them.")


def contact(name, phone=None, url=None, **extra) -> dict:
    row = {"name": name, "phone": phone or "", "url": url or ""}
    row.update({k: v for k, v in extra.items() if v})
    return row


def reshape(entry: dict) -> dict:
    dept = entry["insurance_department"]
    help_ = entry["consumer_assistance"]
    medicaid = entry["medicaid"]
    ombudsman = medicaid.get("managed_care_ombudsman") or None
    review = entry.get("external_review") or {}
    return {
        "name": entry["name"],
        "insurance_department": contact(dept["name"], dept.get("phone"), dept.get("url"),
                                        consumer_line=dept.get("consumer_line"),
                                        complaint_url=dept.get("complaint_url")),
        "consumer_help": contact(help_["cap_name"], help_.get("cap_phone"), help_.get("cap_url")),
        "medicare_counseling": contact(help_["ship_name"], help_.get("ship_phone"), help_.get("ship_url")),
        "medicaid": contact(medicaid["agency_name"], medicaid.get("agency_phone"), medicaid.get("agency_url")),
        "medicaid_ombudsman": (contact(ombudsman["name"], ombudsman.get("phone"), ombudsman.get("url"))
                               if ombudsman else None),
        "external_review": {"state_program": bool(review.get("available")), "url": review.get("info_url") or ""},
        "more": [contact(r["name"], r.get("phone"), r.get("url"), about=r.get("description"))
                 for r in entry.get("additional_resources") or []],
    }


def apply(state: dict, path: str, value) -> None:
    *parents, last = path.split(".")
    target = state
    for part in parents:
        target = target[part]
    target[last] = value


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.strip().splitlines()[-2])
        return 2
    source = json.loads(Path(argv[0]).read_text(encoding="utf-8"))
    national = source["national"]
    states = {}
    for slug, entry in source.items():
        if slug == "national":
            continue
        code = entry["abbreviation"]
        state = reshape(entry)
        for path, (value, page) in CORRECTIONS.get(code, {}).items():
            apply(state, path, value)
            state.setdefault("corrected", []).append({"field": path, "checked_at": page})
        if code in EXTERNAL_REVIEW_ROUTES:
            state["external_review"]["route"] = EXTERNAL_REVIEW_ROUTES[code]
        if code in CONFIRMED:
            state["confirmed"] = {"field": CONFIRMED[code], "on": "2026-10-15"}
        if code in EXTERNAL_REVIEW_WINDOWS:
            window, page = EXTERNAL_REVIEW_WINDOWS[code]
            state["external_review"]["window"] = {**window, "source": page, "checked": "2026-10-15"}
        states[code] = state
    data = {
        "about": ("State insurance regulators and consumer help, from Fight Health Insurance's "
                  "static/state_help.json (Apache-2.0), reshaped and corrected where noted. "
                  "Phone numbers and pages change; the agency's own site wins."),
        "source": {"url": SOURCE_URL, "file": "fighthealthinsurance/static/state_help.json",
                   "commit": argv[1], "license": "Apache-2.0"},
        "external_review_routes_source": EXTERNAL_REVIEW_SOURCE,
        "national": {
            "federal": [contact(r["name"], r.get("phone"), r.get("url"), about=r.get("description"))
                        for r in national.get("federal_resources") or []],
            "advocacy": [contact(r["name"], r.get("phone"), r.get("url"), about=r.get("description"))
                         for r in national.get("consumer_advocacy") or []],
            "legal": [contact(r["name"], r.get("phone"), r.get("url"), about=r.get("description"))
                      for r in national.get("legal_resources") or []],
            "specialized": [contact(r["name"], r.get("phone"), r.get("url"), about=r.get("description"))
                            for r in national.get("specialized_assistance") or []],
        },
        "states": dict(sorted(states.items())),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)} with {len(states)} states")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
