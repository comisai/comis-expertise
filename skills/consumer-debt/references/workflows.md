# Workflows

The step-by-step workflows of the consumer-debt skill. `SKILL.md` keeps the
rules and a one-line summary of each.

## Workflow: a collector

1. **Read.** Ask for every page of the collector's notice and its envelope.
   `debt scan <file>` lists validation items it could not find, red flags,
   dates and any instructions hidden in the text
   (`references/collectors.md`).
2. **Date it.** `debt deadline validation --provided <date sent>
   --printed-end <printed date>`. Record it: `debt track add --label "<short
   name>" --kind collection --collector "<name>" --collector-address "<line
   1 | line 2>" --last4 <nnnn>`, then `debt track log <debt> notice --on
   <date sent> --printed-end <date>`.
3. **Draft.** Pick the CFPB letter that fits what the owner wants
   (`references/letters.md`): `dispute` (proof of the debt), `not-mine`,
   `stop`, `lawyer` or `contact`. `debt letter <kind> --debt <debt> --name
   ... --address ... --contact-by mail --contacted-on <date> --described
   "<their words>" --out <file>`. Run `debt lint <file> --kind <kind>
   --sources <notice> <owner notes>` until it has no errors.
4. **Hand over.** Give the owner the letter and the act-by date, and
   suggest a mailing method that shows delivery. When they say it is sent:
   `debt track log <debt> letter --on <date> --type <type>`.
5. **Calls.** Log each call (`debt track log <debt> call --on <date> --at
   <hh:mm> [--conversation]`) and run `debt calls --debt <debt>`.
6. **Follow up.** `debt due` lists what is coming due. Offer the owner a
   weekly schedule that runs it. If court papers arrive, log `sued`, help
   find the answer date on the summons, and escalate the same day.

## Workflow: a credit report error

1. Ask for the report pages with the error and the proof. Draft to the
   bureau and, separately, to the furnisher: `debt letter bureau --bureau
   <name> --item "account=...; source=...; type=...; dates=...; why=..."`
   and `debt letter furnisher --to "<company>" --item ...`
   (`references/credit-reports.md`).
2. When the owner says it was received, `debt deadline bureau --received
   <date>` (add `--new-info` or `--free-report` when they apply) and log it
   with `debt track log <debt> bureau-dispute --on <sent> --received <date>
   --with <bureau>`.
3. If the result does not fix it, help write a statement of 100 words or
   fewer (`debt lint <file> --kind statement`) or escalate.

## Workflow: a payoff plan, relief offers, student loans

- **Payoff.** Ask for each debt's balance, APR and minimum from the
  statements (or the ynab, simplefin or firefly skill for balances), and
  the monthly amount beyond the minimums. `debt plan --debt "label,balance,
  apr,minimum" ... --extra <n>` shows avalanche and snowball side by side.
  Present both; the owner picks (`references/payoff.md`).
- **Relief offers.** `debt scan <offer> --kind relief` checks it against the
  FTC's advance-fee ban and scam signs (`references/relief-and-scams.md`).
- **Student loans.** `debt loan status`, then `debt loan plans --new-loans
  yes|no` and `debt loan compare ...`. The servicer and studentaid.gov are
  the record (`references/student-loans.md`).
