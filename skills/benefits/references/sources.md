# Sources and refresh

Every number the command uses lives in `data/rules.json` or
`data/states.json`, with its source URL, the dates it covers and the date
it was checked (2026-10-15). The command screens only dates that every
table covers, now **2026-10-01 to 2026-12-31**, and refuses the rest.
Government publications are public domain; KFF's tracker is cited for
facts only.

## Tables

| Table | Covers | Source |
| --- | --- | --- |
| HHS poverty guidelines 2025 (48 states and DC, Alaska, Hawaii) | 2025-01-15 to 2026-01-12 | [90 FR 5917](https://www.federalregister.gov/documents/2025/01/17/2025-01377/annual-update-of-the-hhs-poverty-guidelines) |
| HHS poverty guidelines 2026 | 2026-01-13 to 2026-12-31 (data stops at year end) | [91 FR 1797](https://www.federalregister.gov/documents/2026/01/15/2026-00755/annual-update-of-the-hhs-poverty-guidelines), [ASPE](https://aspe.hhs.gov/topics/poverty-economic-mobility/poverty-guidelines) |
| SNAP fiscal year 2027: income limits, maximum allotments, minimum benefit, standard deductions, shelter cap, homeless deduction, asset limits | 2026-10-01 to 2027-09-30 | [FNA COLA tables](https://www.fna.usda.gov/snap/allotment/cola) and their PDFs |
| SNAP broad-based categorical eligibility by state | chart dated June 2026 | [FNA BBCE](https://www.fna.usda.gov/snap/broad-based-categorical-eligibility) |
| WIC income guidelines (185 percent) | 2026-07-01 to 2027-06-30 | [91 FR 23050](https://www.federalregister.gov/documents/2026/04/29/2026-08323/special-supplemental-nutrition-program-for-women-infants-and-children-wic-20262027-income-eligibility-guidelines) |
| School meals (130 and 185 percent, by the notice's stated method) | 2026-07-01 to 2027-06-30 | [91 FR 17932](https://www.federalregister.gov/documents/2026/04/09/2026-06842/child-nutrition-programs-income-eligibility-guidelines) |
| Lifeline income table (135 percent of 2026) | applied 2026-10-01 to 2026-12-31; USAC sets its own start date | [lifelinesupport.org](https://www.lifelinesupport.org/how-to-qualify/), 47 CFR 54.409 |
| SSI 2026 federal benefit rate | 2026-01-01 to 2026-12-31 | [90 FR 49047](https://www.federalregister.gov/documents/2025/11/03/2025-19763/cost-of-living-increase-and-other-determinations-for-2026) |
| SSI resource limits and income exclusions | standing rules | 20 CFR 416.1205, 416.1112, 416.1124 |
| Premium tax credit applicable percentages 2026 and 2027 | coverage years 2026 and 2027 | [Rev. Proc. 2025-25](https://www.irs.gov/pub/irs-drop/rp-25-25.pdf), [Rev. Proc. 2026-26](https://www.irs.gov/pub/irs-drop/rp-26-26.pdf) |
| Medicaid expansion status | as of 2026-10-01 | [KFF](https://www.kff.org/medicaid/status-of-state-medicaid-expansion-decisions/) |
| Medicaid income rules (133 percent plus 5-point disregard) | standing rules | 42 CFR 435.116, 435.118, 435.119, 435.603 |
| LIHEAP limits (110 percent floor; 150 percent or 60 percent of state median income ceiling) | standing law | [42 U.S.C. 8624](https://www.law.cornell.edu/uscode/text/42/8624) |
| Head Start eligibility (100 and 130 percent) | standing rules | 45 CFR 1302.12 |
| Deadlines in `benefits due` | standing rules | 7 CFR 273.2, 273.15, 246.9; 42 CFR 431.221, 435.912; 45 CFR 155.520; 20 CFR 416.1336, 416.1401, 416.1409 |
| State SNAP agencies (name, website, application, phone) | read 2026-10-15 | [FNA SNAP State Directory](https://www.fna.usda.gov/snap/state-directory) |
| State TANF programs | read 2026-10-15 | [ACF Help for Families](https://acf.gov/ofa/data/map/about/help-for-families) |

## Not in the data, on purpose

- State CHIP, TANF, LIHEAP and SSI supplement limits: the screen marks
  those `check-state` and links the state. Add a state only after reading
  its own published rule, with a source and dates.
- State median income for LIHEAP, and the Medicaid limits for parents in
  non-expansion states.
- SNAP standard utility allowances, which every state sets.
- Fiscal year 2026 SNAP deductions and allotments: FNA's page for them was
  not available when the data was built, so the screen starts at
  2026-10-01.

## How the screen was designed

MyFriendBen's open-source screener
([benefits-api](https://github.com/MyFriendBen/benefits-api), MPL-2.0, read at
commit a4567230a621d068ce917cf0ef99f614f81850eb) served only as a map of which
cross-state programs a screener covers and how it asks about members,
income streams, expenses, insurance and current benefits. No code or text
was copied; every rule here was written from the public sources above.

## Refreshing the data

| When | What | Then |
| --- | --- | --- |
| January | HHS poverty guidelines (Federal Register) | add the year to `fpl`, move the old table's `through` to the day before the new effective date, extend `covers` for Lifeline and Medicaid status once checked |
| January to February | Lifeline table on lifelinesupport.org | add the year's 135 percent table |
| March to April | WIC and child nutrition income notices, effective July 1 | add the new periods |
| July to August | IRS applicable percentage revenue procedure; SNAP cost-of-living memo, effective October 1 | add the coverage year and the fiscal year |
| October to November | SSA cost-of-living notice (SSI amounts for next year) | add the year |
| Each quarter | KFF expansion tracker, FNA BBCE chart, state directory links | update `states.json` and its `checked` dates |

After each change, add a test that checks the command against the newly
published values, run `python3 -m unittest discover -s tests`, and update
the window stated at the top of this page.
