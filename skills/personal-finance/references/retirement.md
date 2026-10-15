# Retirement, withdrawals, fees and rebalancing

These are projections under assumptions the owner states. They are not
forecasts and not advice. Say what each result depends on, show a range
and leave the choice to the owner.

## Assumptions

- Work in today's dollars with a **real** return (after inflation). A
  real return of 3 percent with 3 percent inflation is roughly a 6 percent
  nominal return.
- The command never supplies a return or a withdrawal rate. Ask the
  owner, and test several (for example `--real-return 2,3,4,5` in `money
  withdraw`), so they see how much the answer moves.
- Left out everywhere: taxes, fees (see `money fees`), year-to-year market
  swings and the order of returns, health costs, and changes in spending
  over retirement.

## Financial independence

`money fire --spending <annual> --rate <pct> --real-return <pct>
--portfolio <n> --saving <annual>`:

- The target is annual spending less other guaranteed income
  (`--other-income`, such as Social Security or a pension in today's
  dollars) divided by the withdrawal rate the owner chooses.
- The portfolio grows monthly at the real return, plus one twelfth of the
  yearly saving each month, until it reaches the target (at most 100
  years).
- With `--age` and `--retire-age`, the coast target is the amount that,
  with no further saving, would grow to the target by that age.

If Social Security starts later than the target date, `--other-income`
overstates early years; say so, or run the two periods separately.

This arithmetic follows beyond-rule-4 (MIT), reimplemented.

## How long a portfolio lasts

`money withdraw --portfolio <n> --spending <annual> --real-return 2,3,4
[--years 30]` takes the spending at the start of each year and grows the
rest at each constant real return. It reports the years the money lasts,
the balance after the horizon and the initial withdrawal rate.

Constant returns hide sequence risk: a bad first decade can exhaust a
portfolio that lasts on average. Say so whenever a result looks
comfortable.

The "4 percent rule" is a rule of thumb from one historical study, not a
law or a guarantee. William Bengen (Journal of Financial Planning, October
1994) tested a rebalanced half-stock, half-intermediate-Treasury
portfolio on US data from 1926: a 4 percent first-year withdrawal, raised
each year for inflation, never ran out in under 33 years, while 4.25
percent could run out in 28. Present it only as that history, if the
owner asks. The command prints it as `historical_note`.

## Fees

`money fees --amount <n> --return <pct> --years <n> --fee <pct> [--fee
...]` grows the amount by the return each year and then takes the fee as a
percentage of the balance, the method behind the SEC's investor bulletin
(public domain). Its example is a test of the command: $100,000 at 4
percent for 20 years ends near $208,000 with a 0.25 percent fee, $198,000
with 0.50 percent and $179,000 with 1.00 percent. Use the owner's own
expense ratios and advisory fees from their statements.

## Rebalancing

`money rebalance <holdings.csv>` reads a CSV with columns `asset`, `value`
and `target` (percent; targets must add to 100). For each asset class it
shows the actual and target shares, the band and the amount to buy or sell
to land exactly on target.

- The default bands are the 5/25 rule as lakshmi (MIT) implements it: a
  class is outside when it is at least 5 percentage points from target, or
  at least 25 percent of its target away (so a 10 percent target has a
  2.5-point band). `--abs` and `--rel` change them.
- `--new-money <n>` places new money so the portfolio ends as close to
  target as it can without selling, by lakshmi's measure (the sum of
  squared relative errors). With enough money every class lands exactly on
  target. A negative amount takes money out, from the most overweight
  classes first, and from any class with a zero target before the rest.

Selling in a taxable account can create a tax bill; buying with new money
or rebalancing inside retirement accounts avoids that. Mention it, and
leave account choices to the owner and their tax professional. The
command never places orders.

## Not covered

Historical or Monte Carlo simulation, variable withdrawal strategies,
annuities, Roth conversions, required minimum distributions, tax-loss
harvesting and account location. For a plan that weighs these, point the
owner to a fee-only fiduciary financial planner.
