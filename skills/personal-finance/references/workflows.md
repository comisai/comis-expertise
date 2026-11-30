# Workflows

`SKILL.md` keeps the rules and a one-line summary of each workflow; the steps are here.

## Workflow: where the money goes

1. `money categorize <file>` runs the owner's rules. Categories already in
   the file are kept; disagreements come back as `conflicts`.
2. `money learn <file>` suggests rules from the owner's repeated
   categorizations. Show each suggestion; run its `command` only after the
   owner says yes. Write rules by hand with `money rule add` (syntax in
   `references/transactions.md`); check one with `money rule test`.
3. Mark category kinds once: `money category set '<name>' --kind
   essential|flexible|income|saving|transfer`, and budgets with `--budget`.
4. `money spending <file>` gives spending by category (or `--by payee`)
   and month; `money summary <file> --month <YYYY-MM>` gives cash flow,
   savings rate and budget against actual.
5. `money emergency <file> --cash <n>` gives the months the owner's cash
   covers at their own average spending. Ask for their target in months;
   add `--target-months <n>` to see the gap. See `references/cash-flow.md`.

## Workflow: retirement and investing

1. Ask for annual spending, savings, balances and the assumptions the owner
   wants to test. `money fire` gives the target and years to reach it;
   `money withdraw` shows how long a portfolio lasts across several real
   returns. Read `references/retirement.md` before explaining them.
2. `money fees` shows what yearly fees cost over time.
3. `money rebalance <holdings.csv>` checks the 5/25 bands (or the owner's)
   and, with `--new-money <n>`, where new money goes without selling.

## Workflow: Social Security

1. Ask for the owner's birth date and the benefit at full retirement age
   from their Statement (that is the primary insurance amount). For a
   couple, both.
2. `money ss benefit --pia <n> --born <date>` shows every claiming age;
   `--at <age or month>` shows the working for one.
3. `money ss breakeven ... --early <age> --late <age>` gives the break-even
   age and lifetime totals; add `--discount <pct>` to test a real discount
   rate. `money ss spouse` gives spouse's benefits; `money ss earnings`
   shows benefits withheld while working before full retirement age.
4. Explain with `references/social-security.md`, including what the
   command leaves out (survivor benefits among them). Suggest the owner
   confirm with Social Security before filing.
