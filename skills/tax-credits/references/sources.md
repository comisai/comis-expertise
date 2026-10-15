# Where the figures come from

Every amount the command uses is in `data/params-<year>.json`, with the IRS
document and section that states it. `credits years` lists the documents
with their links. The files are built by `tools/build-tax-credits-data.py`
in the comis-expertise repository; that tool is not part of this skill.

## Sources

| Source | Licence | Used for |
| --- | --- | --- |
| IRS revenue procedures: Rev. Proc. 2023-34 (2024), Rev. Proc. 2024-40 (2025) | US government work | EITC amounts and limits, the refundable child tax credit amount, the 2024 standard deduction, the qualifying relative income limit |
| IRS notices: Notice 2023-75 (2024), Notice 2024-80 (2025) | US government work | saver's credit income limits |
| IRS forms and instructions for each year: Form 1040, Schedules 2, 3 and 8812, Forms 2441 and 8880, Publication 596, Instructions for Schedule 8812, Form 2441 and Form 8962 | US government work | child tax credit amounts and phase-out, care credit rates and limits, saver's credit table, 2025 standard deduction, form lines, the EIC Table the EITC method reproduces |
| Tax-Calculator, `taxcalc/policy_current_law.json` (github.com/PSLmodels/Tax-Calculator; the commit is in each data file) | public domain in the US, CC0 1.0 elsewhere | the parameters it carries, compared value by value with the IRS figures; none disagreed for 2024 or 2025 |
| IRS Direct File fact dictionaries, `eitc.xml`, `ctcOdc.xml`, `cdcc.xml`, `saversCredits.xml`, `filingStatus.xml`, `familyAndHousehold.xml`, `ptc.xml` (github.com/IRS-Public/direct-file, commit e365f9f43446) | public domain in the US, CC0 1.0 elsewhere | which facts decide each credit, the questions to ask, and the EIC Table method (the credit at the middle of each $50 row); written here in plain English, no code copied |

Direct File describes tax year 2024 and predates P.L. 119-21. The 2025
changes (the $2,200 child tax credit, the filer SSN rule, the higher
standard deduction) come from the 2025 IRS forms and instructions.

Where Tax-Calculator and an IRS document disagree, the IRS figure is used
and the file's `disagreements` list records both. For 2024 and 2025 that
list is empty. One IRS-against-IRS case exists: Rev. Proc. 2024-40 set a
lower 2025 standard deduction before P.L. 119-21 raised it; the file uses
the 2025 Form 1040 amount.

## How the EITC amount was checked

The command computes each EIC Table row at the middle of the row, the way
the IRS builds the table, and the last row from the completed phase-out
amount. It was compared with every row of the EIC Tables in Pub. 596 (2024)
and (2025), all filing columns and numbers of children: no differences.

## Refreshing for a new year

1. Wait for the year's final forms and instructions, not drafts.
2. Add the year's figures and documents to the tool, from the revenue
   procedure, the notices and the forms, and check any law passed since.
3. Run the tool on a fresh Tax-Calculator checkout and read every
   disagreement it prints; the IRS figure wins.
4. Add tests that check the year against the published figures (the EITC
   maximums and end points, a few EIC Table rows, the child tax credit, the
   care rate table, the saver's credit table).
5. Only then does the command accept the year.
