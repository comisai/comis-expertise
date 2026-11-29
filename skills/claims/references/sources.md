# Where the rules come from

Every rule the command applies is in `data/insurer-clocks.json` or
`data/federal.json`, with its citation, a link, the date it took effect
where known, and the date it was read. Both files cover dates from
2024-07-01 to 2027-12-31 and were checked on 2026-10-15; the command refuses
dates outside that span.

## Sources

| Source | Read | License | Used for |
| --- | --- | --- | --- |
| California Code of Regulations, title 10, sections 2695.5, 2695.7 and 2695.9 (text via Cornell LII's copy of the official code; index at insurance.ca.gov) | 2026-10-15 | government edict, not copyrightable | California insurer clocks, estimate and depreciation rules |
| California Insurance Code 2051.5, 2060, 2061, 2071 and 10103.7 (leginfo.legislature.ca.gov) | 2026-10-15 | government edict | proof of loss, suit, appraisal, state-of-emergency rules |
| Texas Insurance Code chapter 542 subchapter B and 542A.003; Government Code 662.003 (statutes.capitol.texas.gov) | 2026-10-15 | government edict | Texas insurer clocks, business days and holidays, pre-suit notice |
| Florida Statutes 627.70131, 627.70132, 627.7015, 627.70152, 627.7142 and 95.11 (2026 Florida Statutes, leg.state.fl.us; 627.70131 and 627.70132 compared with the 2024 and 2025 editions, unchanged) | 2026-10-15 | government edict | Florida insurer clocks, owner notice deadlines, mediation, suit |
| 11 NYCRR 216.1, 216.4 and 216.6 (Cornell LII copy); New York General Construction Law 24 and Election Law 8-100 (nysenate.gov) | 2026-10-15 | government edict | New York insurer clocks, business days and holidays |
| 44 CFR 206.110, 206.112, 206.113 and 206.115; 44 CFR 62.20; 44 CFR part 61 appendix A(1) (eCFR, current to 2026-10-13) | 2026-10-15 | US government work | FEMA and NFIP deadlines, appraisal, insurance first |
| Federal Register 89 FR 84923 (2024-10-24) and 91 FR 61429 (2026-09-29), via govinfo.gov | 2026-10-15 | US government work | IHP maximum awards |
| FEMA, Individuals and Households Program page (updated 2026-07-28) and Programs to Support Your Recovery page (updated 2026-08-17) | 2026-10-15 | US government work | IHP steps, helpline number, other programs; paraphrased |
| OpenFEMA Disaster Declarations Summaries v2, data dictionary and terms (fema.gov) | 2026-10-15 | OpenFEMA terms: cite the endpoint and access time, state that FEMA does not endorse the product | `claim fema check` |
| National Weather Service API documentation (weather.gov, updated 2026-03-24) | 2026-10-15 | open data, free to use for any purpose | `claim alerts` |
| Ready.gov, Build A Kit (updated 2026-07-01) | 2026-10-15 | US government work | `claim ready` checklist, in this skill's own words |
| NAIC Unfair Property/Casualty Claims Settlement Practices Model Regulation, Model 902 | 2026-10-15 | copyright 1997 NAIC: cited and summarized, no text reproduced | `claim model` and `references/clocks.md` |
| State department complaint pages and phone numbers (insurance.ca.gov, tdi.texas.gov, myfloridacfo.com, dfs.ny.gov) | 2026-10-15 | government sites | `claim states` |

United Policyholders publishes useful claim guides, but they are
copyrighted; this skill uses none of their text.

## What is not here, and why

- States other than California, Florida, New York and Texas: their own
  rules were not read, so the command refuses them rather than guess.
- Lawsuit limits for New York and Texas homeowners policies: not read at
  the source; the owner's policy and a lawyer decide.
- SBA disaster loans and their deadlines: not verified for this skill.
- FEMA maximum awards for disasters declared on or after 2026-10-01: not
  published when the data was checked.

## Refreshing

1. Each year, reread every cited section at its source; change the rules
   and the `checked` date, and move `covers.until` forward only after the
   reread.
2. Add the next years' Texas and New York holidays (business-day counts
   refuse a year that is missing).
3. Add each new IHP maximum from the Federal Register notice FEMA publishes
   for the fiscal year (`ihp-max-fyYYYY`).
4. Run the tests, which check computed dates against the rule texts.
5. If OpenFEMA reports deprecation metadata for the declarations endpoint,
   `claim fema check` says so: move `data/endpoints.json` to the new version
   and recheck the field names.

## Where the claims live

Claims live in
`${XDG_STATE_HOME:-$HOME/.local/state}/comis-claims/claims.db`.

## Data coverage

Its rules ship in
`references/data/`, checked on 2026-10-15 and covering dates from 2024-07-01
to 2027-12-31; it refuses dates outside that span.
