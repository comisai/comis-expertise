# Setting a rate

`contract rate` turns the owner's own numbers into a minimum hourly rate.
It knows no market rates and never guesses one. A floor tells the owner
the least that works for their life; what clients will pay is a separate
question the owner answers from their own quotes, peers and wins.

## The formula

```text
working weeks   = 52 - weeks off (vacation, public holidays, sick time)
hours worked    = hours a week x working weeks
billable hours  = hours worked x billable share      (or the owner's own count)
pay before tax  = take-home / (1 - tax rate)          (or the owner's pre-tax target)
revenue needed  = (pay before tax + yearly business costs) x (1 + buffer)
minimum hourly  = revenue needed / billable hours, rounded up
day rate        = minimum hourly x hours in a working day
project price   = minimum hourly x estimated hours
```

The command prints every step with its numbers, so the owner can see and
change each assumption.

## The inputs, and how to ask for them

- **Take-home** (`--take-home`): the yearly pay the owner wants after tax.
  Or `--pre-tax` for a target before tax.
- **Tax rate** (`--tax-rate`): the owner's own estimate of the share of
  profit that goes to tax. The skill computes no tax. Self-employed people
  often owe more kinds of tax than employees (in the United States,
  self-employment tax on top of income tax), so the right number comes from
  the owner's accountant or last year's return.
- **Business costs** (`--expenses`): a year of software, equipment,
  insurance the owner pays (health, liability), accountant, workspace,
  phone, training, marketing, and retirement savings if no employer pays in.
- **Hours a week** (`--hours-week`, default 40) and **weeks off**
  (`--weeks-off`, default 6). Ask; the defaults are placeholders the
  output names as assumptions.
- **Billable share** (`--billable-share`) or **billable hours**
  (`--billable-hours`): the part of working time a client pays for. The
  rest goes to sales, admin, invoicing, learning and gaps between projects.
  The command requires one of them; never assume it. Ask how many hours
  the owner actually billed in a recent month.
- **Buffer** (`--buffer`, default 0): a safety margin for slow months and
  late payers, such as 0.1 for 10%.

## Checking a rate

`--check <rate>` tests a proposed or current rate: the revenue it brings at
the owner's billable hours, the pay before tax after costs, and the
take-home after the owner's tax rate. It says whether it meets the target.

## Example

Take-home 70,000, tax rate 0.3, costs 12,000, 40 hours a week, 6 weeks off,
billable share 0.6:

- working weeks 46; hours 1,840; billable hours 1,104;
- pay before tax 70,000 / 0.7 = 100,000;
- revenue 100,000 + 12,000 = 112,000;
- hourly 112,000 / 1,104 = 101.45, so at least 102.

At 90 an hour the same owner earns 99,360, keeps 87,360 before tax and
61,152 after: below the target.

## Talking about price

- Quote the project price or day rate when the work is well defined; the
  hourly floor stays the owner's private check.
- For fixed prices, estimate hours, multiply by the floor, then add room
  for the unknowns the owner names. Tie extra work to a Change Order.
- Never present the floor as a market rate, and never claim what other
  freelancers charge unless the owner gives a source.

Rate setting has no well-made open-licensed source to port, so this
formula is the skill's own arithmetic.
