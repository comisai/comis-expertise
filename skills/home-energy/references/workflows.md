# Workflows

The step-by-step workflows of the home-energy skill. `SKILL.md` keeps the
rules and a one-line summary of each.

## Workflow: incentives

1. `energy utilities --state <ST> --find <name on the bill>`: utility ids.
2. `energy incentives --state <ST> --owner homeowner|renter --items
   heat_pump --utility <id> --gas-utility <id|none> --county <name>`; add
   `--income --household --ami <area median income for 4>` (or
   `--ami-percent`) for income-limited programs and `--cost`/`--size` for
   estimates. Explain `likely`, `check` (the `why` says what is missing)
   and `paused`. See `references/incentives.md`.
3. `energy federal --state <ST>`: federal credits, HOMES and HEEHR rules,
   and the state program status where it was read.

## Workflow: heat pump sizing

1. Put the bills in a CSV with `start,end,usage` (therms, or `--unit ccf`;
   gallons for oil or propane). See `references/heat-pump-sizing.md`.
2. `energy heatload --bills <csv> --fuel gas --efficiency <AFUE> --setpoint
   <F> [--setback <F> --setback-hours <h>] --state <ST> --county <name>
   (--temps <csv> | --weather --lat <lat> --lon <lon>) --save`.
3. `energy pumps --model <outdoor model>` finds the quoted unit's ENERGY STAR
   ratings; `energy heatpump --ahri <ref>` (or `--capacity
   5:<btuh>,17:<btuh>,47:<btuh>`) compares capacity with the load at the
   design temperature and checks the cold-climate criteria.
4. The load is an estimate from bills; ask the contractor for a Manual J.
   Square feet per ton is a rule of thumb, not a method.

## Workflow: bills, payback and solar

- `energy switch --from gas --usage <therms a year> --from-efficiency 0.9
  --from-price <$/therm> --to electric --to-hspf2 <n> --to-price <$/kWh>`
  (or `--state <ST>` for EIA's average) gives the yearly cost before and
  after. `energy payback --cost <n> --incentives <n> --savings <n>` gives
  the payback. See `references/bills-and-payback.md`.
- `energy solar --lat <lat> --lon <lon> --kw <n> [--price <$/kWh> --cost
  <n>]` estimates output; ask how the utility credits exported power.

## Workflow: quotes and rebates

1. Record each written quote: `energy quote add --contractor <name>
   --price <n> --capacity-design <btuh> --ahri <ref> --manual-j yes|no
   --permit yes|no ...`. `energy quote compare` ranks them and lists the
   questions each still owes (`references/contractor-quotes.md`).
2. Draft the owner's questions to contractors; run `energy lint <draft>
   --sources <quote>` before handing over. If the owner signed at home and
   has doubts, `energy cancel --signed <date>` gives the federal deadline.
3. After installation: `energy rebate add --program <name> --installed
   <date> --within <days from the terms>`. `energy rebate list` shows what
   is due; offer a weekly schedule that runs it. When the owner says it is
   submitted: `energy rebate done <id> --on <date>`.
