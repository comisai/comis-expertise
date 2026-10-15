# Sources and refreshing

Every rule the command applies is in `data/rights-eu.json`,
`rights-uk.json`, `rights-us.json` or `entry.json`, each with a `source`
(citation and link), an in-force window, a `covers` window for the whole
file and a `checked` date. The command refuses dates outside `covers`.
All were read at the primary source on 2026-10-15.

## Rules

| Source | Licence | Used for |
| --- | --- | --- |
| Regulation (EC) No 261/2004, Arts. 2-12 (EUR-Lex / Publications Office) | EU legislation, free reuse | EU scope, amounts, cancellation exceptions, care, cuts |
| Regulation (EU) 2026/2202, OJ L of 2 October 2026; in force 22 October 2026, applies from 23 October 2027 (Art. 3) | EU legislation | the reform rules, dated from 23 October 2027 |
| Court of Justice: Sturgeon (C-402/07, C-432/07, 19 Nov 2009); Nelson (C-581/10, C-629/10, 23 Oct 2012); More (C-139/11, 22 Nov 2012); Germanwings (C-452/13, 4 Sep 2014); Bossen (C-559/16, 7 Sep 2017); Wegener (C-537/17, 31 May 2018) | EU case law | delay compensation and its 50% cut, time limits, arrival time, distance with connections, scope with stopovers |
| TFEU Arts. 349 and 355 | EU treaty | which territories are in the EU |
| Your Europe, Air passenger rights (Commission, checked 21/09/2026) | EU, reuse with acknowledgement | rules also apply to Iceland, Norway and Switzerland |
| Commission list of national enforcement bodies (30 January 2024) | EU | escalation pointer |
| UK261 on legislation.gov.uk: Arts. 3, 4, 5, 6, 7 as amended by S.I. 2019/278 and S.I. 2023/1370; Limitation Act 1980 s. 9 | Open Government Licence v3.0 | UK scope, amounts, delay, limitation |
| UK Civil Aviation Authority pages on delays and ADR | Crown copyright; facts restated | escalation after eight weeks, ADR time limits |
| 14 CFR Parts 250, 254, 260 (eCFR, current to 2026-10-13); 89 FR 32760, 89 FR 65534, 89 FR 84815, 90 FR 9952, 90 FR 55999, 91 FR 41556 (Federal Register API) | US government works, public domain | refunds, timing, bag fees, denied boarding limits and their dates, the renumbered-flight enforcement pause |
| 49 U.S.C. 40102(a)(25) (govinfo) | US government work | treating US territories as domestic |
| Schengen Borders Code, Regulation (EU) 2016/399, Arts. 2 and 6; Commission Home Affairs, Schengen area | EU | passport validity, 90/180 days, members |

## Live reads

| Host | Licence | Used for |
| --- | --- | --- |
| cadataapi.state.gov (`/api/TravelAdvisories/<code>`, `/api/CountryTravelInformation/<code>`) | US government work | US advisories and entry text |
| www.gov.uk (`/api/content/foreign-travel-advice/<slug>`) | Open Government Licence v3.0 | FCDO advice and entry requirements |
| data.international.gc.ca (`/travel-voyage/index-updated.json`) | Open Government Licence - Canada | Canadian advisory levels |

## Bundled datasets

| File | Source | Licence |
| --- | --- | --- |
| `data/airports.csv` (IATA code, name, city, country, latitude, longitude; 5,458 airports) | OurAirports, github.com/davidmegginson/ourairports-data, commit 81d442d8, 2026-10-15 | public domain (The Unlicense; "All data is released to the Public Domain") |
| `data/countries.json` (ISO codes, names and each government's page code) | OurAirports countries.csv; State Department country list; FCDO index; Canada feed | public domain; OGL v3.0; OGL - Canada |
| `data/checklist.json` | pointers to official pages, each with its source | own words |

Contains public sector information licensed under the Open Government
Licence v3.0. Contains information licensed under the Open Government
Licence - Canada.

## Refreshing

- **At least yearly**, and before 2027-12-31 when `covers` ends: re-read
  each cited text, update `checked`, and extend `covers` only as far as you
  have confirmed.
- **EU**: watch for delegated or implementing acts under Regulation (EU)
  2026/2202 and for new Court of Justice rulings; check the Your Europe page
  for scope.
- **US**: DOT reviews the Part 250 and 254 limits every two years, and the
  next review falls in 2026 (14 CFR 250.5(e)); a new rule would change the
  caps. Query the Federal Register API for
  14 CFR 250, 254 and 260 documents. The renumbered-flight pause ends on
  7 July 2027 unless DOT extends it or finishes its rulemaking.
- **UK**: check legislation.gov.uk "changes to legislation" for UK261.
- **Entry**: Schengen membership; ETIAS start date (the checklist item says
  it is not in operation as of 2026-10-15).
- **Data**: rebuild `airports.csv` and `countries.json` with
  `tools/build-travel-data.py` in the comis-expertise repository from a
  fresh OurAirports checkout and saved copies of the three country indexes;
  it prints names it could not match.
