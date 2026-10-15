# Social Security claiming

The command computes US Social Security retirement and spouse's benefits
from the owner's primary insurance amount (PIA) with the rules in
`references/data/rules.json`. The rules come from 20 CFR part 404 and 42
U.S.C. 402 and are checked through 2027-12-31. The figures are estimates;
Social Security's own computation governs. Suggest the owner confirm
with Social Security before filing.

## What to ask for

- Date of birth (the owner's, and the spouse's for a couple).
- The PIA: the monthly benefit at full retirement age shown on the
  owner's Social Security Statement. The owner gets the Statement by
  signing in to their own account at ssa.gov; the worker never signs in.
  The Statement explains its own assumptions about future earnings.
- For the earnings test: expected earnings for the year.

Never ask for the Social Security number; the command does not need it.

## The rules applied

**Age.** You reach an age the day before your birthday (20 CFR 404.102).
Before full retirement age, benefits start with the first month you are 62
for the whole month (404.311). So most people's first possible month is
the month after their 62nd birthday; someone born on the 1st or 2nd can
start in the birthday month.

**Full retirement age** (404.409(a)), by date of birth:

| Born | Full retirement age |
| --- | --- |
| 2 Jan 1943 to 1 Jan 1955 | 66 |
| 2 Jan 1955 to 1 Jan 1956 | 66 and 2 months |
| 2 Jan 1956 to 1 Jan 1957 | 66 and 4 months |
| 2 Jan 1957 to 1 Jan 1958 | 66 and 6 months |
| 2 Jan 1958 to 1 Jan 1959 | 66 and 8 months |
| 2 Jan 1959 to 1 Jan 1960 | 66 and 10 months |
| 2 Jan 1960 or later | 67 |

**Claiming early** (404.410(a)): the PIA is reduced by 5/9 of 1 percent
for each of the first 36 months before full retirement age and 5/12 of 1
percent for each month beyond 36. The reduction is rounded up to the next
10 cents. With full retirement age 67, the earliest claim is up to 60
months early, about 30 percent less.

**Claiming late** (404.313): for people born after 1 January 1943, each
month from full retirement age until the month of reaching 70 without
benefits adds 2/3 of 1 percent, 8 percent a year, rounded down to the next
10 cents. Nothing is gained by waiting past 70. Credits earned in the year
of filing are added from the next January (or at 70), so the first year's
payments can be a little lower; the command shows that as
`first_year_monthly`.

**Rounding** (404.304(f)): the monthly benefit is rounded down to the
whole dollar.

**Dollars.** Social Security raises benefits each year for the cost of
living (2.8 percent for 2026, 90 FR 49047). The command works in today's
dollars and leaves those increases out, as well as Medicare premiums and
income tax on benefits.

## Break-even

`money ss breakeven --early 62 --late 70` adds up monthly payments for each
choice and finds the month the later claim's total overtakes the earlier
one. Lifetime totals at 70 to 100 show the size of the gap either way.
`--discount <pct>` discounts later payments at a real yearly rate, which
moves the break-even later.

Explain it as a comparison, not an answer. The choice also depends on
health and family longevity, other income to live on while waiting, the
need for income now, and, for a married higher earner, the survivor: when
one spouse dies, the survivor keeps the larger of the two benefits, so the
higher earner's delay also protects the survivor. The command does not
compute survivor benefits.

## Spouses

`money ss spouse --worker-pia <n> --spouse-pia <n> --spouse-born <date>`:

- A spouse's benefit is half the worker's PIA (404.333), payable once the
  worker has filed.
- A spouse who also has their own benefit gets their own benefit plus only
  the excess: half the worker's PIA less their own PIA (or less their own
  benefit with its delayed credits, if they started it after full
  retirement age). Claimed early, their own part is reduced at 5/9 and
  5/12 and the excess at 25/36 of 1 percent a month for 36 months and
  5/12 beyond (42 U.S.C. 402(q)(3), 402(k)(3); 404.410(b)).
- A spouse's benefit stops growing at the spouse's full retirement age;
  the worker's delayed credits do not raise it (404.313(e)).
- Deemed filing: for anyone born on or after 2 January 1954, filing for
  either benefit is filing for both whenever they are eligible (42 U.S.C.
  402(r), as amended in 2015). The command refuses earlier birth dates.
- A spouse's benefit is not reduced for months with a child of the worker
  in their care who gets child's benefits (404.410); the command assumes no
  child in care.
- A divorced spouse may also qualify on a former spouse's record; ask
  Social Security for the conditions.

## Working while claiming

`money ss earnings --born <date> --earnings <n>` applies the 2026 earnings
test (90 FR 49047): under full retirement age, $1 of benefits is withheld
for every $2 earned above $24,480; in the year of reaching it, $1 for every
$3 above $65,160, counting only earnings before that month. Withheld
months are not lost: at full retirement age the reduction is recomputed
without them (20 CFR 404.412). In the first year of retirement a monthly
test can apply instead (404.435). The rule file has no 2027 amounts yet;
Social Security publishes them each autumn.

## Government pensions

The Social Security Fairness Act (Pub. L. 118-273, approved 5 January 2025)
repealed the Windfall Elimination Provision and the Government Pension
Offset for benefits payable for months after December 2023. A pension from
work that did not pay Social Security tax no longer reduces the person's
own or spouse's benefit under those provisions. Older articles and
calculators that still apply them are out of date. Social Security makes
the adjustments; send questions about them there.

## What this implements, and what it leaves out

Open Social Security (MIT) is the reference for method: it finds the
claiming month or pair of months with the highest present value, weighting
each year's benefit by the chance of being alive and a discount rate, for
single people and couples.

Implemented here, in new code:

- old-age benefits for every claiming month from 62 to 70, with the
  statutory reduction and credits, the rounding, and the January timing of
  credits;
- break-even and lifetime totals between two claiming months, with an
  optional real discount rate;
- spouse's benefits with the excess rule, spouse reduction rates and
  deemed filing;
- the 2026 earnings-test withholding estimate.

Left out:

- mortality-weighted present value and a "best" claiming age (no life
  table ships with the skill, and the choice is the owner's);
- survivor benefits and the couple's joint optimization;
- child benefits, the family maximum, disability benefits, divorced-spouse
  rules and the child-in-care exception;
- voluntary suspension, retroactive applications and restricted
  applications for those born before 2 January 1954;
- computing the PIA from an earnings record, taxes on benefits and
  Medicare premiums.

For any of these, the owner can use Social Security's own tools or ask
Social Security directly (1-800-772-1213).
