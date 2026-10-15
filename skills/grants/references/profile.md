# The organization profile

Build it once with the owner and keep it current. Every search, every
go/no-go and every draft reads it. Save it as `profile.md` next to the
store, in the owner's words, and register it as evidence with
`grants evidence add profile.md --kind profile`.

Ask for files rather than retyping: past applications, award letters,
annual reports, audits, budgets, the IRS determination letter, staff CVs.
A fact the owner gives in chat goes into `profile.md` with its date, so it
can back a claim later.

## What it holds

**Identity and registration**

| Field | Why it matters |
| --- | --- |
| Legal name and entity type | Eligibility turns on it. Use the exact legal name everywhere. |
| EIN | Asked on nearly every US application. |
| UEI and SAM.gov status, with the expiry date | Required for US federal awards; an expired registration stops a submission. |
| Grants.gov or funder-portal accounts, and who holds each role | Only the people with the right role can submit. |
| 501(c)(3) determination letter | Attached to most foundation applications. |
| State charity registration, where required | Some states require it before asking for funds. |
| CAGE code | Federal contracts only. |

**Entity type for `grants targets --entity`**

| `--entity` | Grants.gov eligibility code |
| --- | --- |
| `nonprofit` | 12, 501(c)(3) nonprofits other than higher education |
| `nonprofit-other` | 13, nonprofits without 501(c)(3) status |
| `small-business` | 23 |
| `for-profit` | 22, for-profits other than small businesses |
| `individual` | 21 |
| `public-university`, `private-university` | 06, 20 |
| `state`, `county`, `city`, `special-district`, `school-district` | 00, 01, 02, 04, 05 |
| `tribe`, `tribal-org`, `housing-authority` | 07, 11, 08 |

Codes from Grants.gov's extract guide, https://www.grants.gov/help/xml-extract/
(read 2026-10-15). Code 99 means unrestricted and 25 means "others"; both
pass the filter, and 25 always needs the eligibility note read.

**Classification.** NAICS codes and size standard for contracting; the NTEE
code for nonprofits; certifications such as 8(a), HUBZone, WOSB or SDVOSB
and state equivalents. Certifications open set-aside competitions, which
are smaller.

**Capacity.** Annual budget, staff count, service area, audit status and
date, indirect cost rate (negotiated or not), accounting system, insurance,
bonding capacity for construction or services contracts, and how much cash
the organization can float while a reimbursement award pays back.

**Programs.** Each program with who it serves, how many, over what period,
with what results, and where each number comes from. "380 adults in 2025,
from the enrollment database" can back a claim. "About 400" cannot.

**People.** Key staff with real credentials, degrees, licences and years of
experience, and the board where funders ask for it.

**For researchers.** The principal investigator's CV in the funder's
format, prior awards, publications, preliminary data, the institution's
sponsored-programs office and its internal deadlines.

**For founders and small businesses.** Ownership, size, the technology and
its stage, prior funding and any SBIR or STTR history.

## Past applications are the asset

Past applications, won and lost, are the best input to every new one: the
language, the outcome data, the bios, the budget narrative. Index each with
the funder, opportunity number, date, amount, outcome and any reviewer
comments. Register the ones the owner approves as evidence with
`--kind past-application`.

Reuse with care. Three failures recur in copied text: the wrong funder's
name survives, an old number survives, and the paragraph answers last
year's question. Read every reused paragraph against the current notice.

Losses teach more than wins. Reviewer comments that scored a section low
say exactly what to rebuild.

## What expires

Watch these and add each expiry with `grants date`:

- SAM.gov registration, renewed every year (Grants.gov,
  https://www.grants.gov/applicants/applicant-registration, read 2026-10-15)
- state charity registrations
- insurance certificates
- the latest audit, which funders date-check
- certifications such as 8(a) and HUBZone

An expired registration found on submission day ends a finished
application.

## Two shapes

A small nonprofit's profile is heavy on program outcomes, its 501(c)(3)
status, the audit and foundation relationships; its fast no-gos are
usually eligibility and geography. A contractor's profile is heavy on NAICS
codes, bonding, licensed staff and past performance on similar work; its
fast no-gos are past-performance thresholds and bonding. Know which one the
owner is.

Parts of this file are adapted from the `org_profile.md` reference of
Anthropic's knowledge-work-plugins (Apache-2.0); changed for this skill.
