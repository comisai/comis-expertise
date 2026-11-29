# Comparing loan offers

The only fair comparison is Loan Estimate against Loan Estimate, for the
same loan amount, term, product and lock period, ideally issued the same
day. Ask the owner for each lender's Loan Estimate, not a quote sheet.

## Rate, points, credits and APR

- **Rate**: the note rate that sets the monthly principal and interest.
- **Points**: an upfront charge paid to the lender to lower the rate,
  shown on page 2, section A, as "% of Loan Amount (Points)" and in
  dollars (12 CFR 1026.37(f)(1)(i)). One point is 1% of the loan amount.
- **Lender credits**: the reverse: the lender pays part of the closing
  costs in exchange for a higher rate (page 2, section J).
- **APR**: the cost of credit as a yearly rate over the full term,
  counting finance charges such as points, most lender fees and mortgage
  insurance. The Loan Estimate itself says: "Your costs over the loan term
  expressed as a rate. This is not your interest rate." (12 CFR
  1026.37(l)(2)). Because it spreads the upfront charges over 30 years, it
  flatters points when the owner will sell or refinance sooner.
- **In 5 Years** (page 3): the total the owner will have paid in principal,
  interest, mortgage insurance and loan costs after 60 payments, and the
  principal paid off (12 CFR 1026.37(l)(1)). Total paid minus principal
  paid off is the five-year cost; `home compare --hold 5` with `fees` set
  to section D minus the points should come close to it.

## `home compare`

Give each offer as `name=...,rate=...,points=...,fees=...,credits=...`,
plus `apr=` to check the stated APR, and `mi=` (monthly mortgage
insurance) with `mi_months=` if it ends. Use the same fee basis for every
offer: section D (total loan costs) minus the points is the cleanest.

The command reports, for each offer:

- the monthly payment;
- the cost over the holding period: points plus fees minus credits,
  plus interest and mortgage insurance while the owner holds the loan.
  Principal is not a cost; it becomes equity;
- the balance left at the end of the holding period;
- an APR estimate (actuarial method, equal payments, every fee treated as
  a finance charge, no mortgage insurance). A stated APR more than 1/8
  point away is a question for the lender, not a finding of error;
- for each offer with more upfront cost than the cheapest-upfront one, the
  month when its lower interest has paid back the difference;
- the cheapest offer at 3, 5, 7 and 10 years and the full term.

How long the owner keeps the loan decides the answer. Ask, and show the
holding-period table: people sell, move and refinance, and the owner's own
plans are the input that matters.

## Conforming limits (`home limits`)

Fannie Mae and Freddie Mac buy only loans at or under the conforming limit
for the county and number of units. Larger loans are "jumbo" loans, often
priced differently. The 2026 one-unit baseline is $832,750 and the ceiling
in high-cost areas is $1,249,125; Alaska, Hawaii, Guam and the US Virgin
Islands have a baseline of $1,249,125 (FHFA, announced 2025-11-25). For
2027 the baseline is $855,400 and the ceiling $1,283,100; in Alaska,
Hawaii, Guam and the US Virgin Islands the baseline is $1,283,100 and the
ceiling $1,924,650 (FHFA, announced 2026-11-24). The
county table in `data/loan-limits.json` comes from FHFA's list for each
year. FHFA announces the next year's limits in late November; until the
file is refreshed, the command refuses a year it does not have. FHA and VA
use their own limits, not covered here.

## What this skill does not do

It does not shop for rates, recommend a lender, lock a rate or say which
loan to choose. Rate-lock terms, lock-extension fees and float-down options
vary by lender; the owner asks each lender in writing.
