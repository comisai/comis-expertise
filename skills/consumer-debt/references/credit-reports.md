# Credit-report disputes: the FCRA

Information for the owner, not legal advice. Sources: the Fair Credit
Reporting Act, 15 U.S.C. 1681 and following (US Code, 2023 edition), and
Regulation V, 12 CFR 1022.43 (eCFR, in force 2026-10-13). Rules and
citations are in `data/credit.json`.

## 1. Get the reports

Each nationwide bureau must give a free report every 12 months through
AnnualCreditReport.com or 1-877-322-8228 (15 U.S.C. 1681j(a)); the FTC says
the bureaus also allow a free check there once a week. That site is the
only one authorized to fill these orders. Read each report for accounts
the owner does not recognize, wrong balances or statuses, wrong dates of
first delinquency, paid debts shown as owing, and old items past the
reporting limit.

## 2. Dispute with the bureau

- **What to send.** Name and address, each error with the account number
  and why it is wrong, a copy of the report with the items circled, and
  copies (not originals) of proof. Use `debt letter bureau`. Disputes are
  free. Online and phone disputes are allowed too; a letter leaves a record.
- **The clock.** The bureau must finish the reinvestigation before the end
  of the 30-day period that begins on the day it receives the dispute
  (1681i(a)(1)(A)): the day of receipt is day one, so the last day is 29
  days after receipt. Up to 15 more days may be added if the owner sends
  relevant information during the 30 days, unless the item is corrected or
  found unverifiable in time (1681i(a)(1)(B)-(C)). A dispute made after a
  free annual report may take up to 45 days after receipt (1681j(a)(3)).
- **Along the way.** The bureau must tell the furnisher within 5 business
  days (1681i(a)(2)); if it finds the dispute frivolous it must say so
  within 5 business days, with what it needs (1681i(a)(3)).
- **Results.** Written results within 5 business days after it finishes,
  with a new report if the file changed (1681i(a)(6)). On request, a
  description of how it checked, within 15 days (1681i(a)(7)).
- **Reinsertion.** A deleted item can return only if the furnisher
  certifies it, and the bureau must tell the owner within 5 business days
  (1681i(a)(5)(B)).
- `debt deadline bureau --received <date> [--new-info] [--free-report]`
  computes the dates; use the delivery date, not the mailing date.

## 3. Dispute with the furnisher

The CFPB advises disputing with both the bureau and the company that
reported the item. A direct dispute must go to the furnisher's address for
disputes, identify the account, say what is wrong and why, and include the
documents it reasonably needs (15 U.S.C. 1681s-2(a)(8)(D); 12 CFR
1022.43(c)-(d)). The furnisher must investigate and report back within the
period a bureau would have (1022.43(e)). It need not investigate disputes
about identifying details, employers, inquiries, public records or fraud
alerts, disputes prepared by a credit repair organization, or repeats with
no new information (1022.43(b), (f)); it must say so within 5 business days.
Use `debt letter furnisher` and `debt deadline furnisher`.

## 4. If the dispute fails

The owner may add a brief statement to the file; the bureau may limit it
to 100 words if it helps write it (1681i(b)). `debt lint <file> --kind
statement` enforces 100 words. The owner can ask the bureau to send the
correction or the statement to anyone who got the report in the last six
months, or two years for a job (1681i(d)). Next steps: a CFPB complaint,
or a consumer attorney. An FCRA lawsuit must be brought by the earlier of
2 years after discovery and 5 years after the violation (1681p).

## 5. How long items stay

Collection accounts, charge-offs and most negative items may not be
reported once more than seven years old; for a delinquent account the seven
years start 180 days after the delinquency began (1681c(a)(4), (c)(1)).
Bankruptcies may stay ten years. The limits do not apply to reports for
credit or life insurance of $150,000 or more or a job paying $75,000 or
more (1681c(b)). `debt deadline reporting --delinquency <date>` estimates
the date. A wrong first-delinquency date is itself an error to dispute.

## 6. Medical debt and state law

There is no federal ban on reporting medical debt: the CFPB's 2025 rule was
vacated on 11 July 2025. The bureaus' own policy (not law), as the CFPB
described it in January 2025, leaves off medical collections under $500,
under a year old, or paid. Veterans' medical debt has statutory limits
(1681c(a)(7)-(8)). The CFPB's October 2025 interpretive rule says the FCRA
generally preempts state credit-reporting laws, so state medical-debt
limits may be contested.

## 7. What the skill does not do

- It does not promise deletion, use "credit repair" tactics, or file
  disputes. A credit repair company may not charge before it has fully
  performed the service (15 U.S.C. 1679b(b)); one that asks for money first,
  or promises to remove accurate information, is a warning sign.
- Identity theft has its own process (an FTC report at IdentityTheft.gov,
  blocks and fraud alerts); point the owner there.
- Specialty reports (tenant screening, check, employment) and state law are
  not covered.
