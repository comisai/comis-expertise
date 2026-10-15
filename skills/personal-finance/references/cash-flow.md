# Spending, cash flow, budgets and emergency months

All of these run the owner's rules over the file first (add `--raw` to use
the file's categories as they are) and count each transaction by its
category's kind (`references/transactions.md`).

## Spending

`money spending <file>` shows, for each month in the file:

- `income`: money in to `income` categories;
- `spent`: money out to `essential`, `flexible` and uncategorized spending,
  less refunds to the same categories;
- `saved`: money moved to `saving` categories;
- `net`: income plus uncategorized money in, less spending.

Then a table of categories (or payees with `--by payee`) with each month,
the total and the monthly average, largest first. `kinds_not_set` lists
categories that have no kind yet; they count as flexible spending.

A month at either end of the file may be partial. Say so when it is.

## Cash flow and budgets

`money summary <file> --month <YYYY-MM>` shows one month: income, other
money in, essential, flexible and uncategorized spending, money moved to
saving, net and the savings rate (net divided by all money in). Without
`--month` it picks the latest finished month in the file.

Budgets are monthly amounts the owner sets with `money category set
'<name>' --budget <n>`. The summary lists each budget with spent, left,
percent used and whether it is over, then spending in categories without a
budget. A budget is the owner's plan; never propose amounts as targets.
When asked to help set one, show the owner's own average from `money
spending` and let them choose.

## Emergency months

`money emergency <file> --cash <n>` divides the cash the owner sets aside
by their average monthly spending over the last finished months in the
file (six by default, `--months <n>` to change). When categories are
marked `essential`, it also shows the months covered by essential spending
alone, which is what an emergency would really have to pay.

The command sets no target. How many months to hold depends on the
owner's job security, household, insurance and other resources; it is
their choice. Ask for it, then run with `--target-months <n>` to see the
amount and the gap. Point out a month with a one-off cost or very few
transactions in `months_used`, since it moves the average.

Use the cash the owner actually keeps for emergencies (for example a
savings account balance from the `simplefin` skill), not investments.
