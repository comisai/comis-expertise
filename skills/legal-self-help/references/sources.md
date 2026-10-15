# Sources and refreshing

Every rule names its source in `data/rules-*.json`. All were read on
2026-10-15. The rule files cover dates from 2026-01-01 to 2027-12-31 and the
command refuses dates outside that window.

## Primary sources

| Rules | Source |
| --- | --- |
| Debt validation, written disputes, stopping contact | 12 CFR 1006.6, 1006.34, 1006.38 (eCFR, current to 2026-10-13); 15 U.S.C. 1692c, 1692g, 1692k (govinfo, 2023 edition) |
| Credit report disputes | 15 U.S.C. 1681i, 1681p (govinfo, 2023 edition) |
| Federal wage claims | 29 U.S.C. 255 (govinfo, 2023 edition) |
| Bankruptcy preparers | 11 U.S.C. 110 (govinfo, 2023 edition) |
| California small claims | selfhelp.courts.ca.gov: Small claims in California; Serve your claim; After your trial; Small claims advisor; Small claims forms |
| New York small claims | nycourts.gov: Small Claims; New York City Small Claims Court |
| Texas justice court | Tex. Gov't Code 27.031 (statutes.capitol.texas.gov) |
| Washington small claims | courts.wa.gov: Small Claims Court page and brochure "An Introduction to Small Claims Court" (updated October 2025) |
| Security deposits | Cal. Civ. Code 1950.5 (leginfo, as amended by AB 414, effective 2026-01-01); N.Y. Gen. Oblig. Law 7-108 (nysenate.gov); Tex. Prop. Code 92.103 to 92.109 |
| GDPR | Regulation (EU) 2016/679 as published in OJ L 119, 4.5.2016 (publications.europa.eu); Regulation 1182/71, Article 3; EDPB Guidelines 01/2022 on the right of access, version 2.0, paragraphs 73 to 75 and 157 to 161 |
| UK GDPR | legislation.gov.uk: UK GDPR Articles 12 and 12A; Data Protection Act 2018 sections 164A and 165 |
| CCPA and Delete Act | cppa.ca.gov: California Consumer Privacy Act (effective 2026-01-01), CCPA Regulations (effective 2026-01-01) sections 7021, 7026, 7027, Updated Monetary Thresholds (effective 2025-01-01), Delete Act (effective 2026-01-01) |
| Unauthorized practice | Upsolve, Inc. v. James, 2d Cir. No. 22-1345 (opinion in the certiorari appendix); Supreme Court docket 25-948 (petition denied 2026-03-30); FTC, DoNotPay proposed consent order, 89 FR 79594 (2024-09-30) |

## Adapted work

| Source | License | Taken |
| --- | --- | --- |
| Datenanfragen company database, https://github.com/datenanfragen/data, commit 7fafd2f73603e9d7331a6080963e32abcdd3d68d | CC0 1.0 | `data/companies.json` (a subset, built by `tools/build-legal-self-help-data.py`); the structure of the GDPR request templates, reworded |
| Anthropic claude-for-legal, legal-clinic plugin, https://github.com/anthropics/claude-for-legal, commit 4a6c651889c97cc9140580363c73e0eb17379c2b | Apache-2.0 | ideas only: triage classes, cross-issue spotting, deadline warning steps, never computing a jurisdictional deadline the skill has not verified |
| Suffolk LIT Lab docassemble-AssemblyLine, commit eb37e033b08d879ce74a6fde38ea47bdf4964002 | MIT | ideas only: the order of court-form steps (parties, service, signatures) |
| Illinois Legal Aid Online docassemble-SmallClaimsComplaint, commit 311319b7007d033197b2dc62c029f56465a93b48 | MIT | ideas only: the order of small-claims questions (gates, demand first, registered agent, evidence, service) |

## What expires

- `ccpa-business`: the revenue threshold is adjusted every odd-numbered
  year; the rule ends 2026-12-31. Add the 2027 figure from cppa.ca.gov when
  it is published.
- Every rule file: the window ends 2027-12-31. Recheck each source and move
  the window forward each year.
- Small-claims limits and fees change by statute or court rule; recheck the
  four court pages each year.
- `data/companies.json`: contacts drift. Rebuild from a fresh checkout:
  `tools/build-legal-self-help-data.py <path to datenanfragen/data> <commit>`.
- `data/help.json`: reopen each page each year.
- The US federal holiday table in the core covers 2021 to 2035.

## Checking for change

The Federal Register API lists new CFPB and FTC documents, and eCFR's
versioner shows the Regulation F text in force on any date. legislation.gov.uk
shows each UK change with its date. A Comis scheduled task can read both and
tell the owner when a rule here may be stale.
