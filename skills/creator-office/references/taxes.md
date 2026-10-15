# Taxes for a self-employed creator (US federal)

Creator income usually arrives with no tax withheld, so the owner pays as
they go, four times a year, and sets money aside from each payment. This
file explains what `creator tax` computes. It is an estimate for the owner
and their tax preparer, not tax advice. State and local taxes, and other
countries, are not covered.

## The set-aside

```text
creator tax setaside --year 2026 --profit 50000 [--wages 0] [--status single]
  [--income-rate 12] [--state-rate 4] [--paid 2000]
creator tax setaside --year 2026 --from-ledger --expenses 8000
```

The lines follow the self-employment tax worksheet in Form 1040-ES:

1. **Net profit** for the year (income less business expenses; Schedule C
   line 31 on the return). With `--from-ledger`, income from the ledger less
   `--expenses`.
2. **Net earnings** = net profit x 92.35%. Under $400, there is no
   self-employment tax.
3. **Medicare part** = net earnings x 2.9%.
4. **Social security part** = the smaller of net earnings and (the year's
   wage base less W-2 wages already taxed for social security) x 12.4%. The
   wage base is $176,100 for 2025 and $184,500 for 2026.
5. **Self-employment tax** = 3 + 4 (15.3% until the wage base is reached).
6. **Deduction for half** the self-employment tax. It lowers income tax, not
   this tax.
7. With `--status`: the **additional Medicare tax** of 0.9% on net earnings
   above $200,000 (single, head of household, qualifying surviving spouse),
   $250,000 (married filing jointly) or $125,000 (married filing
   separately), less wages (Form 8959).
8. With `--income-rate` and `--state-rate`: the owner's own rates applied to
   net profit less the deduction. The skill holds no income tax brackets;
   the rate comes from last year's return or the preparer.

The result is the year's set-aside, its share of profit (set that share
aside from every payment that comes in), and what is still to pay across the
remaining due dates after `--paid`.

The command refuses a year without verified figures. The 2027 wage base
appears on the 2027 Form 1040-ES; add it to `references/data/tax.json` with
its source when the IRS publishes it.

## Estimated tax payments

`creator tax dates --year <y>` lists the four due dates. For a calendar-year
taxpayer they are 15 April, 15 June and 15 September of the year and
15 January of the next. A date on a Saturday, Sunday or legal holiday
(including a District of Columbia holiday such as Emancipation Day, 16
April) moves to the next business day. The IRS published 2025 dates of 15
April, 16 June (15 June was a Sunday), 15 September 2025 and 15 January
2026, and 2026 dates of 15 April, 15 June, 15 September 2026 and 15 January
2027. The January payment can be skipped if the return is filed and the
balance paid by 31 January (moved to the next business day when needed).

Who must pay, and avoiding the penalty (Form 1040-ES; IRS, Estimated taxes):

- generally anyone who expects to owe $1,000 or more after withholding and
  refundable credits;
- the penalty is generally avoided by paying the smaller of 90% of this
  year's tax or 100% of last year's tax (110% if last year's AGI was over
  $150,000, or $75,000 married filing separately);
- with income that arrives unevenly, as creator income often does, the
  annualized income installment method (Form 2210, Schedule AI) can lower
  or remove a penalty. That is a question for the preparer.

The owner pays online at IRS.gov, by phone, with the IRS app or by mail. You never pay.

## Forms 1099

`creator tax forms --year <y>` totals the ledger by payer:

- A business that pays the owner for services in the course of its business
  generally files Form 1099-NEC when the year's payments reach $600 (paid in
  2025) or $2,000 (paid in 2026). From 2027 the $2,000 is adjusted for
  inflation; the skill has no 2027 figure yet.
- Royalties of $10 or more go on Form 1099-MISC.
- Payments by card or through a payment app are reported by the payment
  company on Form 1099-K, not by the payer. The company must file one when
  the year's payments are more than $20,000 and more than 200 transactions,
  and may send one for less.
- All income is taxable and must be reported whether or not a form arrives.
  With the higher threshold, fewer forms will arrive, so the ledger is the
  owner's real record.

## Records

Keep, for each payment: the invoice or statement, the payer, the date and
the amount; and receipts for business costs. Which costs are deductible is
the preparer's call. Send the preparer the ledger (`creator income list
--year <y> --json`), the set-aside summary and any forms received.

## Getting help

A CPA or an enrolled agent can prepare the return and answer questions about
deductions, the business structure and state taxes. The IRS explains how to
choose a preparer on IRS.gov. Point the owner to a professional for an IRS
notice, back taxes, payroll for a team, a business entity, or income from
outside the US.

## Sources

- IRS Form 1040-ES (2026) and (2025): payment due dates, the general rule,
  higher income taxpayers, the self-employment tax worksheet and the social
  security wage base, https://www.irs.gov/pub/irs-pdf/f1040es.pdf and
  https://www.irs.gov/pub/irs-prior/f1040es--2025.pdf
- IRS, Estimated taxes, https://www.irs.gov/businesses/small-businesses-self-employed/estimated-taxes
- IRS, Self-employment tax (Social Security and Medicare taxes),
  https://www.irs.gov/businesses/small-businesses-self-employed/self-employment-tax-social-security-and-medicare-taxes
- 26 U.S.C. 7503, https://www.law.cornell.edu/uscode/text/26/7503, and
  D.C. Code 1-612.02, https://code.dccouncil.gov/us/dc/council/code/sections/1-612.02
- IRS Publication 1099 (2026), https://www.irs.gov/pub/irs-pdf/p1099.pdf
- Instructions for Forms 1099-MISC and 1099-NEC (Rev. December 2026),
  https://www.irs.gov/pub/irs-pdf/i1099mec.pdf
- IRS, Understanding your Form 1099-K, https://www.irs.gov/businesses/understanding-your-form-1099-k,
  and Fact Sheet FS-2026-07 (March 2026)
