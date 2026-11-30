# Sources and refreshing them

Every rule the command applies sits in a file in `data/` with an `id`, its
dates in force, a citation and a URL, a `covers` window and a `checked`
date. The command refuses dates outside `covers`. All sources were read on
2026-10-15, and the conforming limits again on 2026-11-29.

## Rules and figures

| File | Source | What it gives |
| --- | --- | --- |
| `trid.json` | 12 CFR 1026.19(e) and (f), 1026.2(a)(3) and (a)(6), 1026.22(a) on the eCFR (current to 2026-10-13), and the official interpretations in Supplement I to Part 1026 | disclosure dates, the two business-day definitions, the new-wait triggers, APR tolerance, the zero, ten percent and unlimited tolerance buckets, lender credits, the 60-day cure |
| `hpa.json` | 12 U.S.C. 4901, 4902 and 4905, United States Code 2023 edition on govinfo.gov | PMI scope, original value, the 80, 78 and 77 percent dates, the midpoint, good payment history, the 30- and 45-day limits |
| `loan-limits.json` | FHFA conforming loan limit news releases for 2025 (2024-11-26), 2026 (2025-11-25) and 2027 (2026-11-24) and FHFA's county lists for those years, read 2026-11-29 | baseline, ceiling and special-area limits; one- to four-unit limits for every county, with FIPS codes |
| `hmda.json` | FFIEC HMDA Data Browser API documentation; Public HMDA LAR data fields; 12 CFR 1003.4(a)(17)-(21); 12 CFR 1026.38(f) and (g) | the two endpoints, the years published (2018 to 2025), the codes, what total loan costs include |
| `appeal.json` | three MIT-licensed tools, below | the screening and decision method for comparable sales |

The worked examples in the tests come from the official interpretations
(comments 19(e)(1)(iii)-1 and -2, 19(f)(1)(ii)-1 and -2, 19(e)(3)(ii)-2,
19(e)(3)(i)-5), FHFA's 2026 list (Boulder County, Colorado, $879,750), the
cfpb/amortize README example and a live HMDA read of Boulder County's 2024
purchase loans (median total loan costs $4,046.15 on 2,998 loans).

## Adapted code and methods

| Source | Commit | Licence | Taken |
| --- | --- | --- | --- |
| https://github.com/cfpb/amortize | e48d0d4 (2025-11-12) | CC0 1.0 | the amortization approach (payment formula, monthly interest, extra principal) and its README example as a test; rewritten in Python |
| https://github.com/chaoz23/king-county-property-tax-appeal | b075afe (2026-07-20) | MIT, (c) 2026 Daniel Strader | the go/no-go stop rules, the 18-month window, the size band, adjusting the sale toward the subject, gross-adjustment weights, the low-end opinion, the admissibility advice; rewritten |
| https://github.com/mattjonesorg/cook-county-tax-appeal-comps | 37cbc70 (2026-09-07) | MIT, (c) 2026 Matt Jones | the assessor's default comparable criteria (half a mile, 10% size, 15 years of age) and the "assessed above its own sale price" flag; rewritten |
| https://github.com/ccao-data/model-sales-val | 2a69391 (2026-10-06) | MIT, (c) 2022 Mansueto Institute for Urban Innovation | the non-arm's-length heuristics: sales under $10,000, family-name match, legal-entity keywords, resale within 365 days, two-standard-deviation price outliers; rewritten, with a leave-one-out spread and a 5% floor for small samples |

## Refreshing

- **Conforming limits**: each late November FHFA announces the next year.
  Save the county list (link in the release), add the year's one-unit
  figures to `RELEASES` in `tools/build-homeowner-data.py`, run it with
  every year to keep, and update `checked`. Until then `home limits`
  refuses the new year.
- **HMDA**: each year's data appears the following year. Check the years
  listed at https://ffiec.cfpb.gov/documentation/api/data-browser/, add
  the new year to `years` in `hmda.json`, run one live `home bench` to
  confirm the endpoints, and update `checked`. The file refuses to run
  after 2027-12-31 until re-checked.
- **TRID and HPA**: re-read the sections on the eCFR and govinfo (or
  uscode.house.gov) and the Federal Register for amendments; update the
  rule text, `in_force_from` for any change, `covers` and `checked`.
  Both files stop at 2027-12-31.
- **US federal holidays**: the shared core's table covers 2021 to 2035.
- **Appeal method**: not law; revisit when the source tools change.

## Not covered, and why

- County and state appeal deadlines, forms and evidence rules: they vary
  by county and year. The Washington State Legislature's site refused
  connections when checked, so no state rule was verified; the owner's
  notice gives the deadline.
- Fannie Mae and Freddie Mac rules for removing PMI on a new appraisal:
  investor policy, not law, and not verified here.
- FHA mortgage insurance premiums and FHA and VA loan limits.
- Income-tax treatment of mortgage interest, points and property tax.

## Where the data and tracker live

Only `home bench` reads the network:
keyless GETs to the HMDA Data Browser (`ffiec.cfpb.gov`, which redirects to
`files.ffiec.cfpb.gov`). The tracker and saved decisions live in
`${XDG_STATE_HOME:-$HOME/.local/state}/comis-homeowner/homeowner.db`.

## Rules, dates and network (moved from SKILL.md)

Rules ship in
`references/data/`, checked on 2026-10-15 (conforming limits on
2026-11-29); each file states the dates it covers, and the command refuses
dates outside them (TRID 2021 to 2027, conforming limits for 2025 to 2027).
Network use and where the tracker lives are in `references/sources.md`.
