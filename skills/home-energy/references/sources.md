# Sources and refreshing the data

Every figure the command uses names its source in `references/data/`. This
page lists the sources, what was taken, their licences and when each part
goes stale.

## Data files

| File | Source | Licence | Good until |
| --- | --- | --- | --- |
| `incentives/<ST>.json`, `incentives/common.json` | Rewiring America, https://github.com/rewiringamerica/api.rewiringamerica.org, commit 58dc5f2c0d8ffd8d68043495c1dfeed35e74317b (2026-11-16): `data/<ST>/*.json`, `data/low_income_thresholds.json`, `data/geo_groups.json`, `data/federal_poverty_levels.json`, `scripts/data/geographies.csv` (names only) | Apache License 2.0; changed (reshaped, Spanish text and ended incentives dropped, areas resolved to names) | 2027-01-15; the command refuses later dates |
| `federal.json` | 26 U.S.C. 25C and 25D as amended by Pub. L. 119-21 secs. 70505 and 70506 (Cornell LII); IRS FS-2025-05 (Aug. 21, 2025); 42 U.S.C. 18795 and 18795a; DOE Home Energy Rebates Program page | US government works | covers 2022 to 2027; read 2026-10-15, rechecked against the IRS FAQ on Public Law 119-21 on 2026-11-29 |
| `state-programs.json` | the state program pages of California, Georgia, New Mexico, Oregon and Wisconsin, read 2026-11-29 | facts | 2027-01-15 |
| `consumer.json` | 16 CFR 429.0 and 429.1 (eCFR, as of 2026-10-01) | US government work | covers 2026 and 2027 |
| `design-temps.json` | ENERGY STAR Certified Homes County-Level Design Temperature Reference Guide (EPA, 2015-06-24), parsed from the PDF and checked value by value against Code for Boston's `design_temp/design_temp_by_county.csv` (all 3,142 counties agree) | US government work | stable; ENERGY STAR has not reissued it |
| `prices.json` | EIA Electric Power Monthly Table 5.6.B, year to date through September 2026, released 2026-11-24 | US government work | refresh monthly; a default only |
| `constants.json` | EIA Btu conversion factors; HEAT's method constants (MIT); ENERGY STAR cold-climate criteria as summarized by PNNL's Building America Solution Center | as stated | stable |

## Method

The heat-load calculation (`energy heatload`) is a standard-library
rewrite of the rules engine in Code for Boston's home-energy-analysis-tool
(https://github.com/codeforboston/home-energy-analysis-tool, commit
0e700f0d8356, MIT License): bill classification by month, non-heating use,
the per-bill heat loss rate, the 0.5 F balance point search and the load
formulas. Changed: rewritten without pydantic, EIA heat contents for oil and
propane, explicit include and exclude per bill, an optional degree-day
column, and refusal when a bill's days lack temperatures. The unit tests
check it against HEAT's own published examples.

## Network sources (optional, through the Gate)

| Command | Host | Key |
| --- | --- | --- |
| `heatload --weather` | archive-api.open-meteo.com (data CC BY 4.0; free API for non-commercial use) | none |
| `pumps`, `heatpump --ahri` | data.energystar.gov (dataset w7cv-9xjt, US EPA) | none |
| `solar` | re.jrc.ec.europa.eu (PVGIS 5.3) | none |
| `solar --source pvwatts` | developer.nlr.gov (PVWatts v8) | X-Api-Key header, added by the Gate |
| `incentives --live` | api.rewiringamerica.org (API terms of 2025-03-25: credit and link to Rewiring America, no caching over 24 hours) | Authorization header, added by the Gate |

## Not used, and why

- DSIRE: its database is licensed CC BY-SA 4.0 (dsireusa.org), and
  share-alike data cannot be bundled here. The owner may still use its site.
- Rewiring America's `utility_rates` code: LGPL-3.0.
- The "1% maintenance" and "square feet per ton" rules: no primary source.
- DOE's guidance of 2026-06-01 on HEEHR appliance replacement: reported by
  the Building Performance Association, but DOE's own text was not found,
  so the skill relies on each state's program page instead.

## Refreshing

From the repository root, with fresh copies of the sources:

    tools/build-home-energy-data.py --ra <rewiringamerica checkout> \
      --estar <design temperature guide PDF> --heat <HEAT checkout> \
      --eia <saved Table 5.6.B page> --checked <today> --until <new end date>

Then reread the state program pages and update `state-programs.json`
(dates, status and `snapshot_programs`), recheck `federal.json` against
irs.gov, update the dates in `SKILL.md` and this page, and run the tests.
Keep `--until` within about two months of the snapshot: Rewiring America
updates its data at least weekly.
