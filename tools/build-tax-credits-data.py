#!/usr/bin/env python3
"""Build the tax-credits skill's parameter files from Tax-Calculator.

Reads taxcalc/policy_current_law.json from a local Tax-Calculator checkout
(https://github.com/PSLmodels/Tax-Calculator, public domain in the US and
CC0 elsewhere), takes only the parameters the skill uses, and writes
skills/tax-credits/references/data/params-<year>.json.

Every value is checked against the IRS document that states it, listed in
IRS below. Tax-Calculator does not carry every figure the skill needs (the
saver's credit limits, the EITC end points, the form lines), so those come
from the IRS documents alone. When Tax-Calculator and the IRS disagree, the
IRS value is written and the disagreement is recorded in the file.

    tools/build-tax-credits-data.py --taxcalc <checkout> [--out <dir>]

This tool is not part of the skill and is not imported into Comis.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "skills" / "tax-credits" / "references" / "data"
TAXCALC_URL = "https://github.com/PSLmodels/Tax-Calculator"
TAXCALC_FILE = "taxcalc/policy_current_law.json"
RETRIEVED = "2026-10-15"

KIDS = {0: "0kids", 1: "1kid", 2: "2kids", 3: "3+kids"}
MARS = {"single": "single", "mfj": "mjoint", "mfs": "mseparate", "hoh": "headhh", "qss": "widow"}

# The IRS documents each value is checked against.
DOCUMENTS = {
    2024: {
        "rp-23-34": ("Rev. Proc. 2023-34, inflation adjustments for tax year 2024",
                     "https://www.irs.gov/pub/irs-drop/rp-23-34.pdf"),
        "n-23-75": ("Notice 2023-75, 2024 retirement plan limits (saver's credit AGI limits)",
                    "https://www.irs.gov/pub/irs-drop/n-23-75.pdf"),
        "eitc-tables": ("IRS, Earned income and EITC tables (tax year 2024 table)",
                        "https://www.irs.gov/credits-deductions/individuals/earned-income-tax-credit/"
                        "earned-income-and-earned-income-tax-credit-eitc-tables"),
        "p596": ("Publication 596 (2024), Earned Income Credit, with the 2024 EIC Table",
                 "https://www.irs.gov/pub/irs-prior/p596--2024.pdf"),
        "f1040": ("Form 1040 (2024)", "https://www.irs.gov/pub/irs-prior/f1040--2024.pdf"),
        "f1040s2": ("Schedule 2 (Form 1040) (2024)", "https://www.irs.gov/pub/irs-prior/f1040s2--2024.pdf"),
        "f1040s3": ("Schedule 3 (Form 1040) (2024)", "https://www.irs.gov/pub/irs-prior/f1040s3--2024.pdf"),
        "f1040s8": ("Schedule 8812 (Form 1040) (2024)", "https://www.irs.gov/pub/irs-prior/f1040s8--2024.pdf"),
        "i1040s8": ("Instructions for Schedule 8812 (2024)", "https://www.irs.gov/pub/irs-prior/i1040s8--2024.pdf"),
        "f2441": ("Form 2441 (2024)", "https://www.irs.gov/pub/irs-prior/f2441--2024.pdf"),
        "i2441": ("Instructions for Form 2441 (2024)", "https://www.irs.gov/pub/irs-prior/i2441--2024.pdf"),
        "f8880": ("Form 8880 (2024), with its instructions", "https://www.irs.gov/pub/irs-prior/f8880--2024.pdf"),
        "i8962": ("Instructions for Form 8962 (2024), premium tax credit", "https://www.irs.gov/pub/irs-prior/i8962--2024.pdf"),
        "irc-32": ("26 U.S.C. 32(b)(1), EITC credit and phaseout percentages",
                   "https://www.law.cornell.edu/uscode/text/26/32"),
    },
    2025: {
        "rp-24-40": ("Rev. Proc. 2024-40, inflation adjustments for tax year 2025",
                     "https://www.irs.gov/pub/irs-drop/rp-24-40.pdf"),
        "n-24-80": ("Notice 2024-80, 2025 retirement plan limits (saver's credit AGI limits)",
                    "https://www.irs.gov/pub/irs-drop/n-24-80.pdf"),
        "eitc-tables": ("IRS, Earned income and EITC tables (tax year 2025 table)",
                        "https://www.irs.gov/credits-deductions/individuals/earned-income-tax-credit/"
                        "earned-income-and-earned-income-tax-credit-eitc-tables"),
        "p596": ("Publication 596 (2025), Earned Income Credit, with the 2025 EIC Table",
                 "https://www.irs.gov/pub/irs-prior/p596--2025.pdf"),
        "f1040": ("Form 1040 (2025), which reflects P.L. 119-21",
                  "https://www.irs.gov/pub/irs-prior/f1040--2025.pdf"),
        "f1040s2": ("Schedule 2 (Form 1040) (2025)", "https://www.irs.gov/pub/irs-prior/f1040s2--2025.pdf"),
        "f1040s3": ("Schedule 3 (Form 1040) (2025)", "https://www.irs.gov/pub/irs-prior/f1040s3--2025.pdf"),
        "f1040s8": ("Schedule 8812 (Form 1040) (2025), which reflects P.L. 119-21",
                    "https://www.irs.gov/pub/irs-prior/f1040s8--2025.pdf"),
        "i1040s8": ("Instructions for Schedule 8812 (2025), What's New",
                    "https://www.irs.gov/pub/irs-prior/i1040s8--2025.pdf"),
        "f2441": ("Form 2441 (2025)", "https://www.irs.gov/pub/irs-prior/f2441--2025.pdf"),
        "i2441": ("Instructions for Form 2441 (2025)", "https://www.irs.gov/pub/irs-prior/i2441--2025.pdf"),
        "f8880": ("Form 8880 (2025), with its instructions", "https://www.irs.gov/pub/irs-prior/f8880--2025.pdf"),
        "i8962": ("Instructions for Form 8962 (2025), premium tax credit", "https://www.irs.gov/pub/irs-prior/i8962--2025.pdf"),
        "irc-32": ("26 U.S.C. 32(b)(1), EITC credit and phaseout percentages",
                   "https://www.law.cornell.edu/uscode/text/26/32"),
    },
}

LAW = {
    2024: ("Law in force for 2024 returns. IRS Direct File's fact dictionaries describe this year.",),
    2025: ("Law in force for 2025 returns, including P.L. 119-21 (signed 4 July 2025): the child tax credit "
           "is $2,200 per child, and the filer (or one spouse on a joint return) needs an SSN valid for "
           "employment to claim the child tax credit or the additional child tax credit. The 2025 standard "
           "deduction is the higher P.L. 119-21 amount, not the Rev. Proc. 2024-40 amount it replaced. The "
           "earned income credit, the saver's credit and the care credit are unchanged for 2025.",),
}


def eitc_rows(year):
    """IRS EITC figures by number of children: (max, earned income amount,
    start other, end other, start mfj, end mfj)."""
    return {
        2024: {0: (632, 8260, 10330, 18591, 17250, 25511), 1: (4213, 12390, 22720, 49084, 29640, 56004),
               2: (6960, 17400, 22720, 55768, 29640, 62688), 3: (7830, 17400, 22720, 59899, 29640, 66819)},
        2025: {0: (649, 8490, 10620, 19104, 17730, 26214), 1: (4328, 12730, 23350, 50434, 30470, 57554),
               2: (7152, 17880, 23350, 57310, 30470, 64430), 3: (8046, 17880, 23350, 61555, 30470, 68675)},
    }[year]


def irs_values(year: int) -> dict:
    """Every value the skill uses, as the IRS states it: key -> (value, document, where)."""
    rp = "rp-23-34" if year == 2024 else "rp-24-40"
    notice = "n-23-75" if year == 2024 else "n-24-80"
    v = {}
    for kids, (top, plateau, start, end, start_j, end_j) in eitc_rows(year).items():
        v[f"eitc.max_credit.{kids}"] = (top, rp, "sec. 3.06(1), Maximum Amount of Credit")
        v[f"eitc.earned_income_amount.{kids}"] = (plateau, rp, "sec. 3.06(1), Earned Income Amount")
        v[f"eitc.phase_out_start.other.{kids}"] = (start, rp, "sec. 3.06(1), Threshold Phaseout Amount (all other filing statuses)")
        v[f"eitc.phase_out_end.other.{kids}"] = (end, rp, "sec. 3.06(1), Completed Phaseout Amount (all other filing statuses)")
        v[f"eitc.phase_out_start.mfj.{kids}"] = (start_j, rp, "sec. 3.06(1), Threshold Phaseout Amount (married filing jointly)")
        v[f"eitc.phase_out_end.mfj.{kids}"] = (end_j, rp, "sec. 3.06(1), Completed Phaseout Amount (married filing jointly)")
    for kids, (rate_in, rate_out) in {0: (0.0765, 0.0765), 1: (0.34, 0.1598), 2: (0.40, 0.2106),
                                      3: (0.45, 0.2106)}.items():
        v[f"eitc.phase_in_rate.{kids}"] = (rate_in, "irc-32", "sec. 32(b)(1); reproduces every row of the EIC Table in Pub. 596")
        v[f"eitc.phase_out_rate.{kids}"] = (rate_out, "irc-32", "sec. 32(b)(1); reproduces every row of the EIC Table in Pub. 596")
    v["eitc.investment_income_limit"] = (11600 if year == 2024 else 11950, rp, "sec. 3.06(2), Excessive Investment Income")
    v["eitc.min_age_no_children"] = (25, "p596", "Rule 11, at least age 25 but under age 65")
    v["eitc.max_age_no_children"] = (64, "p596", "Rule 11, at least age 25 but under age 65")
    v["eitc.child_age_under"] = (19, "p596", "Rule 8, Age Test")
    v["eitc.student_age_under"] = (24, "p596", "Rule 8, Age Test")

    v["ctc.per_child"] = (2000 if year == 2024 else 2200, "f1040s8", "line 5")
    v["ctc.per_other_dependent"] = (500, "f1040s8", "line 7")
    v["ctc.refundable_per_child"] = (1700, rp, "sec. 3.05; Schedule 8812 line 16b")
    for status in MARS:
        v[f"ctc.phase_out_start.{status}"] = (400000 if status == "mfj" else 200000, "f1040s8", "line 9")
    v["ctc.phase_out_rate"] = (0.05, "f1040s8", "line 11; the excess over line 9 is first raised to the next $1,000 (line 10)")
    v["ctc.refundable_earned_income_floor"] = (2500, "f1040s8", "line 19")
    v["ctc.refundable_rate"] = (0.15, "f1040s8", "line 20")
    v["ctc.three_child_rule_children"] = (3, "f1040s8", "line 16b test of $5,100 or more, Part II-B")
    v["ctc.child_age_under"] = (17, "i1040s8", "Credits for Qualifying Children, under age 17 at the end of the year")
    v["ctc.filer_ssn_required"] = (year >= 2025, "i1040s8",
                                   "What's New (2025): SSN required to claim the CTC and ACTC" if year >= 2025
                                   else "no filer SSN requirement for the CTC in 2024; the child needs a valid SSN")

    v["cdcc.expense_limit.1"] = (3000, "f2441", "line 3, one qualifying person")
    v["cdcc.expense_limit.2"] = (6000, "f2441", "line 3, two or more qualifying persons")
    v["cdcc.max_rate"] = (0.35, "f2441", "line 8 table, AGI $0 to $15,000")
    v["cdcc.min_rate"] = (0.20, "f2441", "line 8 table, AGI over $43,000")
    v["cdcc.phase_down_start"] = (15000, "f2441", "line 8 table")
    v["cdcc.phase_down_step"] = (2000, "f2441", "line 8 table, one point per $2,000 or part of $2,000")
    v["cdcc.phase_down_rate_per_step"] = (0.01, "f2441", "line 8 table")
    v["cdcc.benefit_exclusion_limit"] = (5000, "f2441", "line 21")
    v["cdcc.benefit_exclusion_limit_mfs"] = (2500, "f2441", "line 21")
    v["cdcc.deemed_monthly_income.1"] = (250, "i2441", "If You or Your Spouse Was a Student or Disabled")
    v["cdcc.deemed_monthly_income.2"] = (500, "i2441", "If You or Your Spouse Was a Student or Disabled")
    v["cdcc.child_age_under"] = (13, "i2441", "Qualifying Person(s), item 1")

    saver = {2024: {"mfj": (46000, 50000, 76500), "hoh": (34500, 37500, 57375), "other": (23000, 25000, 38250)},
             2025: {"mfj": (47500, 51000, 79000), "hoh": (35625, 38250, 59250), "other": (23750, 25500, 39500)}}[year]
    for column, (fifty, twenty, ten) in saver.items():
        v[f"saver.rate_50_max.{column}"] = (fifty, notice, "sec. 25B(b)(1)(A) limit; Form 8880 line 9 table")
        v[f"saver.rate_20_max.{column}"] = (twenty, notice, "sec. 25B(b)(1)(B) limit; Form 8880 line 9 table")
        v[f"saver.rate_10_max.{column}"] = (ten, notice, "sec. 25B(b)(1)(C) and (D) limit; Form 8880 line 9 table")
    v["saver.contribution_limit"] = (2000, "f8880", "line 6")
    v["saver.min_age"] = (18, "f8880", "born after January 1, %d cannot take the credit" % (year - 17))

    std = {2024: (14600, 29200, 14600, 21900, 29200), 2025: (15750, 31500, 15750, 23625, 31500)}[year]
    for status, amount in zip(MARS, std):
        where = "sec. 3.15(1)" if year == 2024 else "standard deduction box beside line 12e"
        v[f"std.{status}"] = (amount, rp if year == 2024 else "f1040", where)
    v["dependent.gross_income_limit"] = (5050 if year == 2024 else 5200, rp, "sec. 3.24")
    return v


def irs_lines(year: int) -> dict:
    """Where each figure sits on the return, from the year's forms."""
    agi = "Form 1040, line 11" if year == 2024 else "Form 1040, line 11a"
    eic = "Form 1040, line 27" if year == 2024 else "Form 1040, line 27a"
    return {
        "agi": (agi, "f1040"),
        "tax": ("Form 1040, line 18", "f1040"),
        "ctc_odc": ("Form 1040, line 19 (Schedule 8812, line 14)", "f1040s8"),
        "eic": (eic + " (Schedule EIC if you have a qualifying child)", "f1040"),
        "actc": ("Form 1040, line 28 (Schedule 8812, line 27)", "f1040s8"),
        "care_credit": ("Schedule 3, line 2 (Form 2441, line 11)", "f1040s3"),
        "saver_credit": ("Schedule 3, line 4 (Form 8880, line 12)", "f1040s3"),
        "net_ptc": ("Schedule 3, line 9 (Form 8962)", "f1040s3"),
        "excess_aptc": ("Schedule 2, line 1a (Form 8962)", "f1040s2"),
    }


# Tax-Calculator parameter behind each value, where it has one:
# key -> (parameter, selector or None, multiplier). A list of parameters
# is summed.
def taxcalc_map() -> dict:
    m = {}
    for kids, name in KIDS.items():
        m[f"eitc.max_credit.{kids}"] = ("EITC_c", name, 1)
        m[f"eitc.phase_out_start.other.{kids}"] = ("EITC_ps", name, 1)
        m[f"eitc.phase_out_start.mfj.{kids}"] = (["EITC_ps", "EITC_ps_addon_MarriedJ"], name, 1)
        m[f"eitc.phase_in_rate.{kids}"] = ("EITC_rt", name, 1)
        m[f"eitc.phase_out_rate.{kids}"] = ("EITC_prt", name, 1)
    m["eitc.investment_income_limit"] = ("EITC_InvestIncome_c", None, 1)
    m["eitc.min_age_no_children"] = ("EITC_MinEligAge", None, 1)
    m["eitc.max_age_no_children"] = ("EITC_MaxEligAge", None, 1)
    m["ctc.per_child"] = ("CTC_c", None, 1)
    m["ctc.per_other_dependent"] = ("ODC_c", None, 1)
    m["ctc.refundable_per_child"] = ("ACTC_c", None, 1)
    for status, mars in MARS.items():
        m[f"ctc.phase_out_start.{status}"] = ("CTC_ps", mars, 1)
        m[f"std.{status}"] = ("STD", mars, 1)
    m["ctc.phase_out_rate"] = ("CTC_prt", None, 1)
    m["ctc.refundable_earned_income_floor"] = ("ACTC_Income_thd", None, 1)
    m["ctc.refundable_rate"] = ("ACTC_rt", None, 1)
    m["ctc.three_child_rule_children"] = ("ACTC_ChildNum", None, 1)
    m["cdcc.expense_limit.1"] = ("CDCC_c", None, 1)
    m["cdcc.expense_limit.2"] = ("CDCC_c", None, 2)
    m["cdcc.max_rate"] = ("CDCC_po1_rate_max", None, 1)
    m["cdcc.min_rate"] = ("CDCC_po1_rate_min", None, 1)
    m["cdcc.phase_down_start"] = ("CDCC_ps1", None, 1)
    m["cdcc.phase_down_step"] = ("CDCC_po1_step_size", None, 1)
    m["cdcc.phase_down_rate_per_step"] = ("CDCC_po_rate_per_step", None, 1)
    return m


def taxcalc_value(params: dict, name: str, selector, year: int):
    """The value in force for the year: the latest entry at or before it.

    An indexed parameter must have an entry for the year itself; otherwise
    Tax-Calculator would inflate it with its own forecast, which is not a
    published figure.
    """
    spec = params[name]
    entries = [e for e in spec["value"] if e["year"] <= year
               and (selector is None or selector in (e.get("EIC"), e.get("MARS")))]
    if not entries:
        raise SystemExit(f"{name}: no value at or before {year}")
    latest = max(entries, key=lambda e: e["year"])
    if spec.get("indexed") and latest["year"] != year:
        raise SystemExit(f"{name}: indexed, but no explicit {year} value (latest is {latest['year']})")
    return latest["value"]


def same(a, b) -> bool:
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    return abs(float(a) - float(b)) < 1e-9


def commit_of(checkout: Path) -> str:
    out = subprocess.run(["git", "-C", str(checkout), "rev-parse", "HEAD"], capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit(f"{checkout} is not a git checkout: {out.stderr.strip()}")
    return out.stdout.strip()


def build(year: int, params: dict, commit: str) -> dict:
    docs = DOCUMENTS[year]
    mapping = taxcalc_map()
    values, disagreements = {}, []
    for key, (irs, doc, where) in irs_values(year).items():
        if doc not in docs:
            raise SystemExit(f"{key}: unknown document {doc}")
        record = {"value": irs, "irs": f"{doc}: {where}"}
        if key in mapping:
            names, selector, factor = mapping[key]
            names = names if isinstance(names, list) else [names]
            tc = sum(taxcalc_value(params, name, selector, year) for name in names) * factor
            label = " + ".join(name + (f"[{selector}]" if selector else "") for name in names)
            record["tax_calculator"] = label + (f" x {factor}" if factor != 1 else "")
            if not same(tc, irs):
                disagreements.append({"key": key, "tax_calculator": tc, "irs": irs,
                                      "used": "irs", "why": "The IRS document is the authority."})
        values[key] = record
    lines = {key: {"value": text, "irs": doc} for key, (text, doc) in irs_lines(year).items()}
    return {
        "tax_year": year,
        "about": (f"Federal credit figures for tax year {year}, written by tools/build-tax-credits-data.py. "
                  "Each value names the IRS document that states it. Values Tax-Calculator also carries name "
                  "its parameter; the two were compared and any disagreement is listed, with the IRS value used."),
        "law": LAW[year][0],
        "tax_calculator": {"repository": TAXCALC_URL, "file": TAXCALC_FILE, "commit": commit,
                           "license": "Public domain in the US; CC0 1.0 elsewhere"},
        "documents": {doc: {"title": title, "url": url, "retrieved": RETRIEVED} for doc, (title, url) in docs.items()},
        "disagreements": disagreements,
        "values": values,
        "lines": lines,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--taxcalc", required=True, help="a local Tax-Calculator checkout")
    parser.add_argument("--out", default=str(OUT))
    parser.add_argument("--years", default="2024,2025")
    args = parser.parse_args()
    checkout = Path(args.taxcalc)
    params = json.loads((checkout / TAXCALC_FILE).read_text(encoding="utf-8"))
    commit = commit_of(checkout)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for year in (int(y) for y in args.years.split(",")):
        data = build(year, params, commit)
        path = out / f"params-{year}.json"
        path.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"{path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}: "
              f"{len(data['values'])} values, {len(data['disagreements'])} disagreements")
        for item in data["disagreements"]:
            print(f"  {item['key']}: Tax-Calculator {item['tax_calculator']}, IRS {item['irs']} (IRS used)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
