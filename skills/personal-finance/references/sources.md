# Sources and refreshing

`money sources` lists every dated rule with its citation and link.
Everything here was checked on 2026-10-15.

## Law and official figures (public domain)

| What | Source |
| --- | --- |
| Age, first month at 62 | 20 CFR 404.102, 404.311 (eCFR) |
| Full retirement age | 20 CFR 404.409(a); 42 U.S.C. 416(l) |
| Early reduction, own and spouse | 20 CFR 404.410(a)-(b); 42 U.S.C. 402(q)(1), (q)(3), (q)(9) |
| Delayed retirement credits and their timing | 20 CFR 404.313; 42 U.S.C. 402(w)(6)(D) |
| Rounding | 20 CFR 404.304(f) |
| Spouse's benefit and dual entitlement | 20 CFR 404.333, 404.407; 42 U.S.C. 402(k)(3) |
| Deemed filing | 42 U.S.C. 402(r), as amended by Pub. L. 114-74, sec. 831 |
| WEP and GPO repeal | Social Security Fairness Act, Pub. L. 118-273 (govinfo.gov) |
| 2026 earnings test and COLA | SSA notice, 90 FR 49047, 3 November 2025 (govinfo.gov) |
| Fee drag example | SEC, "How Fees and Expenses Affect Your Investment Portfolio", Investor Bulletin, 23 July 2025 (investor.gov) |
| CPI-U | BLS series CUUR0000SA0, from BLS's public data API (api.bls.gov, keyless); the same values as the download.bls.gov flat file `cu.data.1.AllItems` |

ssa.gov refused plain clients on the day of checking, so the rules were
checked at the eCFR, the US Code (Cornell LII), govinfo.gov and the
Federal Register instead.

## Research cited as a historical result

William P. Bengen, "Determining Withdrawal Rates Using Historical Data",
Journal of Financial Planning, October 1994, read in the Financial
Planning Association's March 2004 reprint. Copyrighted: the skill cites
its figures and does not copy its text.

## Open-source projects whose methods are reimplemented

All are MIT-licensed; none of their code is copied. See NOTICE.

| Project | Commit | What was taken |
| --- | --- | --- |
| Actual Budget (github.com/actualbudget/actual) | d5d6035a8f58 | rule stages, operator scores and the doubling for exact rules, the 7.5 percent and two-day approximate matches, learning from three of the latest five |
| lakshmi (github.com/sarvjeets/lakshmi) | 34713c3a0b50 | the 5/25 band test and the new-money error function |
| beyond-rule-4 (github.com/JackMorrissey/beyond-rule-4) | b68dda258779 | the financial-independence target and coast target |
| Open Social Security (github.com/MikePiper/open-social-security) | a551ac731ffd | the method: monthly claiming dates, the January timing of credits, the spouse's excess; it also lists what a fuller tool handles |

## Data that expires

| File | Covers | Refresh |
| --- | --- | --- |
| `data/rules.json` | 2026-01-01 to 2027-12-31; earnings test 2026 only | each autumn when SSA's next "Cost-of-Living Increase and Other Determinations" notice appears in the Federal Register (add that year's earnings test); recheck 20 CFR 404 and 42 U.S.C. 402 for amendments; extend `covers` |
| `data/cpi-u.json` | January 1913 to October 2026 | monthly, after each BLS CPI release: save BLS's public API answers for CUUR0000SA0, one per ten years from 1913 (or the flat file `cu.data.1.AllItems` from download.bls.gov/pub/time.series/cu/), and run `tools/build-personal-finance-data.py <files> --checked <date>` from the repository; it stops if a published value changed |
| `data/methods.json` | 2025-01-01 to 2030-12-31 | when a source project changes its method, or before the window ends |

A refresh repeats the same checks against the same sources and updates
`checked` in each file, and the tests that pin published figures.
