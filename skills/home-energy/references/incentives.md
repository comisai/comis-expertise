# Incentives

## What the snapshot holds

`references/data/incentives/<ST>.json` holds Rewiring America's incentive
data for each of the 50 states and DC, taken from
https://github.com/rewiringamerica/api.rewiringamerica.org at commit
58dc5f2c0d8f (2026-11-16), Apache License 2.0. It lists utility, state,
city, county and program-area incentives for heat pumps, heat pump water
heaters, insulation and air sealing, panels and wiring, stoves and dryers,
solar, batteries, EV chargers and vehicles, e-bikes and more. Incentives that
ended before the snapshot were dropped. Rewiring America's scope is
single-family homes; multifamily programs are mostly missing.

Coverage is uneven. Massachusetts has hundreds of entries; some states have
a handful. An empty answer means "not in the snapshot", never "none exist":
send the owner to their utility's rebate page and the state energy office.

The command answers only for dates from 2026-11-16 to 2027-01-15 and
refuses others. Upstream data changes weekly, so every answer carries the
snapshot's age and each incentive's link. The owner confirms the amount and
terms on the program's page before buying; contractors and programs often
require pre-approval or a participating contractor.

## Statuses

- `likely`: every rule the data holds is met by what the owner told you.
- `check`: a deciding fact is missing; `why` names it (utility, county, own
  or rent, income). Ask, then run again.
- `paused`: the data marks it paused, or the state program's own page (read
  on the date shown) says it is paused, fully reserved or not available. A
  state page read more recently than the snapshot wins.
- `no` and `ended`, shown with `--all`: ruled out for this household, or
  ended on the date asked.

`notes` carries relationships from the data: "requires X" (apply for X
first or together), "not with X" (the two cannot be combined), and combined
caps. "Paid as a tax credit" needs tax owed to be worth anything.

`estimate` applies the amount to `--cost` (percent of cost) or `--size` (per
ton, per kW, per square foot), capped at the stated maximum and at the cost.
It is a ceiling, not a promise.

## Facts to ask for

- **Own or rent** (`--owner`). Many programs are for homeowners only.
- **Utility** (`--utility`, `--gas-utility`, ids from `energy utilities`).
  Read the utility's name from the bill. `--gas-utility none` for a home
  with no gas service.
- **County** (`--county`), and `--local <id>` for a city or program area
  that covers the home.
- **Income** (`--income`, gross household income a year), **household
  size** (`--household`) and, for limits set as a percent of area median
  income, the area median income for a family of four (`--ami`) from HUD's
  income limits for the owner's county
  (https://www.huduser.gov/portal/datasets/il.html), or the owner's
  percent of area median income from the program's own calculator
  (`--ami-percent`). The command adjusts a four-person figure for household
  size the way Rewiring America's calculator does: 10% less per person
  under four, 8% more per person over four, rounded to $50. A program's own
  income table, if it publishes one, decides.
- **Tax filing status** (`--filing`) for limits set by filing status.

Income limits stated as a percent of the poverty level use the 2025 HHS
poverty guidelines carried in the snapshot.

## Federal credits

Run `energy federal`. On the law as amended by Public Law 119-21 (July 4,
2025), and IRS FS-2025-05:

- 25C, energy efficient home improvement credit (heat pumps, heat pump water
  heaters, insulation, windows, doors, panels, audits): not allowed for
  property placed in service after December 31, 2025.
- 25D, residential clean energy credit (solar, batteries, geothermal, solar
  water heating): not allowed for expenditures made after December 31,
  2025. An expenditure counts as made when installation is completed.
- 30C, EV charger credit: not allowed for property placed in service after
  June 30, 2026.
- 30D and 25E, new and used clean vehicle credits: not allowed for vehicles
  acquired after September 30, 2025.

Work placed in service in 2025 or earlier is claimed on that year's return
(Form 5695 for 25C and 25D). That is a question for the owner's tax
preparer, or a free VITA site; the `tax-credits` skill does not cover these
credits.

## HOMES and HEEHR (state Home Energy Rebates)

Congress funded two rebate programs that state energy offices run (42
U.S.C. 18795 and 18795a). Many states call HEEHR "HEAR".

- **HEEHR** pays for electric appliances and upgrades for households with
  income up to 150% of area median income: up to 100% of cost below 80%,
  up to 50% from 80% to 150%. Caps: $8,000 heat pump, $1,750 heat pump water
  heater, $840 stove or heat pump dryer, $4,000 panel, $1,600 insulation and
  air sealing, $2,500 wiring, $14,000 in all.
- **HOMES** pays for whole-home retrofits by modeled or measured savings:
  for a single-family home, up to $2,000 (20% to 35% modeled savings) or
  $4,000 (35% or more), each at most 50% of cost; double that, at most 80%
  of cost, for low- or moderate-income households.

States set their own rules within these limits, and status changes often.
DOE says rebates are available "in select states" and sends people to their
state energy office. `energy federal --state <ST>` shows the status read on
the state's own page for California, Georgia, New Mexico, Oregon and
Wisconsin (2026-11-29), and any HOMES or HEEHR entries in the snapshot for
other states. For any other state, the status is unknown here. When a
state's page opens a program only for some items (Georgia's HEAR: wiring
and panels with a Home Efficiency Rebates project), `energy incentives`
shows the program's other items as paused.

## Live data

`energy incentives --live --zip <ZIP> --owner ... --income ... --household
...` asks Rewiring America's own calculator, which is current to the week
and resolves the ZIP to utilities and income limits itself. It needs a free
key from rewiringamerica.org/api, which the Gate adds as an `Authorization`
header for api.rewiringamerica.org; the owner accepts Rewiring America's API
terms when signing up. Its terms require crediting Rewiring America with a
link and not keeping results more than 24 hours, so the command prints the
credit and stores nothing. Without a key, use the snapshot.
