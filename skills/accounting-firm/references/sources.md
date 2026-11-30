# Sources and refresh dates

Everything was read at the source on 2026-10-15 unless a date is given.
US government works are in the public domain (17 U.S.C. 105).

## Federal law and regulations

| Source | Used for |
| --- | --- |
| 26 U.S.C. 7503; 26 CFR 301.7503-1 (eCFR, Title 26 current to 2026-10-09) | weekend and DC holiday rule |
| D.C. Code 28-2701 (code.dccouncil.gov) | Emancipation Day and its Saturday and Sunday rule |
| 26 U.S.C. 7508A | disaster postponements |
| 26 CFR 1.6081-3 | corporate extensions, June 30 years |
| 26 U.S.C. 6213(a), (b)(2)(A); 26 U.S.C. 6330 (law.cornell.edu) | notice of deficiency, math error and collection due process windows |
| 26 U.S.C. 6107; 26 CFR 1.6107-1 | client copy and 3-year record |
| 26 U.S.C. 6713 and 7216; 26 CFR 301.7216-1 to -3 | consent rules and penalties |
| Rev. Proc. 2013-14, 2013-3 I.R.B. | mandatory consent statements, quoted exactly |
| 16 CFR part 314 (eCFR, Title 16 current to 2026-10-01) | Safeguards Rule, small-firm exceptions, FTC notice |
| 31 CFR 10.21, 10.22, 10.28, 10.34, 10.35 (eCFR, Title 31 current to 2026-10-06) | Circular 230 duties |
| 31 CFR 1010.380; FinCEN, 90 FR 13688 (26 March 2025) and 91 FR 52508 (14 August 2026) | BOI status |

## IRS publications, instructions and pages

| Source | Used for |
| --- | --- |
| Publication 509 (2026), Tax Calendars (page updated 2026-04-30; PDF) | every 2026 due date the tests check |
| Publication 509 (2022) | the 18 April 2022 date and the statewide holiday example |
| Instructions for Form 7004 (Rev. December 2025) | 6- and 7-month corporate extensions |
| Instructions for Form 1120 (2025), 1120-S (2025), 1065 (2025), 990 (2025) | due dates, schedules, checklist items |
| Form 8868 (Rev. January 2025) | 6-month exempt organization extension |
| General Instructions for Forms W-2 and W-3 (2026) | W-2 due 1 February 2027 |
| Instructions for Forms 1099-MISC and 1099-NEC (Rev. December 2026; page updated 2026-07-01) | 2,000 dollar threshold for 2026 payments, attorney and royalty amounts, filing dates, e-file threshold |
| Instructions for Forms 1099-MISC and 1099-NEC (Rev. April 2025) | 600 dollar threshold for 2025 payments |
| Publication 5708 (Rev. 8-2024) | WISP outline, template and Attachments A to F (text only; the cover photograph is not used) |
| IR-2026-92 (18 August 2026) | the WISP reminder |
| Understanding your IRS notice or letter (updated 2026-05-26) and the page for each notice in `data/notices.json` | notice meanings, reply instructions, options and forms |
| Gather your documents; Checklist for free tax return preparation; Recordkeeping | document checklist items |
| Tax relief in disaster situations | where owners find postponements |

## Adapted open-source material

| Source | License | Used for |
| --- | --- | --- |
| anthropics/knowledge-work-plugins, commit e6b505348c39: finance/skills/close-management, finance/skills/reconciliation, small-business/skills/month-end-prep | Apache-2.0 | the close checklist, matching tolerances, duplicate and receipt rules and the gotchas in month-end-close.md, changed as NOTICE says. Its tax-season organizer still uses the old 600 dollar Form 1099 threshold; nothing was taken from it. |

## Left out because it could not be confirmed at a primary source

- The IRS Office of Professional Responsibility's 2026 guidance on AI under
  Circular 230: reported in the trade press, but its text was not found on
  irs.gov. The skill relies on the text of Circular 230 itself.
- Letters 525 and 566: no IRS explanation page exists.
- The Schedule B contributor threshold for Form 990, and any WISP
  attestation in PTIN renewal.

## What expires

| Data | Expires | Refresh from |
| --- | --- | --- |
| `deadlines.json`, `checklists.json` | tax years beginning after 31 December 2026 | Publication 509 (2027), Form 7004 and return instructions |
| `thresholds.json` | payments made in 2027 | the next revision of the Form 1099-MISC and 1099-NEC instructions |
| `notices.json` | notices dated after 31 December 2027, or sooner if an IRS page changes | each IRS notice page's update date |
| `safeguards.json`, `consent.json` | plans and consents dated after 31 December 2027 | eCFR Title 16 part 314; eCFR Title 26 section 301.7216-3; the Internal Revenue Bulletin |
| `boi.json` | dates after 31 December 2027, or any new FinCEN rule | the Federal Register |
| core holiday table | 2035 | the shared core |

## Data coverage and state folder

Its rules ship in `references/data/`, checked on
2026-10-15, and it refuses dates they do not cover: tax years 2025 and
2026, Form 1099 payments made in 2025 and 2026, notices dated 2026 and 2027.
State and drafts live in `${XDG_STATE_HOME:-$HOME/.local/state}/comis-accounting-firm/`.
