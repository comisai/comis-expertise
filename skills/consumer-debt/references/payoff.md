# Payoff plans

Figures for the owner, not financial advice. `debt plan` is arithmetic; it
says nothing about which method is better for the owner.

## Inputs

For each debt: a label, the current balance, the APR in percent and the
minimum monthly payment, from the latest statement. Balances can also come
from the ynab, simplefin or firefly skill if the owner uses one; APR and
minimum usually come from the statement. Then the monthly amount the owner
can pay beyond all the minimums (`--extra`). Ask; do not guess.

    debt plan --debt "Card A,2000,17.5,60" --debt "Car,9000,6.9,250" --extra 150

`--from-tracker` adds open tracked debts that have a balance, APR and
minimum. `--schedule 12` adds the first 12 months line by line.

## The method

Each month, for every debt with a balance:

1. Interest is the balance times APR / 12, rounded to the cent.
2. Every debt gets its minimum (or the rest of its balance if smaller).
3. Whatever is left of the monthly budget (all the minimums plus the
   extra) goes to the target debt; once it is paid off, the rest goes to the
   next target in the same month.

The budget stays the same every month, so a paid-off debt's payment rolls
on to the next one. The two orders differ only in which debt is the target:

- **Avalanche:** highest APR first (ties: smaller balance first).
- **Snowball:** smallest balance first (ties: higher APR first).

The output gives, for each method, the months to pay everything, the month
the owner would be debt-free, total interest and total paid, the order and
the month each debt is paid off, and a comparison: the interest difference
and the month each method clears its first debt.

## How to present it

- Show both. In this arithmetic, avalanche never pays more interest than
  snowball; snowball often clears a first debt sooner. Which matters more is
  the owner's choice. Do not recommend one.
- Say the assumptions: fixed rates and minimums, the whole budget paid
  every month, no new charges, and interest figured monthly. Card issuers
  figure interest on daily balances and lower minimums as balances fall, so
  real figures differ a little.
- If the command says the plan never finishes, the payments barely cover
  interest. Say so plainly and point to `references/relief-and-scams.md`
  (nonprofit credit counseling) and `references/getting-help.md`.
- Leave out rules of thumb (starter emergency funds, minimum extra
  amounts). They have no cited source.

## Origin

The schedule follows the debt-payoff skill in openaccountant/skills
(`personal/debt-payoff/SKILL.md`, MIT, Copyright (c) 2026 Open Accountant,
commit f5abe381f24b): monthly interest is the balance times APR / 12, and a
paid-off debt's payment rolls to the next. It was rewritten here; its
uncited thresholds were left out. See NOTICE.
