# Entry rules and passport validity

The destination's authorities decide who enters. Airlines check documents
at boarding and may refuse on a strict reading. So the safe answer is the
strictest official statement that applies to the owner's passport.

## Where the rule comes from

| Passport | Read | Command |
| --- | --- | --- |
| US | State Department country information, "Entry, exit and visa requirements" (`entry_exit_requirements` in the consular data API) | `trip entry <country> --passport US` |
| British | FCDO travel advice, "Entry requirements" page, "Passport validity requirements" section | `trip entry <country> --passport GB` |
| Any other | The destination government's official immigration site or its embassy in the owner's country | `trip entry <country> --passport <code>` shows the Schengen checks only |

Both government pages are written for their own citizens. Do not apply a US
or UK page to another passport.

`trip entry` pulls out the sentences about passport validity, reads the
number of months and whether it counts from arrival or departure, and
checks the expiry date against it. When a sentence is unclear it counts
from departure, the stricter reading. Show the owner the quoted sentence,
not just the result.

## Schengen area (29 countries)

For travellers who are not EU, EEA or Swiss citizens (Schengen Borders
Code, Regulation (EU) 2016/399):

- The passport must be valid at least **three months after the day of
  leaving** the Schengen area, and **issued within the previous 10 years**
  (Art. 6(1)(a)). A passport renewed early can carry extra months that
  push its issue date past 10 years.
- A short stay is at most **90 days in any 180** (Art. 6(1)). The entry day
  and the exit day both count (Art. 6(2)). `trip stay add` logs past stays;
  `trip schengen --plan <entry> <exit>` finds the first day over the limit
  and the latest safe exit. Days on a residence permit or long-stay visa do
  not count; leave them out.
- Members: the EU states except Ireland and Cyprus, plus Iceland, Norway,
  Switzerland and Liechtenstein. Bulgaria and Romania joined on 1 January
  2025.

## Authorisations

| Scheme | Status on 2026-10-15 | Where |
| --- | --- | --- |
| EU ETIAS | Not in operation; no applications. The EU will give the start date several months ahead; the fee will be EUR 20. Any site taking money for it now is not official. | travel-europe.europa.eu/etias |
| EU Entry/Exit System | Being rolled out: fingerprints and a photo at a booth on a first visit; no fee (FCDO France entry page). | FCDO entry pages |
| UK ETA | Needed by most visitors without a visa, including from Europe and the US; GBP 20; covers Jersey, Guernsey and the Isle of Man; not for British or Irish passports. | gov.uk/eta |
| US ESTA | For Visa Waiver Program travellers, before boarding. | esta.cbp.dhs.gov |
| Canada eTA | Check need on the official page. | canada.ca, visit Canada, eTA |

Apply only on the official site; look-alike sites charge more. Applying is
the owner's step: it needs passport details and a payment.

## Cross-checks only

Passport index datasets on GitHub (for example imorte/passport-index-data,
last updated 17 February 2026) are scraped from a commercial site whose
terms could not be read. Use one only to spot a question to check, never as
the answer, and say so if you mention it.
