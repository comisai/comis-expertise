# Child tax credit, additional child tax credit, credit for other dependents

All three are figured on Schedule 8812. The child tax credit and the credit
for other dependents reduce tax on Form 1040 line 19. The part of the child
tax credit that tax does not use can be refunded as the additional child
tax credit on Form 1040 line 28.

Sources: Schedule 8812 and its instructions for 2024 and 2025; Rev. Proc.
2023-34 and 2024-40 section 3.05. The facts that decide it follow IRS
Direct File's `ctcOdc.xml` and `familyAndHousehold.xml` (tax year 2024,
public domain), with the 2025 changes from P.L. 119-21 as the 2025
Schedule 8812 instructions describe them.

## Amounts

| | 2024 | 2025 |
| --- | --- | --- |
| Child tax credit per qualifying child | $2,000 | $2,200 |
| Refundable at most, per qualifying child | $1,700 | $1,700 |
| Credit for other dependents, per dependent | $500 | $500 |
| Phase-out starts (modified AGI) | $400,000 joint, $200,000 all others | same |
| Phase-out rate | $50 per $1,000 or part of $1,000 over the start | same |
| Refundable part earned income floor | 15% of earned income over $2,500 | same |

## Who counts

**Child tax credit.** A qualifying child (see `qualifying-child.md`) who
is under 17 at the end of the year, is claimed as the owner's dependent, is
a U.S. citizen, national or resident alien, and has a Social Security number
valid for employment issued by the due date of the return, extensions
included. A child who turned 17 on any day of the year does not count.

**New for 2025.** The owner must also have a valid SSN to claim the child
tax credit or the additional child tax credit. On a joint return one spouse
needs a valid SSN; the other needs an SSN or an ITIN issued by the due date.

**Credit for other dependents.** Any other dependent who is a U.S. citizen,
national or resident alien with an SSN, ITIN or ATIN issued by the due date:
children aged 17 or 18, full-time students aged 19 to 23, a qualifying
child without a valid SSN, and qualifying relatives such as a parent the
owner supports. It is never refundable.

## How the amount is found (Schedule 8812)

1. Line 5: children under 17 times $2,000 (2024) or $2,200 (2025).
2. Line 7: other dependents times $500. Line 8 adds them.
3. Lines 9 to 11: the excess of modified AGI over $200,000 ($400,000
   joint), raised to the next $1,000, times 5%. Modified AGI is AGI plus
   income excluded as earned in Puerto Rico, American Samoa or abroad; for
   most people it is AGI.
4. Line 12: what is left after the phase-out.
5. Lines 13 and 14: the credit used against tax is the smaller of line 12
   and the tax left after the care, education and saver's credits (Credit
   Limit Worksheet A, starting from Form 1040 line 18).
6. Lines 16a to 20: the unused part, capped at $1,700 per child under 17,
   and at 15% of earned income over $2,500, is the additional child tax
   credit.
7. With three or more such children, Part II-B may raise the refundable
   part to the social security and Medicare tax withheld (W-2 boxes 4 and
   6, plus some self-employment amounts) less the earned income credit.

Without the tax figure the command gives a range: from all-refundable (no
tax) to all used against tax.

## Common mistakes

- Claiming the child tax credit for a 17-year-old instead of the $500
  credit for other dependents.
- Missing the $500 credit for college students aged 19 to 23 and for
  parents or other relatives the owner supports.
- Low earners not claiming the refundable part because they owe no tax.
- Leaving out a child born during the year. A child born or who died
  during the year counts as living with the owner more than half the year
  if the owner's home was the child's home for more than half the time the
  child was alive.
- For 2025, a filer without a valid SSN claiming the child tax credit.
- Both separated parents claiming the same child. The custodial parent can
  release the claim to the other parent with Form 8332; the earned income
  credit and head of household status stay with the custodial parent.
- A denial for reckless disregard bars these credits for 2 years, for
  fraud 10 years; after a denial, Form 8862 may be needed.

## Documents to gather

Each child's birth date and Social Security card; proof of where the child
lived; for other dependents, their TIN, income and support; W-2s (boxes 4
and 6 for three or more children); the return's Form 1040 line 18; any
Form 8332.
