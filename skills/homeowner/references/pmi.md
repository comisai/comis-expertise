# Private mortgage insurance (PMI)

The Homeowners Protection Act of 1998 (12 U.S.C. 4901-4905) sets when
borrower-paid private mortgage insurance must come off. Every rule below is
in `data/hpa.json` with its citation; `home pmi` applies them.

## Does the Act apply?

All of these must be true:

- a loan closed on or after July 29, 1999;
- on a one-unit home that is the owner's principal residence;
- with **private** mortgage insurance that the **borrower** pays.

Not covered:

- **FHA, VA and USDA loans.** Their insurance or guarantee is not private
  mortgage insurance under the Act. FHA's annual premium follows FHA's own
  rules; ask the servicer (`--insurance fha|va|usda`).
- **Lender-paid mortgage insurance**, usually built into a higher rate. It
  cannot be cancelled under the Act and ends only at refinance or payoff
  (`--insurance lender`). The lender must have said so in writing before
  the loan commitment.
- Second homes, investment property and two- to four-unit homes. The
  servicer or investor may still have its own removal policy; ask.

## Original value

The lesser of the contract price and the appraisal at closing. For a
refinance, only the appraisal the lender relied on. Give both `--price`
and `--appraisal`; the command takes the lesser.

## The three dates

1. **The owner may ask to cancel** from the date the balance is first
   scheduled to reach 80% of original value, or the date it actually
   reaches 80% through payments, whichever comes first. Extra payments
   bring the second date forward (`--extra`, `--balance`). The request must
   be in writing, and the owner must:
   - have a good payment history: no payment 60 or more days late in the
     year that began two years before the request (or the 80% date, if
     later), and none 30 or more days late in the last year;
   - be current;
   - give evidence the holder asks for that the value has not fallen below
     original value (often an appraisal the owner pays for; ask what kind);
   - certify there is no second mortgage or other junior lien.
2. **PMI ends automatically** on the date the balance is first scheduled to
   reach 78% of original value, if the owner is current; if not, on the
   first day of the month after the owner becomes current. This date uses
   the original schedule only: extra payments do not move it.
3. **PMI ends at the latest** on the first day of the month after the
   midpoint of the loan's term (month 181 of a 30-year loan), if current.

After automatic or final termination, no premium may be charged more than
30 days later, and the servicer must return unearned premiums within 45
days.

**High-risk loans.** For a loan the lender classed as high-risk at closing,
the 80% and 78% rules do not apply. If the loan was within the conforming
limit, Fannie Mae and Freddie Mac guidelines decide; if above it, PMI ends
when the balance is first scheduled to reach 77%. The midpoint rule applies
either way (`--high-risk`, `--nonconforming`).

**Adjustable rates and modifications.** For an adjustable-rate loan the
dates follow the amortization schedule then in effect; after a loan
modification they are recalculated on the new terms. The command assumes a
fixed rate and the schedule set at closing; for anything else, ask the
servicer for its schedule.

## How the command counts

It builds the schedule rounded to cents each month and finds the first
payment that brings the balance to or below 80%, 78% (and 77% for a
high-risk loan above the limit) of original value. It takes the
amortization period as starting one month before the first payment, so
the midpoint date is the due date of payment 181 on a 360-month loan with
payments on the first of the month. The servicer's own schedule governs;
if its dates differ, ask why.

## Beyond the Act

Many investors and servicers let an owner remove PMI earlier on a new
appraisal showing more equity, for example after improvements or price
growth. Those are investor policies, not the Act, and this skill carries no
figures for them. Ask the servicer for its written policy.

## The request

Use the PMI letter in `references/letters.md`. Send it to the servicer's
address for correspondence (on the monthly statement), keep a copy and the
proof of sending, and track the date: `home track add --kind pmi --label
"PMI request sent" --due <date plus 30 days>`. If the servicer refuses
without reason, the owner can complain to the CFPB
(`references/getting-help.md`).
