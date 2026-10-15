# Sources

Every page below was read on 2026-10-15 unless another date is given. The
data files name the source of each rule; this is the overview, with what
expires and how to refresh it.

## Adapted content

| Source | Licence | Used for |
| --- | --- | --- |
| jdm-contrib/jdm, `_data/sites.json`, commit 6566eb9523cfc0e8a885d6e347f1ff9f5abd4179 (2026-10-14), https://github.com/jdm-contrib/jdm | MIT, Copyright (c) 2013-2020 Robb Lewis, The JDM Contrib Team, & various contributors | `accounts.json`: names, deletion pages, difficulty, domains, English notes and email of 2,670 services |
| Digital Estate Inventory skill, commit c554c9277bfc67de5aa933f14dbf88df9246f972 (2026-05-09), https://github.com/digital-estate-inventory/digital-estate-inventory | content CC BY 4.0, by Dean H. Saxe and contributors | `plan.md`, `executor-brief.md`, and the device and account steps in the checklists, reworded |
| RalphHightower/EOL-RalphHightower, commit e10312be698dbb723d7e713d1294150f412e59d2 (2026-10-12), https://github.com/RalphHightower/EOL-RalphHightower | CC0 1.0 | the "accounts without passwords" table and the wishes list |
| GOV.UK, What to do when someone dies: step by step (updated 2025-08-14) and linked guides | Open Government Licence v3.0 | `uk.json`, `after-a-death-uk.md` |

## Official pages (United States)

- USAGov: Report the death of a Social Security or Medicare beneficiary;
  Agencies to notify when someone dies (both updated 2026-08-31); How to
  get a certified copy of a death certificate (updated 2025-11-17).
- Social Security POMS GN 02602.050 Reports of Death; RS 00210.001 Lump-Sum
  Death Payment (secure.ssa.gov). ssa.gov itself refused automated reads,
  so its survivors page is linked, not quoted.
- eCFR, current to 2026-10-13: 20 CFR 404.392; 38 CFR 3.1703; 12 CFR
  1026.11(c); 12 CFR 330.3(j); 26 CFR 54.4980B-2 and 54.4980B-6; 29 CFR
  2590.606-2 and 2590.606-4; 26 CFR 20.6075-1 and 20.6081-1.
- IRS: File the final income tax returns of a deceased person (reviewed
  2026-08-14); Publication 559 (2025); Publication 509 (2026) legal
  holidays; Estate tax filing thresholds (reviewed 2025-12-22).
- VA: Veterans burial allowance (updated 2026-10-07); Dependency and
  Indemnity Compensation (2026-09-25); Survivors Pension (2026-09-23).
- OPM: Report an annuitant death. USPS: How to Stop or Forward Mail for
  the Deceased. FTC: Debts and Deceased Relatives (February 2023). Equifax:
  After a relative's death, do I need to contact each nationwide credit
  bureau?
- California Courts Self Help Guide: probate and simple transfer pages.
  New York Courts: When Someone Dies.

## Platform help pages

Google Account Help (Inactive Account Manager; deceased user requests),
Apple Support 102631 and 102431, Facebook Help Center (Legacy Contacts;
memorialized accounts; reporting a deceased person), Instagram Help Center,
LinkedIn Help answer 2842, Microsoft Support, X Help Center, GitHub
Deceased User Policy.

## What expires

| Data | Expires | Refresh |
| --- | --- | --- |
| `us.json`, `uk.json`, `states.json` | deaths after 2027-12-31; the final-return table ends with 2026 deaths, the estate tax threshold with 2026 | re-read each source; add the next year's IRS dates and threshold when published |
| `platforms.json` | after 2027-10-15 | re-read each company page |
| `accounts.json` | the command warns after 180 days | read a fresh copy of jdm into an empty folder and run `tools/build-estate-data.py <sites.json> --commit <sha> --date <date>` |
| California limits | deaths from 2028-04-01 | the court updates them every 3 years |
