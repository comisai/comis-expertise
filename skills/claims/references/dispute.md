# When the offer is low or the claim is denied

Information for the owner's decision, not legal advice. Start with the
facts: the insurer's estimate line by line, the owner's inventory and
estimates, and the policy language. Many disputes are about scope (what is
included), price (unit costs) or depreciation, and get fixed by showing the
missing item or the real price.

## Order of steps

1. **Get the insurer's numbers.** Ask in writing for its estimate, line by
   line, any depreciation worksheet, and the policy language it relied on.
   California requires an insurer to share the documents a settlement rests
   on and to itemize and explain depreciation (10 CCR 2695.9(d) and (f)).
2. **Compare.** `claim compare <n> --offer <amount> --estimate <contractor
   total> --deductible <amount>` shows the owner's documented loss, the
   offer and the gap. The figures are saved on the claim for the letter and
   the lint.
3. **Fill gaps.** Missing rooms, unvalued lines (`claim items`), photos and
   a written contractor estimate on letterhead with line items.
4. **Write.** `claim letter <n> --kind dispute --out <file>` drafts a
   factual request to reconsider, listing the documented amounts and asking
   for the insurer's reasons. The owner edits, signs and sends it with the
   enclosures.
5. **Supplement.** Damage found later (during tear-out, for example) goes in
   as a supplemental claim: add the new lines, then `claim letter <n>
   --kind supplement --since <date>`. In Florida, notice of a supplemental
   claim is due within 18 months of the loss, and the insurer has 60 days to
   pay or deny it.

## Appraisal

Most property policies have an appraisal clause for disputes about the
amount of loss (not about whether something is covered). The common shape,
as in California's standard fire policy (Insurance Code 2071) and the NFIP
Dwelling Form (VII.M):

- Either side asks in writing. Each names a competent, impartial appraiser
  within 20 days. The two appraisers pick an umpire; if they cannot agree
  in 15 days, a judge picks one.
- The appraisers value each item; where they differ, the umpire decides. An
  award signed by any two of the three sets the amount.
- Under California's standard policy, each side pays its own appraiser and
  half the umpire and other appraisal costs.
- In California, appraisal is informal (no formal discovery), and after a
  government-declared disaster either side may ask for appraisal but
  neither can force it.
- For an NFIP claim, an issue that goes to a FEMA appeal can no longer go to
  appraisal, and the reverse (44 CFR 62.20(c)).

Read the owner's own policy: the clause decides how appraisal works for
them. Appraisal costs money and can bind the owner on the amount; whether to
use it is the owner's decision, ideally after talking to a public adjuster
or attorney.

## Mediation

Florida's Department of Financial Services runs a mediation program for
disputed residential claims, paid for by the insurer, available before
appraisal or a lawsuit (Fla. Stat. 627.7015; Division of Consumer Services,
1-877-693-5236, https://www.myfloridacfo.com/division/consumers/mediation).
Other states may have programs; ask the state department.

## Complaint to the state

The state insurance department reviews how an insurer handles a claim. It
does not act as the owner's lawyer and usually cannot order a payment
amount, but insurers must answer its inquiries. `claim letter <n> --kind
complaint --out <file>` drafts a dated timeline with every clock the record
shows as missed, and names the department's complaint page from `claim
states`. The owner files it on the department's site. For an uncovered
state, find the department through NAIC.

## Lawsuits

Lawsuit deadlines can be short and are counted in ways only a lawyer should
settle: California's standard policy says 12 months after the loss (24 for
a state of emergency); NFIP says one year after the written denial; Florida
says five years after the loss, with a required notice first. When a
lawsuit deadline is within a few months, or the insurer alleges fraud or
misrepresentation, the owner should talk to an attorney now
(`references/getting-help.md`).
