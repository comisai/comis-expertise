# Sources, expiry and refresh

Every rule the command uses is in `data/*.json` with its citation, link,
in-force dates and the file's `checked` date and `covers` window. The
command refuses dates outside `covers`.

## Sources

| Source | Read | Licence | Used for |
| --- | --- | --- | --- |
| Regulation F, 12 CFR part 1006, with Supplement I (eCFR) | text in force 2026-10-13; part last amended 2023-04-19 | US government work, public domain | validation notice and period, disputes, calls, contact, cease, time-barred debt, conduct |
| FDCPA, 15 U.S.C. 1692g, 1692c, 1692k (US Code 2023, govinfo.gov) | 2026-10-15 | public domain | dispute effect, cease, the one-year suit limit |
| 5 U.S.C. 6103 (US Code 2023) | 2026-10-15 | public domain | the holidays the validation count skips |
| FCRA, 15 U.S.C. 1681c, 1681i, 1681j, 1681p, 1681s-2 (US Code 2023) | 2026-10-15 | public domain | dispute clocks, statements, reporting period, free reports |
| Regulation V, 12 CFR 1022.43 (eCFR) | in force 2026-10-13 | public domain | direct disputes with furnishers |
| Credit Repair Organizations Act, 15 U.S.C. 1679b (US Code 2023) | 2026-10-15 | public domain | the ban on charging before the work is done |
| Telemarketing Sales Rule, 16 CFR part 310 (eCFR); 75 FR 48458 | in force 2026-10-13; 310.4 last amended 2024-05-16 | public domain | the debt relief advance-fee ban, disclosures, scope |
| 26 CFR 1.501(r)-1 and -6 (eCFR) | in force 2026-10-13 | public domain | nonprofit hospital collection limits |
| 34 CFR 685.208, 685.209, 685.219 (eCFR); 91 FR 23768; 90 FR 48966 | in force 2026-10-13 | public domain | RAP, Tiered Standard, IBR, plan eligibility, PSLF |
| HHS poverty guidelines for 2026 (aspe.hhs.gov; 91 FR 1797) | 2026-10-15 | public domain | IBR estimates |
| CFPB sample letters (five debt collection letters; credit report and furnisher dispute letters, 2016) | 2026-10-15 | US government works, public domain | letter templates |
| CFPB, How do I dispute an error on my credit report? | 2026-10-15 | public domain | bureau dispute pages and phone numbers |
| 90 FR 3276 (CFPB medical debt rule, preamble); 90 FR 20084 (withdrawals); 90 FR 48710 (FCRA preemption) | 2026-10-15 | public domain | medical-debt notes |
| E.D. Tex. No. 4:25-cv-16, ECF 52 (11 July 2025), via CourtListener | 2026-10-15 | court record | the medical debt rule's vacatur |
| E.D. Mo. No. 4:24-cv-00520, ECF 116; US Department of Education press release of 27 March 2026 | 2026-10-15 | court record; public domain | SAVE's end |
| D. Mass. Nos. 1:25-cv-13244 and 1:25-cv-13242, D.D.C. No. 1:25-cv-03860 (rulings 30 June 2026, appeals 27 August 2026), via CourtListener | 2026-10-15 | court records | the PSLF employer rule's status |
| FTC consumer pages: How To Get Out of Debt (December 2025), How To Avoid a Scam (July 2023), Debt Collection FAQs (March 2023), Free Credit Reports (June 2026), Disputing Errors on Your Credit Reports (April 2024) | 2026-10-15 | public domain | scam signs, revival warning, free reports |
| openaccountant/skills, `personal/debt-payoff/SKILL.md`, commit f5abe381f24b (github.com/openaccountant/skills) | 2026-10-15 | MIT | the payoff method, rewritten |

## What expires

| Data | Expires | Refresh |
| --- | --- | --- |
| `student-loans.json` | covers to 2027-06-30; any court ruling on the PSLF employer rule or SAVE, or a new Department rule, can change it sooner | Check the Federal Register for Education Department rules, the eCFR versions of 34 CFR 685, the court dockets above and studentaid.gov/courtactions; update the status items and `checked` |
| 2026 HHS poverty guidelines (IBR) | 2026-12-31 | Add the 2027 table from aspe.hhs.gov in January 2027 |
| `collection.json`, `credit.json` | covers to 2027-12-31 | Compare the eCFR version lists for parts 1006 and 1022 and the US Code sections; extend `covers` after checking |
| `relief.json` | covers to 2027-12-31 | Check the eCFR versions of 16 CFR 310.2-310.6 and the FTC page |
| Bureau medical-debt policy, bureau dispute pages | any time (company policy) | Re-read the CFPB page and the bureaus' pages |
| US federal holidays (from the shared core) | 2035 | The core's table; extend it there |

A scheduled task that reads the Federal Register for CFPB, FTC and
Education Department documents, and the eCFR version lists, would turn
silent staleness into a prompt for the owner.

## Not verified, so left out

- State statutes of limitations and state collection or credit-reporting
  laws.
- Whether any appeal of the medical-debt vacatur is pending.
- Taxes on forgiven student-loan balances; backlog and processing figures.
- Creditor hardship programs (no primary source found).
