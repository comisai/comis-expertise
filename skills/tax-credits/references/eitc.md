# Earned income credit (EITC)

A refundable credit for people who work and earn a low or moderate income.
Refundable means it is paid even when no tax is owed. It goes on Form 1040
line 27 for 2024 and line 27a for 2025, with Schedule EIC when there is a
qualifying child.

Sources: Publication 596 for each year, Rev. Proc. 2023-34 and 2024-40
section 3.06, and the IRS EITC tables page. The facts that decide it follow
IRS Direct File's `eitc.xml` and `familyAndHousehold.xml` (tax year 2024,
public domain). P.L. 119-21 did not change this credit for 2025.

## Who qualifies

Everyone must meet all of these:

1. Earned income: wages, salary, tips, or net earnings from
   self-employment. Pensions, Social Security, unemployment and child
   support are not earned income.
2. Earned income and AGI both under the limit for the household (table
   below).
3. Investment income (taxable and tax-exempt interest, dividends, capital
   gain net income, net rents and royalties) of $11,600 or less for 2024,
   $11,950 or less for 2025.
4. A Social Security number valid for employment, issued by the due date,
   for the owner and a spouse on a joint return.
5. U.S. citizen or resident alien all year; no Form 2555 (foreign earned
   income).
6. Married people file jointly, unless the separated-spouse rule applies:
   a qualifying child lived with the owner more than half the year, and
   the spouses lived apart for the last 6 months of the year, or are
   legally separated under a written agreement or decree and did not live
   together at year end.
7. Not the qualifying child of another person.

**With a qualifying child**, the child must pass the relationship, age,
residency and joint return tests in `qualifying-child.md`. Up to three
children raise the credit; more than three count as three.

**Without a qualifying child**, the owner (or either spouse on a joint
return) must be at least 25 and under 65 at the end of the year, must have
lived in the United States more than half the year, and cannot be anyone's
dependent. A child who qualifies but lacks a valid SSN still allows this
smaller credit.

## Amounts

| | No child | 1 child | 2 children | 3 or more |
| --- | --- | --- | --- | --- |
| Maximum credit, 2024 | $632 | $4,213 | $6,960 | $7,830 |
| Maximum credit, 2025 | $649 | $4,328 | $7,152 | $8,046 |
| Full credit from earned income of, 2024 | $8,260 | $12,390 | $17,400 | $17,400 |
| Full credit from earned income of, 2025 | $8,490 | $12,730 | $17,880 | $17,880 |
| Phase-out starts, 2024 (joint) | $10,330 ($17,250) | $22,720 ($29,640) | $22,720 ($29,640) | $22,720 ($29,640) |
| Phase-out starts, 2025 (joint) | $10,620 ($17,730) | $23,350 ($30,470) | $23,350 ($30,470) | $23,350 ($30,470) |
| No credit at or above, 2024 (joint) | $18,591 ($25,511) | $49,084 ($56,004) | $55,768 ($62,688) | $59,899 ($66,819) |
| No credit at or above, 2025 (joint) | $19,104 ($26,214) | $50,434 ($57,554) | $57,310 ($64,430) | $61,555 ($68,675) |

The credit rises with earnings (7.65%, 34%, 40% or 45% of each dollar), stays
at the maximum on a plateau, then falls by 7.65%, 15.98% or 21.06% of each
dollar of AGI (or earned income, if larger) above the phase-out start.
Single, head of household, qualifying surviving spouse and separated
spouses all use the first column of limits; joint filers use the bracketed
figures.

## How the amount is found

The IRS does not use the formula directly. It publishes the EIC Table in
$50 rows and computes each row at its middle. Worksheet A in Pub. 596:

1. Look up earned income in the table.
2. If AGI equals earned income, that is the credit.
3. If AGI differs and is below the phase-out start, the earned income
   amount is the credit.
4. Otherwise look up AGI too, and take the smaller amount.

`credits eitc` does exactly this and shows each row it used. It matched
every row of the 2024 and 2025 EIC Tables in Pub. 596.

## Common mistakes

- Not claiming it at all, especially workers without children aged 25 to
  64, and people with income too low to have to file.
- Counting a child who lived with the owner half the year or less, or who
  lived with another parent who also claims them.
- A child aged 19 to 23 who was not a full-time student for five months.
- Married filing separately without meeting the separated-spouse rule.
- Leaving out cash or self-employment earnings, or counting nontaxable
  income such as child support as earned income.
- Forgetting Form 8862 after an EITC denial for a reason other than math.
  A denial for reckless disregard bars the credit for 2 years; for fraud,
  10 years.

## Documents to gather

W-2s, 1099-NEC and records of self-employment income and expenses; 1099-INT,
1099-DIV and 1099-B for investment income; each child's birth date, Social
Security card and proof they lived with the owner (school, medical or
lease records); any IRS letter about an earlier EITC.
