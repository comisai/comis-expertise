# Closing costs: the HMDA benchmark

Most mortgage lenders report each application to the government under the
Home Mortgage Disclosure Act (HMDA), and the public loan file carries the
Closing Disclosure's cost figures for each reported loan. `home bench` reads one
county's loans for one year and gives the spread of costs and rates, so the
owner can see where their Loan Estimate sits among real local loans.

## What the figures are

From `data/hmda.json` (12 CFR 1003.4(a)(17)-(21) and 1026.38(f)):

- **Total loan costs**: the Closing Disclosure's "Total Loan Costs
  (Borrower-Paid)", the total of sections A to C: origination charges,
  services the borrower could not shop for, and services they could shop
  for. Compare with section D of the Loan Estimate. Not included: recording
  fees and transfer taxes, prepaid interest and insurance, escrow deposits,
  owner's title insurance and other "Other Costs", and anything the seller
  or someone else paid.
- **Origination charges**: section A, borrower-paid.
- **Discount points**: the points paid to lower the rate, in dollars. Shown
  only for loans that paid points.
- **Lender credits**: shown only for loans that got credits.
- **Interest rate**: the note rate.
- **Share of the loan**: total loan costs divided by the loan amount.

## Default filters

Originated loans for the purpose given (`purchase`, `refinance`,
`cash-out`), first liens, one unit, not open-end, not reverse, not for
business, principal residence (unless `--any-occupancy`), 360-month term
(unless `--term any` or another term), any loan type (unless `--product`).
Narrow it to match the owner's loan as closely as the data allows: points,
credit score and the month of the rate lock still differ.

## Caveats to give with every benchmark

1. It is a benchmark from reported loans, not a quote and not a test of
   whether a fee is fair. A cost above the median is a reason to ask, not a
   finding.
2. Points buy a lower rate, so total loan costs and rates move against each
   other. Compare costs and rates together.
3. Rates moved during the year; the latest full year may differ from today.
4. HMDA rounds property values to the midpoint of the nearest $10,000, and
   in the 2024 and 2025 county files every loan amount also ended in 5,000,
   so the share-of-loan figure is approximate.
5. Some lenders and loans are not reported, and in a county with few loans
   the median is noisy. Say how many loans matched.

## Folklore to label as such

- "Closing costs are 2 to 5 percent of the price": no primary source was
  found. In Boulder County, Colorado, 2024 purchase loans had median total
  loan costs of $4,046, 0.88% of the loan amount, before taxes, prepaids
  and escrow (HMDA, checked 2026-10-15).
- "Paying points always pays off": it depends on how long the owner keeps
  the loan; use `home compare`.

## Network and the Gate

`home bench` makes two keyless GETs: a count from
`ffiec.cfpb.gov/v2/data-browser-api/view/aggregations` and the loans from
`.../view/csv`, which redirects to `files.ffiec.cfpb.gov`. It checks that
the number of loans read matches the count, and keeps the last five reads
in the store so a repeat question does not read again (`--refresh` reads
again). If the Gate refuses either host, the command says so; ask the
owner whether this worker may read it, or ask them to download the county
file from https://ffiec.cfpb.gov/data-browser/ themselves.
