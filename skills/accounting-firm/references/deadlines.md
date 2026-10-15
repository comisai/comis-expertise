# Federal deadlines

`firm deadlines` and `firm due` build each client's federal calendar from
`data/deadlines.json`. Every rule names its source. The file covers tax
years that begin from 1 January 2025 through 31 December 2026 (form years
2025 and 2026). The command refuses other years; for those, read IRS
Publication 509 for the year and the form instructions.

Federal only. State due dates, state extensions and state estimated taxes
differ and are not covered. Say so whenever you give a calendar.

## How a date is found

1. The rule gives the statutory date: "the 15th day of the 4th month after
   the end of the tax year", "the last day of the month after the quarter".
2. **Weekends and legal holidays.** When the last day falls on a Saturday,
   Sunday or legal holiday, the act is on time the next day that is none of
   these (26 U.S.C. 7503). "Legal holiday" means a District of Columbia
   legal holiday (26 CFR 301.7503-1(b)). That is the federal holidays plus
   **DC Emancipation Day, 16 April**, moved to Friday when it falls on a
   Saturday and to Monday when it falls on a Sunday (D.C. Code 28-2701).
   It is why 2021 returns were due 18 April 2022, and why an extended
   return due 15 April 2028 (a Saturday) is due 18 April 2028.
3. **Extensions** are figured from the original date before it rolls, then
   roll themselves (26 CFR 301.7503-1(a)). A partnership return due
   Sunday 15 March 2026 is due Monday 16 March; its extension still ends
   15 September.
4. **Statewide holidays** also count where the IRS office for the filing is
   in that state, and for an individual's return in the state where the
   person lives. Publication 509 (2022) gave Maine and Massachusetts
   residents 19 April 2022 for that reason. The command does not apply
   statewide holidays; check them for clients in states with a holiday
   near a due date (Patriots' Day falls on the third Monday of April).
5. **Disaster postponements** the owner entered move the date for the
   clients named (below).

`firm deadlines` shows the rolled date (`due`), the extended date, any
postponement and the date to work to. Rolled dates are listed under
`rolled`.

## What the file holds

| Return | Due | Extension |
| --- | --- | --- |
| Form 1040 | 15th day of 4th month after year end | Form 4868, 6 months |
| Form 1040-ES | 15th day of 4th, 6th, 9th month of the year and 1st month after | none |
| Form 1065 and K-1s | 15th day of 3rd month | Form 7004, 6 months |
| Form 1120-S and K-1s | 15th day of 3rd month | Form 7004, 6 months |
| Form 1120 | 15th day of 4th month | Form 7004, 6 months |
| Form 1120, June 30 year beginning before 2026 | 15th day of 3rd month | Form 7004, 7 months |
| Corporate estimates | 15th day of 4th, 6th, 9th, 12th month | none |
| Form 990 series | 15th day of 5th month | Form 8868, 6 months |
| Form 941 | last day of the month after the quarter | 10 more days if every deposit was on time |
| Form 940, Forms W-2 and W-3 | 31 January | none automatic |
| Form 1099-NEC (file and furnish) | 31 January | none automatic |
| Form 1099-MISC | furnish 31 January (15 February for boxes 8 and 10); file 28 February on paper (even in a leap year) or 31 March electronically | |

An extension of time to file is never an extension of time to pay. Say so
in every extension conversation and in reminders.

Not covered: Form 1041, Form 5500, excise taxes, payroll deposit schedules,
short tax years, 52-53 week years and fiscal-year individuals. Point the
owner to Publication 509 and the form instructions for these.

## Information returns and the 1099 threshold

`firm thresholds --year <payment year>` gives the amounts from
`data/thresholds.json`:

- Payments made in **2025**: 600 dollars for nonemployee compensation, rents,
  other income and most other boxes; 10 dollars for royalties.
- Payments made in **2026**: **2,000 dollars** for nonemployee compensation
  (Form 1099-NEC) and most Form 1099-MISC boxes. Gross proceeds paid to an
  attorney (box 10) and cash paid for fish stay at 600 dollars; royalties and
  substitute payments stay at 10 dollars.
- Payments made in **2027 and later**: the 2,000 dollar figure "may be
  adjusted for inflation beginning in calendar year 2027". The command
  refuses until the IRS publishes it. Never apply the old 600 dollar figure
  to 2026 payments; some published checklists still do.

Electronic filing is required at 10 or more information returns in all
(T.D. 9972). Card and payment-app payments go on Form 1099-K, filed by the
processor, not on Forms 1099-NEC or 1099-MISC.

## Disaster postponements

The IRS postpones deadlines for taxpayers in federally declared disaster
areas (26 U.S.C. 7508A). Each announcement on irs.gov ("Tax relief in
disaster situations") names the localities, which deadlines it covers
(those falling on or after one date and before another) and the new date.

1. Read the announcement with the owner. Check each client's address
   against the listed localities, and read who counts as an affected
   taxpayer in the IRS's "FAQs for disaster victims" before leaving a
   client out.
2. Enter it: `firm postpone add --label "<announcement>" --from <first
   covered date> --to <last covered date> --new-due <new date> --clients
   <ids> --cite "<IR or state number>" --url <irs.gov page>`.
3. `firm deadlines --client <id>` then shows the postponed date with the
   citation. The postponement applies to filing and payment deadlines in
   the window; check the announcement for exceptions such as payroll
   deposits.

The command never looks up disasters itself and never applies one to a
client the owner did not name.

## Beneficial ownership information (BOI)

`firm boi` reads `data/boi.json`. Since FinCEN's interim final rule of
26 March 2025 (90 FR 13688), made final on 14 August 2026 (91 FR 52508),
companies created in the United States do not file or update BOI reports.
A company formed under foreign law and registered to do business in a US
state reports within 30 days of the earlier of actual notice that its
registration took effect or the state's public notice, but does not report
US person beneficial owners. `firm boi --registered <date>` counts the 30
days. Some states have their own disclosure laws; they are not covered.

## Refreshing the data

The rules were checked on 2026-10-15. Before the 2027 season ends, add the
2027 form year: read Publication 509 (2027) when it is out, the Form 7004
instructions, and the Form 1099 instructions for the 2027 threshold. Update
`covers`, `checked` and the tests together.
