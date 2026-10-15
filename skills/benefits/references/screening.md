# Screening a household

A screen answers one question: which programs are worth applying for, and
why. It does not decide anything. The agency decides, after an interview
and proof. Keep that line in every answer.

## The interview

Ask one question at a time, in plain words, and say why you ask. Stop when
the owner does not want to answer; the screen still runs with what it has,
and it says what it could not see.

1. **Where do you live?** The state picks the agency, the Alaska or Hawaii
   tables, Medicaid expansion and the state's SNAP rules.
2. **Who lives with you, and how old is everyone?** Ages decide which
   programs apply: children under 5 (WIC, Head Start), school age (school
   meals), under 19 (Medicaid and CHIP), 60 or older (SNAP rules), 65 or
   older (SSI, Medicare).
3. **Does anyone buy and cook food separately?** SNAP counts people who
   buy and cook together. A roommate who shops alone is a separate SNAP
   household. Spouses, and children under 22 living with a parent, always
   count together.
4. **What does each person earn or receive each month, before taxes?**
   Wages, tips, self-employment after business costs, Social Security,
   SSI, unemployment, child support received, pensions, regular help from
   others. Ask how often each is paid.
5. **How much is from work?** Earnings get a 20 percent SNAP deduction and
   SSI's $65-plus-half exclusion.
6. **How much cash and money in bank accounts?** Leave out the home and
   retirement accounts. Only SNAP (in states without broad-based
   categorical eligibility) and SSI test assets in this screen.
7. **What do you pay for rent or mortgage, property tax, insurance and
   utilities?** The SNAP shelter deduction.
8. **Do you pay for child care or adult care so someone can work or
   study?** A SNAP deduction.
9. **Does anyone pay child support under a court order?** A SNAP
   deduction.
10. **Is anyone 60 or older or disabled with medical bills not covered by
    insurance?** Costs over $35 a month are a SNAP deduction.
11. **Is anyone pregnant, blind or disabled? Is the household without a
    fixed home?**
12. **Does anyone already get SNAP, Medicaid, SSI, TANF, WIC, housing help
    or a veterans pension?** Many programs accept one as proof for another.

Turn the answers into flags:

```sh
benefits screen --state TX --household 4 --monthly-income 3100 --earned 2600 \
  --ages 38,36,9,3 --assets 800 --shelter 1350 --dependent-care 400 --gets medicaid
```

## Converting pay to monthly

| Paid | Monthly |
| --- | --- |
| weekly | x 4.3 |
| every two weeks | x 2.15 |
| twice a month | x 2 |
| yearly | / 12 |

SNAP's rule allows these factors or the exact amounts for the month
(7 CFR 273.10(c)(2)). For the premium tax credit, the marketplace asks for
the whole year's expected income instead.

## Who counts, program by program

The command uses one household size for every program. Say so when the
groups differ:

- **SNAP:** people who live together and buy and cook food together, plus
  spouses and children under 22 regardless.
- **Medicaid, CHIP and the premium tax credit:** the tax household: the
  filer, a spouse and tax dependents. A pregnancy counts the expected
  babies for the pregnant person.
- **WIC:** everyone who lives together and shares income and expenses,
  plus one for each expected baby.
- **School meals:** everyone who lives together and shares income and
  expenses.
- **SSI:** the person applying, with part of a spouse's or a child's
  parents' income counted (deeming). The screen counts all household income
  as the applicant's, which overstates it when others earn.
- **Lifeline:** adults who share income and expenses at one address.

## Which income counts

| Kind | SNAP, WIC, Lifeline, school meals | Medicaid, CHIP, premium tax credit (MAGI) |
| --- | --- | --- |
| Wages and tips | gross, before taxes | federal taxable wages (after pre-tax child care, health and retirement deductions) |
| Self-employment | after business costs | after business costs |
| Social Security, SSDI | counts | counts, including the untaxed part |
| SSI | counts for SNAP | does not count |
| Child support received | counts | does not count |
| Veterans' disability, workers' compensation | counts for SNAP | does not count |
| Gifts, loans | regular cash help counts for SNAP; loans do not | does not count |

MAGI rules: [HealthCare.gov, what to include as income](https://www.healthcare.gov/income-and-household-information/income/).
SNAP rules: 7 CFR 273.9. Medicaid uses current monthly income; the
marketplace uses the expected yearly figure.

## What the statuses mean

- **likely**: the household meets every test the screen can check. Apply.
- **possibly**: it meets the income test, but something the screen cannot
  see decides it (assets not given, shelter costs not given, SSA's
  disability decision, open places). Apply and let the agency decide.
- **check-state**: the state sets the limit (CHIP above 138 percent, TANF,
  LIHEAP above 110 percent, Medicaid for older and disabled people). Open
  the state's link and look up the household size.
- **unlikely**: a test fails on the numbers given. Say which one. If the
  owner's numbers may be wrong or will change, screen again.

`not_screened` lists programs the screen could not judge without a fact
(usually ages). `not_applicable` lists programs that do not fit the
household (no child under 5 for WIC).

## What the screen cannot see

- Immigration status, for every program (see `changes-2025.md`).
- College students 18 to 49, who need an exemption for SNAP.
- SNAP's 3-month time limit for adults 18 to 64 without a child under 14.
- Your state's standard utility allowance, which may be larger than the
  utilities you entered.
- Alaska's rural SNAP allotments, which are higher than the urban figures
  the command uses.
- State CHIP, TANF, LIHEAP and SSI supplement limits.
- Job-based coverage offers, which can block the premium tax credit.
- Medicaid for older and disabled people, and long-term care.

## Common mistakes

- **Using take-home pay.** Almost every program starts from income before
  taxes.
- **Stopping at the gross limit when someone is 60 or older or disabled.**
  Those households skip SNAP's gross test.
- **Leaving out costs.** Rent, utilities, child care and medical bills
  lower SNAP net income; without them the screen understates SNAP.
- **Assuming no chance because a parent earns too much.** Children often
  qualify for Medicaid or CHIP when the parents do not.
- **Waiting to apply until every paper is ready.** SNAP pays from the
  filing date; Medicaid can reach back to earlier months.
- **Not applying because of an "unlikely".** The owner may still apply;
  only the agency decides.
