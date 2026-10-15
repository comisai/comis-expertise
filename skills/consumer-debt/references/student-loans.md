# Federal student loans (dated module)

Information for the owner, not advice. This module covers federal Direct
Loans only, from 1 July 2026 to 30 June 2027, as the rules stood on
2026-10-15. It refuses other dates. The servicer and studentaid.gov are the
record for the owner's own loans; the command's figures are estimates from
the regulation's formulas.

Sources: P.L. 119-21 (signed 4 July 2025; the Education Department now
calls it the Working Families Tax Cuts Act), the final rule at 91 FR 23768
(1 May 2026, effective 1 July 2026), and 34 CFR part 685 as in force on
2026-10-13. Status items cite court dockets and Department statements.
Everything is in `data/student-loans.json`.

## 1. Which plans are open

By loan date (`debt loan plans --new-loans yes|no`):

- **Any Direct Loan made on or after 1 July 2026:** the Tiered Standard plan
  or the Repayment Assistance Plan (RAP). IBR, PAYE and ICR are closed to
  the new loans (34 CFR 685.208(c), 685.209(d)(5)).
- **Only loans made before 1 July 2026:** RAP, IBR, and the older fixed plans
  (10-year standard, graduated, extended, consolidation standard). PAYE and
  ICR stay open only to borrowers already in them on 1 July 2024, and only
  through 30 June 2028; anyone left in them on 1 July 2028 is moved to RAP,
  or to IBR for loans RAP cannot repay (685.209(c)(4), (c)(5), (c)(7)).
- **SAVE (REPAYE) has ended.** On 27 March 2026 the Department said a court
  had approved its settlement with Missouri that month: no new SAVE
  enrollment, and every SAVE borrower moves to another plan. From 1 July 2026
  servicers send each SAVE borrower a notice with a 90-day deadline; those
  who do not choose are placed in the Standard or the Tiered Standard plan.
  A borrowers' motion to intervene in that case was denied on 30 July 2026.
  The eCFR text still lists REPAYE through 30 June 2028; follow the
  servicer's notice, not that text.
- **Parent PLUS** loans and consolidations that repaid them follow special,
  date-dependent rules (685.209(b)(6), (c)(5)). The command does not compute
  them; the servicer decides.

## 2. RAP

- Yearly base payment from AGI (combined AGI if married filing jointly):
  $120 if AGI is $10,000 or less; otherwise a percentage of the whole AGI,
  1% above $10,000 up to $20,000, one point more per $10,000 band, 10% above
  $100,000 (685.209(b)(2)). Note the steps: $20,000 pays 1% of $20,000, but
  $20,001 pays 2% of $20,001.
- Monthly payment: base / 12, minus $50 per dependent claimed on the tax
  return, never under $10. With a spouse's loans included, it is multiplied
  by the borrower's share of the couple's balance, again at least $10
  (685.209(f)(5), (g)(3)).
- Interest an on-time payment does not cover is not charged (685.209(h)(4)).
- If an on-time payment lowers principal by less than $50, the Department
  adds a matching principal reduction: the lesser of $50 or the payment,
  minus what went to principal. Paying ahead and advancing the due date
  gives up the match for those months (685.209(o)(2)-(3)).
- Forgiveness after 360 qualifying payments over at least 30 years
  (685.209(k)(7)). RAP counts for PSLF.
- `debt loan rap --agi <n> --dependents <n> [--balance <n> --rate <n>]`; with
  balance and rate it also estimates the first month's interest not
  charged and the principal match.

## 3. Tiered Standard

Fixed payments of at least $50 over a term set by the total Direct Loan
balance at repayment: under $25,000, 10 years; $25,000 to under $50,000, 15;
$50,000 to under $100,000, 20; $100,000 or more, 25 (685.208(b)(8), (c)(1)).
`debt loan tiered --balance <n> --rate <n>` amortizes over that term.

## 4. IBR (loans made before 1 July 2026)

Monthly payment: 10% (a new borrower: no Direct or FFEL balance when taking
a loan on or after 1 July 2014) or 15% of AGI above 150% of the HHS poverty
guideline for the family size, divided by 12, but never more than the
10-year standard payment figured when the borrower entered IBR. A result
under $5 is $0; $5 to under $10 is $10 (685.209(b)(1), (f)(2)-(3),
(g)(1)(iii)). Forgiveness after 240 payments (new borrower) or 300. The
command ships the 2026 HHS guidelines (91 FR 1797), so it refuses IBR
estimates after 31 December 2026 until the 2027 guidelines are added.
`debt loan ibr --agi <n> --family <n> [--region 48|ak|hi] [--new-borrower
yes|no] [--balance <n> --rate <n>]`.

## 5. PSLF

PSLF forgives the balance after 120 qualifying payments while working full
time for a qualifying employer. Qualifying plans: the income-driven plans
including RAP, the 10-year standard plan, ICR payments received by 30 June
2028, and any other plan (except the alternative plan) whose payment is at
least the 10-year standard payment (685.219(b)(28)). The Tiered Standard
plan is not named, so its payments count only when they meet that test.

**Unsettled: the employer rule.** The 31 October 2025 rule letting the
Department exclude employers with a "substantial illegal purpose" (90 FR
48966) was set aside on 30 June 2026 by federal courts in Massachusetts and
the District of Columbia, and the Department appealed on 27 August 2026.
The text is still in 685.219. The skill states this and stops: it does not
predict the appeals or say whether a given employer is affected.

## 6. Not covered

FFEL, Perkins and private loans; default, rehabilitation, garnishment and
offsets; income tax on forgiven balances; exact servicer bills; backlogs
and processing times. Say so and send the owner to the servicer,
studentaid.gov, or a lawyer for disputes.

## 7. Comparing

`debt loan compare --agi <n> --dependents <n> --family <n> --balance <n>
--rate <n> --new-loans yes|no [--new-borrower yes|no]` puts RAP next to the
plans open to the owner. Present the figures; the owner chooses. Forgiveness
timelines, PSLF and how long the owner expects to repay all matter, and the
choice is theirs.
