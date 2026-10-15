# Heat pump sizing from fuel bills

## What the estimate is

`energy heatload` estimates how fast the home loses heat, from what it
burned last winter, and the heating load on a design day. It ports the
method of Code for Boston's Home Energy Analysis Tool (HEAT,
https://github.com/codeforboston/home-energy-analysis-tool, MIT), built
for HeatSmart energy coaches. On HEAT's ten published natural gas examples
the command gives the same balance point, heat loss rate and loads.

It is a check, not a design. The professional basis for sizing is an ACCA
Manual J load calculation, then Manual S for choosing equipment (PNNL
Building America Solution Center, Cold Climate Heat Pump Sizing and
Selection). Use the estimate to judge whether a quote's equipment is in the
right range and to ask good questions. The popular "square feet per ton"
rule has no support in NEEP or DOE guidance; do not use it.

## The method

1. Each bill period is classed by its end month (gas): December to March
   count as winter; June to September as summer; April and November are
   winter but left out by default; May and October never count. Oil and
   propane deliveries count only when they fall inside the heating season.
2. Non-heating use (hot water, cooking, dryer) is the average daily use in
   the counted summer bills. For an oil-heated home it is estimated from
   the number of people (`--occupants`): 15.78 gallons of hot water per
   person a day, heated from 55 F to 125 F. For propane it is taken as zero,
   as in HEAT.
3. For each winter bill: heat used = (daily use - non-heating use) x days x
   heat per unit x system efficiency. Divided by the bill's heating degree
   days, that gives a heat loss rate (UA, Btu per hour per degree F).
4. Heating degree days are counted from daily average temperatures against
   a balance point, the outdoor temperature above which the home needs no
   heat. It starts at 60 F and moves in 0.5 F steps, up or down, while the
   winter bills' heat loss rates agree more closely, never above the
   thermostat setting.
5. Maximum heat load = (70 F - design temperature) x heat loss rate. 70 F is
   the method's standard indoor design temperature. The average heat load
   uses the owner's real average indoor temperature, including any setback.

`spread_of_winter_bills` is the spread of the winter heat loss rates
(standard deviation over mean). Lower means the bills tell a consistent
story. Above 0.15 (this skill's own threshold, not a published one) the
command adds a caution; look for estimated
reads, a long vacancy, a new addition, a wrong efficiency, or a gas
fireplace or pool heater that runs only in some months.

## Inputs

- **Bills**: CSV with `start,end,usage`, one row per bill, dates as
  2026-01-31 or 1/31/2026. Usage in therms (`--unit ccf` converts at EIA's
  1,036 Btu per cubic foot) or gallons. 12 to 24 months; at least two
  counted winter bills. An optional `include` column (yes or no) overrides
  the default for a bill, for example to drop a month with an estimated
  read; May and October never count.
- **Efficiency**: the furnace or boiler AFUE from its label or model, such as
  0.8 or 95. A guess here moves the answer directly.
- **Thermostat**: `--setpoint`, and `--setback` with `--setback-hours` if
  the owner turns it down at night or while away.
- **Temperatures**, one of:
  - `--temps <csv>` with `date,temp` daily averages in F (NOAA's Climate
    Data Online daily summaries for a nearby station work well: TAVG, or
    the mean of TMAX and TMIN);
  - `--weather --lat --lon`: daily means from Open-Meteo's historical
    weather API (ERA5 reanalysis, CC BY 4.0; open-meteo.com); free for
    non-commercial use, which includes an owner's own home;
  - an `hdd` column in the bills, from the utility bill or a degree-day
    service; then the balance point is fixed at `--hdd-base` (65 F by
    default) instead of fitted, which usually lowers the heat loss rate.
- **Design temperature**: `--state --county` looks up the 99% heating design
  temperature from the ENERGY STAR county table (`energy design-temp`), or
  give `--design-temp` (a Manual J's own value is better if the owner has
  one).

Electric-heated homes are out of scope: the method needs a fuel bill whose
winter rise is heating.

## Judging a heat pump

`energy heatpump` compares capacity with the load at the design
temperature. Give capacities as `--capacity 5:<btuh>,17:<btuh>,47:<btuh>`
or read them from ENERGY STAR with `--ahri <reference number>` (find it with
`energy pumps --model <outdoor model>`). Between rated points the capacity
is interpolated in a straight line; below the coldest point it is held, not
extrapolated, and the command says so.

- **Coverage** is capacity at the design temperature over the load. Under
  100% means backup heat (electric strips, or the existing furnace) on the
  coldest days, or a bigger system. That can be a sound choice; it should
  be a stated one.
- **Meets the load down to** is the outdoor temperature where capacity and
  load cross.
- **Capacity at 47 F over the load at 47 F** shows how oversized the unit is
  in mild weather. A high ratio means more on-off cycling unless the unit
  can turn down far; ask for its minimum capacity.
- ENERGY STAR reports **maximum** capacity at 5 F but **rated** capacity at
  17 F and 47 F, which can be lower than maximum. Ask the contractor for
  the manufacturer's maximum capacity at the design temperature (NEEP's
  cold climate heat pump list publishes extended performance data).

Cold-climate criteria (ENERGY STAR, as summarized by PNNL's Building
America Solution Center): COP at 5 F of at least 1.75 at maximum capacity;
capacity at 5 F at least 70% of rated capacity at 47 F; HSPF2 at least 8.5
ductless or 8.1 ducted; SEER2 at least 15.2. Programs often require a
listed cold-climate model; check the program's own rules.
