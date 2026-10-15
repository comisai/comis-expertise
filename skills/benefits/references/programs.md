# Program rules

Plain-English rules for each program the screen covers, with the source of
every number. The command prints the current limits for any household size
with `benefits explain <program> --state <st>`; quote those, not this page,
when the owner asks for a figure. Figures here are for the dates in
`sources.md`.

## SNAP (food benefits)

Monthly money on an EBT card for groceries. Run by states under their own
names (CalFresh, Basic Food, 3SquaresVT).

**Tests, fiscal year 2027 (October 1, 2026 to September 30, 2027):**

1. Gross income at or below 130 percent of the poverty guideline ($2,960 a
   month for 3 people in the 48 states and DC). Skipped when someone is 60
   or older or disabled.
2. Net income at or below 100 percent ($2,277 for 3).
3. Countable resources at or below $3,000, or $4,750 with a member 60 or
   older or disabled.

**Net income** is gross income minus, in order: 20 percent of earnings; the
standard deduction ($217 for 1 to 3 people, $229 for 4, $268 for 5, $308
for 6 or more); dependent care paid for work, training or school; legally
owed child support paid; medical costs above $35 a month for members 60 or
older or disabled; and the excess shelter deduction. Shelter costs (rent or
mortgage, property tax, insurance, utilities or the state's utility
allowance) above half of the income left count, up to $769 a month unless
someone is older or disabled. Internet fees no longer count (2025 law).
Homeless households get a $205.66 shelter deduction instead.

**Benefit** = the maximum allotment for the household size minus 30
percent of net income, rounded up (7 CFR 273.10(e)). Maximum for 3 people:
$808. One- and two-person households that qualify get at least $25.

**Worked example** (the command's arithmetic, 3 people, Colorado, $2,500 a
month all from work, no other costs): $2,500 - $500 (20 percent of
earnings) - $217 = $1,783 net. 30 percent is $534.90, rounded up to $535.
$808 - $535 = $273 a month.

**Broad-based categorical eligibility (BBCE).** 43 states and DC (as of
June 2026) let households qualify through a TANF-funded referral or
brochure. Each sets a gross limit from 130 to 200 percent of the guideline,
and most drop the asset test. The household still needs a benefit above $0
(except one- and two-person households). The command applies each state's
row from FNA's chart; Kansas, Mississippi, Missouri, South Dakota,
Tennessee, Utah and Wyoming use the federal limits.

**Other rules:** everyone on TANF is categorically eligible; a home and most
retirement accounts do not count; states set vehicle rules; students 18 to
49 in college half time need an exemption; adults 18 to 64 without a child
under 14 may get only 3 months in 3 years unless they work or train 80
hours a month (2025 law, see `changes-2025.md`).

Sources: [SNAP eligibility](https://www.fna.usda.gov/snap/recipient/eligibility),
[FY2027 tables](https://www.fna.usda.gov/snap/allotment/cola),
[BBCE chart](https://www.fna.usda.gov/snap/broad-based-categorical-eligibility),
[older and disabled members](https://www.fna.usda.gov/snap/eligibility/elderly-disabled-special-rules),
7 CFR 273.9 and 273.10.

## Medicaid and CHIP

Free or low-cost health coverage, run by states with federal rules.

- **Adults 19 to 64 in the 41 expansion states (with DC):** MAGI income at
  or below 133 percent of the guideline, 138 percent with the 5-point
  disregard (42 CFR 435.119, 435.603(d)(4)). For 3 people in 2026 that is
  about $3,142 a month.
- **Non-expansion states** (Alabama, Florida, Georgia, Kansas,
  Mississippi, South Carolina, Tennessee, Texas, Wisconsin, Wyoming, as of
  October 1, 2026): adults without children usually qualify only if
  pregnant, disabled or 65 or older; parents face a state limit. Georgia's
  Pathways waiver covers adults up to 100 percent with a work requirement.
  Below 100 percent in these states there is no premium tax credit either
  (the coverage gap).
- **Children under 19:** every state at or below 138 percent (42 CFR
  435.118); every state goes higher through Medicaid or CHIP up to a limit
  it sets. Once approved, children keep coverage for 12 months in most cases
  (42 CFR 435.926). Look up the state at [InsureKidsNow.gov](https://www.insurekidsnow.gov/).
- **Pregnancy:** every state at or below 138 percent, counting the expected
  babies in the household (42 CFR 435.116); most go higher.
- **65 or older, blind or disabled:** state rules with asset tests; SSI
  brings Medicaid in most states. Medicare Savings Programs pay Medicare
  premiums for people with low income.

No asset test for adults, children or pregnancy under MAGI rules.
Medicaid can start up to 3 months before the application month; for
applications from January 1, 2027 that becomes 1 month for expansion adults
and 2 months for others. Work rules and 6-month renewals for expansion
adults start by January 1, 2027.

Sources: [KFF expansion tracker](https://www.kff.org/medicaid/status-of-state-medicaid-expansion-decisions/),
[42 CFR part 435](https://www.ecfr.gov/current/title-42/chapter-IV/subchapter-C/part-435),
[Pub. L. 119-21](https://www.govinfo.gov/content/pkg/PLAW-119publ21/html/PLAW-119publ21.htm).

## Marketplace premium tax credit

A credit that lowers premiums for a plan bought on HealthCare.gov or a
state marketplace.

- **Income range:** 100 to 400 percent of the poverty guideline from the
  year before coverage (2026 coverage uses the 2025 guidelines; 2027 uses
  2026). The extra credits of 2021 to 2025 ended after 2025, so above 400
  percent there is no credit.
- **Expected share of income** for the second-lowest-cost silver plan:

| Income (% of guideline) | 2026 | 2027 |
| --- | --- | --- |
| under 133 | 2.10% | 2.15% |
| 133 to 150 | 3.14 to 4.19% | 3.23 to 4.30% |
| 150 to 200 | 4.19 to 6.60% | 4.30 to 6.78% |
| 200 to 250 | 6.60 to 8.44% | 6.78 to 8.66% |
| 250 to 300 | 8.44 to 9.96% | 8.66 to 10.22% |
| 300 to 400 | 9.96% | 10.22% |

  Within a band the share rises in a straight line (26 CFR 1.36B-3(g)). The
  credit is the benchmark premium minus that share; the command prints the
  share in dollars, not the credit, because it does not know local
  premiums.
- **Blocks:** eligibility for Medicaid, CHIP or Medicare; an affordable
  job-based offer (worker's own premium under 9.96 percent of household
  income in 2026, 10.22 percent in 2027). Married people must file jointly,
  with exceptions for abuse and abandonment.
- From tax year 2026 there is no cap on repaying excess advance credit.

Sources: [Rev. Proc. 2025-25](https://www.irs.gov/pub/irs-drop/rp-25-25.pdf),
[Rev. Proc. 2026-26](https://www.irs.gov/pub/irs-drop/rp-26-26.pdf),
[IRS basics](https://www.irs.gov/affordable-care-act/individuals-and-families/the-premium-tax-credit-the-basics).

## WIC

Food, formula support, breastfeeding help and nutrition advice for people
who are pregnant, up to 6 months after a pregnancy, breastfeeding up to the
baby's first birthday, infants, and children under 5.

- Income at or below 185 percent of the guideline: $4,212 a month for 3
  people (July 2026 to June 2027, 48 states and DC). A pregnancy adds one
  person for each expected baby.
- SNAP, Medicaid or TANF already meets the income test (adjunctive
  eligibility).
- A free health check at the clinic decides nutrition risk.

Sources: [91 FR 23050](https://www.federalregister.gov/documents/2026/04/29/2026-08323/special-supplemental-nutrition-program-for-women-infants-and-children-wic-20262027-income-eligibility-guidelines),
[WIC eligibility](https://www.fna.usda.gov/wic/eligibility).

## School meals

Free meals at or below 130 percent of the guideline, reduced price at or
below 185 percent (July 2026 to June 2027). SNAP, TANF and FDPIR households,
and children who are homeless, runaway, migrant or in foster care, get free
meals without an income check, often automatically. Schools under the
community eligibility provision feed every student free. One application
per household covers every child in the district.

Source: [91 FR 17932](https://www.federalregister.gov/documents/2026/04/09/2026-06842/child-nutrition-programs-income-eligibility-guidelines).
The notice prints its table as an image; the command applies the method the
notice states (guideline times 1.30 or 1.85, rounded up; monthly is that
divided by 12, rounded up).

## Head Start and Early Head Start

Free early education and family support: Early Head Start for pregnancy
and children under 3, Head Start preschool from 3 until school age.
Eligible at or below the poverty guideline, or on TANF or SSI, or homeless,
or in foster care. Programs may fill up to 35 percent of places with
families under 130 percent once those are served, and up to 10 percent with
families above. A program may subtract housing costs above 30 percent of
income. Places are limited; ask for the waiting list.

Source: [45 CFR 1302.12](https://www.ecfr.gov/current/title-45/subtitle-B/chapter-XIII/subchapter-B/part-1302/subpart-A/section-1302.12).

## Lifeline

$9.25 a month off phone or internet service, more on Tribal lands, one per
household. Qualify with income at or below 135 percent of the guideline
($36,882 a year for 3 in 2026) or with SNAP, Medicaid, SSI, federal public
housing help or the Veterans Pension and Survivors Benefit. Recertify every
year. Oregon and Texas run their own applications.

Sources: [Lifeline, how to qualify](https://www.lifelinesupport.org/how-to-qualify/),
47 CFR 54.403 and 54.409.

## LIHEAP

Help with heating and cooling bills, crises and shutoffs. Federal law lets
a state serve households on TANF, SSI, SNAP or certain needs-tested
veterans payments, or with income up to the greater of 150 percent of the
guideline or 60 percent of state median income; a state may not refuse a
household under 110 percent for income alone. Each state sets its limit in
that range and opens and closes applications as funds allow. The National
Energy Assistance Referral line, 1-866-674-6327, finds the local office.

Sources: [42 U.S.C. 8624](https://www.law.cornell.edu/uscode/text/42/8624),
[LIHEAP](https://acf.gov/ocs/programs/liheap).

## SSI

Monthly cash for people 65 or older, blind or disabled (children too) with
little income and few resources. 2026 federal benefit rate: $994 a month
for one person, $1,491 for a couple. SSA ignores $20 of most income and
$65 of earnings plus half the rest; the payment is the rate minus countable
income. Resources up to $2,000 for one person or $3,000 for a couple; a
home and usually one car do not count. Some states add a supplement. SSI
brings Medicaid in most states, and a household where everyone gets SSI is
categorically eligible for SNAP.

Example: $800 a month of Social Security and nothing else gives $780
countable and a payment of about $214.

Sources: [90 FR 49047](https://www.federalregister.gov/documents/2025/11/03/2025-19763/cost-of-living-increase-and-other-determinations-for-2026),
20 CFR 416.1112, 416.1124 and 416.1205.

## TANF

Cash help and services for families with children, under state names
(CalWORKs, Colorado Works, Work First). Each state sets its income limit,
asset test and benefit; many limits are well below the poverty guideline.
Federal rules add work requirements and a 60-month lifetime limit that a
state may shorten. The screen links the state's program and marks TANF
"check-state".

Source: [ACF, Help for Families](https://acf.gov/ofa/data/map/about/help-for-families).

## Earned income tax credit and child tax credit

Claimed on a federal tax return, not applied for at an agency. Hand over to
the tax-credits skill if it is installed, or see the
[IRS EITC page](https://www.irs.gov/credits-deductions/individuals/earned-income-tax-credit-eitc)
and [child tax credit page](https://www.irs.gov/credits-deductions/individuals/child-tax-credit).
