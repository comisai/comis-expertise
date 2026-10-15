# Inflation adjustment

`money inflation --amount <n> --from <period> [--to <period>]` multiplies
the amount by the ratio of two Consumer Price Index values. A period is a
month (`2019-06`) or a year (`2019`, the annual average). Without `--to`,
the latest month in the table is used.

## The table

`references/data/cpi-u.json` holds BLS series CUUR0000SA0: the CPI for
All Urban Consumers (CPI-U), U.S. city average, all items, not seasonally
adjusted, 1982-84 = 100. It runs monthly from January 1913 to September
2026, with annual averages from 1913 to 2025, taken from the BLS flat file
on 2026-10-15. BLS data are in the public domain.

- A month outside the table is refused, never estimated.
- October 2025 is missing: BLS published no CPI-U for it because of the
  2025 lapse in appropriations. The command says so; use September or
  November 2025, or an annual average.
- BLS may revise recent months; the table holds the values as of the
  check date.

## Reading the result

- `change_pct` is the total change in prices between the two periods.
- `yearly_rate_pct` is the average yearly rate over the span (shown when
  both periods are months, or both years).
- Use CPI-U for "what is this old amount worth today". Social Security's
  cost-of-living increase uses a different index (CPI-W), and a person's
  own inflation depends on what they buy.
- To show what a future amount from a projection means today, the
  projections in this skill already work in today's dollars.
