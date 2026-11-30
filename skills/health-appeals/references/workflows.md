# Workflows

The step-by-step workflows of the health-appeals skill. `SKILL.md` keeps the rules
and a one-line summary of each.

## Workflow: a denial

1. **Read.** `appeal scan <letter> [--plan <plan>]` gives the reason, plan
   hints, automated-review language, what the notice may be missing and
   what to request and gather. Confirm the plan type with the owner
   (`references/appeal-process.md`, `appeal plans`).
2. **Date it.** `appeal deadline --plan <plan> --notice-date <date>`
   (`--urgent` when waiting could seriously harm health; then help the
   owner ask for the expedited appeal by phone today). Record it:
   `appeal track add --plan <plan> --notice-date <date> --label "<short
   name>" --service pre|post --state <ST>`. If the notice prints a
   deadline, log it: `appeal track log <case> deadline --on <date>`.
3. **Quick fixes first.** A coding error goes to the provider's billing
   office for a corrected claim. A medical-necessity or prior-authorization
   denial may end with a peer-to-peer review the clinician requests. Keep
   the appeal clock running meanwhile.
4. **Gather.** Draft the claim-file request and the request to the
   clinician for a letter of medical necessity (`references/letters.md`).
   Log them: `appeal track log <case> records-requested`.
5. **Draft.** Write the appeal from the template in
   `references/letters.md`, answering the quoted reason point by point.
   Add laws from `appeal citations --plan <plan> --state <ST>`, and the
   automated-review paragraphs if `scan` flagged that language. Run
   `appeal lint <draft> --denial <letter> --records <file>` until it
   passes.
6. **Hand over.** Give the owner the letter, the enclosures list, the
   address or fax from the denial, and the deadline. When they say it is
   sent, run `appeal track log <case> filed --on <date>`.
7. **Follow up.** `appeal due` lists filings and decisions coming due and
   late decisions. Offer the owner a weekly schedule that runs it. Record
   each decision with `appeal track log <case> decision --outcome
   upheld|overturned|partial --on <date>`; the tracker moves to the next
   level and its deadline.
8. **Escalate.** After a final denial: external review
   (`references/external-review.md`) or the program's next level. For a
   plan that breaks the rules, draft a complaint to the regulator from
   `appeal regulator <ST> --plan <plan>`.

## Workflow: a bill

1. Ask for the itemized bill and, if insured, the EOB. Check that the
   claim went to insurance and that the bill matches the EOB.
2. `appeal bill <csv or text> [--from <date> --to <date>] [--total <n>]
   [--first-statement <date>] [--gfe <n> --bill-date <date>]` audits the
   lines and lists the charity-care and No Surprises Act questions.
3. Screen for charity care before negotiating; check the No Surprises Act
   before paying any out-of-network bill (`references/medical-bills.md`,
   `references/surprise-billing.md`).
4. Draft the dispute or the assistance application cover letter; the
   owner sends it. Track the charity-care window with
   `appeal track add --bill --notice-date <first statement date> --label
   "<short name>"`.
