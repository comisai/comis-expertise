# Bills, payback and solar

## Fuel switch math (`energy switch`)

The command keeps the useful heat the same before and after:

    heat delivered = old units x heat per unit x old efficiency
    new units      = heat delivered / (heat per new unit x new efficiency)
    yearly cost    = units x price per unit

Heat per unit, from EIA's Btu conversion factors: natural gas 100,000 Btu per
therm (1,036 Btu per cubic foot, so 103,600 per ccf), heating oil 138,500 Btu
per gallon, propane 91,452 Btu per gallon, electricity 3,412 Btu per kWh.

- **Usage** is a year's use for the end use being replaced. For heating,
  the heating share of the bills: `energy heatload` reports the daily
  non-heating use to take out. For a water heater, the summer daily use x
  365 is a fair start for a gas home.
- **Efficiency**: AFUE for a furnace or boiler (0.8 or 80), the uniform
  energy factor (UEF) for a water heater, and for a heat pump a seasonal COP.
  `--to-hspf2` converts the heating rating: COP = HSPF2 / 3.412. HSPF2 is
  rated for a moderate climate; in a cold climate the real seasonal COP is
  usually lower, so try a lower value too.
- **Prices** come from the owner's bills: total charges that vary with use
  divided by units. `--state` uses EIA's average residential electricity
  price for the state, year to date (`energy prices`); averages hide tiers,
  time-of-use and heat pump rates, so say it is a stand-in.
- Fixed monthly charges are left out. If the switch ends gas service
  entirely, the gas customer charge is saved too; add it to the savings.

## Payback (`energy payback`)

- Net cost = installed cost - incentives the owner will actually receive.
- Simple payback = net cost / yearly savings. "Never" when savings are zero
  or negative at the owner's prices; say so plainly.
- With `--years` (expected life), lifetime net = savings x years - net cost;
  with `--rate`, net present value at that discount rate.
- When the upgrade replaces equipment that has to be replaced anyway,
  compare against the cost of the like-for-like replacement, not against
  zero: pass the difference in cost as `--cost`.
- Savings move with fuel prices; run it at the owner's prices and at a
  higher and lower price to show the range.

## Solar (`energy solar`)

Two calculators, both optional network reads through the Gate:

- **PVGIS** (default, no key): the European Commission Joint Research
  Centre's tool, with worldwide coverage. Rooftop systems use
  `mountingplace=building`. Azimuth is given as degrees from north (180 is
  south) and converted to PVGIS's aspect (0 is south).
- **PVWatts v8** (`--source pvwatts`): from the National Laboratory of the
  Rockies (formerly NREL), at developer.nlr.gov (developer.nrel.gov no longer
  resolves). It needs a free developer key, which the Gate adds as an
  `X-Api-Key` header; never put it in the address.

Defaults: 20 degree tilt, south facing, 14% system losses. Ask the owner for
the roof's pitch and direction, and shading from trees or buildings.

`value_per_year` multiplies every kWh by the retail price. Most utilities
credit exported power differently (net metering, net billing or a lower
export rate), and the rules for new systems change. Ask the utility how
exported power is credited before relying on the value. The federal 25D
credit ended for systems completed after 2025-12-31.
