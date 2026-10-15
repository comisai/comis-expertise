# Where funding comes from

Search the sources that fit the owner. A nonprofit lives on foundations,
state money and federal grants; a researcher on agency programs; a small
business on SBIR and STTR, state programs and procurement; anyone outside
the US on their own national and regional portals.

## What the command reads

| Source | Command | What it is |
| --- | --- | --- |
| Grants.gov database extract | `grants feed grants-gov` | Every federal grant opportunity, exported once a day as a zipped XML file (78.3 MB on 2026-10-14). The command keeps the open ones and the forecasts. |
| NSF due dates | `grants feed nsf-due` | NSF opportunities with a due date in the next 30 days, with the date parsed. |
| NSF program announcements | `grants feed nsf` | New NSF solicitations and program announcements. |
| ProPublica Nonprofit Explorer | `grants funder <name or EIN>` | A US nonprofit's IRS filings: assets, revenue, and for a private foundation the grants it paid. |
| NSF award search | `grants awards "<words>"` | Past NSF awards: who won, for what, and how much. |

Each was checked live with one read on 2026-10-15. All are keyless GET
reads through the Gate.

**How the extract is used.** The command reads Grants.gov's XML Extract
page (https://www.grants.gov/xml-extract) for the newest file name and
downloads that file from the host the page names. An opportunity counts as
open when its close date is today or later; one without a close date counts
while its archive date has not passed. Forecasts carry an estimated close
date. Opportunities that drop out of a later extract are marked closed.
Read it at most once a day; the file changes daily.

**Matching.** `grants targets` keeps what the owner wants: keywords (every
word of a phrase must appear in the title, description or eligibility
note), agencies (a Grants.gov agency code such as `ED` or `HHS-ACF`, which
also matches its sub-agencies, or part of the agency's name), the entity
type, and award size. `--search` and `--agency` narrow one run.

**Credit.** Say where each item came from. ProPublica asks that published
uses cite it and that its raw data is not republished
(https://projects.propublica.org/datastore/terms/).

## What the command does not read, and why

- **Grants.gov RSS feeds.** The addresses on
  https://www.grants.gov/connect/rss-feeds answered with the site's Not
  Found page on 2026-10-15. The extract replaces them.
- **Grants.gov's search and opportunity APIs** (`search2`,
  `fetchOpportunity`) take POST requests; an open-web agent may only GET.
- **Simpler.Grants.gov.** Its website search is public and the owner can
  use it. Its API takes a key in an `X-API-Key` header that the Gate does
  not hold today.
- **SAM.gov.** Contract opportunities and assistance listings. Its API
  takes the key in the address (`api_key=` in the query string, per
  https://open.gsa.gov/api/get-opportunities-public-api/), which the Gate
  cannot hold. Ask the owner to paste or upload the notice and add it with
  `grants add <sam.gov url> --title ... --funder ... --deadline ... --text
  <file>`.
- **NIH Guide.** Its feeds answered 403 to automated reads on 2026-10-15.
  NIH funding opportunities also appear on Grants.gov, so the extract
  covers them; ask the owner for the notice text for anything else.
- **EU Funding & Tenders portal and TED.** Their search interfaces take
  POST requests. Ask the owner to paste or upload the call or tender.
- **Paid directories** such as Candid's Foundation Directory. If the owner
  subscribes, they export and upload results.

When a read is refused by the Gate, the command says which host. Tell the
owner; never look for a way around it.

## Federal

- **Agency forecasts.** Grants.gov carries forecasts months before some
  notices. Lead time is worth more than anything else: it is the only way to
  prepare instead of react. `grants show` marks a forecast's status.
- **Agency pages.** Some agencies publish program pages, webinars and FAQs
  beyond the notice. Read them on the agency's own site.
- **SBIR and STTR.** Federal research and development funding for small
  businesses; NSF's solicitations appear in the NSF feeds and on Grants.gov.
  Defense and other agencies' topics may sit on their own portals or
  SAM.gov; the owner pastes those.
- **Contracts.** Procurement is not a grant: it buys a service, and SAM.gov
  posts it. The go/no-go still applies, with more weight on past
  performance, bonding and pricing.

## State and local

State agencies, counties and cities run their own grant portals, often
fed by federal money passed through. They are often smaller and less
crowded than national competitions, and a better fit for a small
organization. Search the state's own portal and the agency pages that match
the owner's work; add each opportunity with `grants add`.

## Foundations and corporate giving

**Research a foundation before writing.** `grants funder "<name>"` finds
its EIN; `grants funder <EIN>` shows its type, assets and filings. A
private non-operating foundation files Form 990-PF; `grants_paid` is the
form's Part I line 25, contributions, gifts and grants paid. Open the
latest 990-PF PDF and read its Supplementary Information (Part XIV on the
2025 form):

- a checked box saying it "only makes contributions to preselected
  charitable organizations and does not accept unsolicited requests" means
  no cold application: a no-go unless someone can introduce the owner;
- the contact, form and deadlines for applications, and any limits by
  place or field;
- the list of grants paid, which shows who it really funds and at what
  size.

Sources: Form 990-PF (2025), https://www.irs.gov/pub/irs-pdf/f990pf.pdf;
the IRS's foundation codes, https://www.irs.gov/pub/irs-soi/eo-info.pdf;
the SOI extract field guide, https://www.irs.gov/pub/irs-soi/24eofinextractdoc.xlsx
(all read 2026-10-15). Filings lag: on 2026-10-15 the newest extracted
data for one large foundation was its 2023 tax year, with a 2024 PDF only.

**Community foundations** pool local giving and fund local work; their
calls are on their own sites. **Corporate giving** programs and company
foundations are often relationship-driven; a company foundation files a
990-PF like any private foundation.

## Outside the US

- **EU.** The Funding & Tenders portal lists calls for EU programmes; TED
  lists public tenders. An organization needs an EU Login account and a
  Participant Identification Code; see `references/registration.md`.
- **National and regional portals.** Most countries publish public funding
  on a national site. Ask the owner where they find opportunities today and
  search there. The filter, the go/no-go and the drafting steps are the
  same; only the sources change.

## Filtering and frequency

Filter hard and show the count, because the owner only trusts a filter
they can see. The shape of the report (the numbers are only an example):

```
Grants.gov extract: 1,100 open
  → 30 match the keywords and entity type
  → 10 due in more than 15 working days
  → 3 recommended for a full go/no-go
Cut for eligibility: 12 (state and local governments only)
Cut for time: 20 (due within 15 working days)
```

Grant cycles are slow: a weekly read is enough for most owners. Review
forecasts each quarter. Show near-misses once a month; a pattern in what
gets cut (bonding, match, registration) is a decision for the owner.
