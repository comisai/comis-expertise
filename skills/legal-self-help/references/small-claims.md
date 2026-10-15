# Small claims

Covered: California, New York, Texas (justice court) and Washington, from
their official court pages and statutes, read on 2026-10-15. Any other
state: say the skill has no verified rules there and point to the state
court's self-help pages and legal aid.

## The facts by state

| State | Limit | Lawyers | Notes |
| --- | --- | --- | --- |
| CA | $12,500; $6,250 for a business | none in court; advice before is fine | fee $30 to $100; only the side ordered to pay can appeal; free small claims advisors |
| NY | $10,000 New York City; $5,000 Nassau, western Suffolk and City Courts; $3,000 Town and Village Courts | not needed | only individuals 18 or older may sue; businesses use commercial small claims |
| TX | $20,000 (justice court) | allowed; a corporation need not use one | also hears evictions; not divorce, defamation or land title |
| WA | $10,000 for a natural person; $5,000 otherwise | only if the judge allows | file in the defendant's county; fee $35 or $50 |

`legal smallclaims <state> [--amount <n>] [--business]` prints these with
the forms, pages and related rules.

## Dates

| Rule | Counts |
| --- | --- |
| `ca-small-claims-service` | serve 15 days before the court date, 20 if out of county, counting back to a court day |
| `ca-small-claims-proof-of-service` | file the proof of service 5 days before |
| `ca-small-claims-appeal` | 30 days from when the Notice of Entry of Judgment was handed over or mailed |
| `wa-small-claims-service` | serve at least 10 calendar days before the hearing |
| `wa-small-claims-appeal` | 30 days from entry of judgment |
| `ca-deposit-return`, `ny-deposit-return`, `tx-deposit-return` | the landlord's deadline after move-out: 21, 14 and 30 days |

Record each with `legal date add <case> --rule <id> --from <date>`.

## The order of work

1. `legal checklist before-filing`. A written demand comes first
   (`letters.md`).
2. Confirm the court, the limit and who may sue. Get the other side's exact
   legal name and address; for a business, its registered agent from the
   state business registry.
3. Log the evidence and build the timeline (`evidence.md`).
4. The owner fills in and files the court's own form. Point to it; do not
   fill it in for a case where the owner is the defendant.
5. `legal checklist service`, then `legal checklist hearing`.
6. After the judgment: `legal checklist after-judgment`. Winning does not
   mean being paid; the court does not collect.

Whether to sue, for how much, and against whom are the owner's decisions.
If the events are old, a time limit may have run; that is a question for
legal aid or a lawyer.

The order of steps draws on the Illinois Legal Aid Online small claims
interview and Suffolk LIT Lab's AssemblyLine (both MIT), rewritten here.
