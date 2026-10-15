# FEMA individual assistance

FEMA's Individuals and Households Program (IHP) helps people whose county
is in a presidential disaster declaration that includes individual
assistance. It covers uninsured or underinsured needs: temporary housing
(rent or hotel money), repairs to an owner-occupied primary home, a
temporary housing unit when no rental is available, and other serious
needs. It is not insurance and does not make people whole.

Sources: 44 CFR 206.110 to 206.117 (eCFR, current to 2026-10-13); FEMA's
Individuals and Households Program page (updated 2026-07-28).

## Is help available here?

`claim fema check --state <ST> --county <name>` reads OpenFEMA's
declarations (keyless) and lists each declaration covering the county or the
whole state since a date (a year by default), whether individual assistance
was declared, FEMA's listed last date to apply, and the standard 60 days.
An emergency (EM) declaration often comes first and has no individual
assistance; a major disaster (DR) declaration may add it, sometimes days
later, and counties can be added by amendment. Check again if the county is
not listed yet. The disaster's page on fema.gov and DisasterAssistance.gov
are the authority; OpenFEMA's records are raw data.

## Deadlines

| What | When | Rule |
| --- | --- | --- |
| Apply (register) | 60 days after the declaration, unless FEMA extends it; FEMA's listed date wins | 44 CFR 206.112(a), (b) |
| Late registration | 60 more days after the period ends, with an explanation of the delay | 206.112(d) |
| Counties added later | FEMA may reopen registration for 60 days for the added counties | 206.112(c) |
| Appeal a decision | within 60 days after the date FEMA notified the owner | 206.115(a) |
| FEMA's answer to an appeal | within 90 days of receiving it; final | 206.115(e) |
| Length of help | up to 18 months from the declaration unless extended | 206.110(e) |

`claim fema deadlines --declared <date> [--fema-deadline <date>]
[--decision <date>] [--appeal <date>]` computes them. On a tracked claim,
`claim open ... --declared <date> --fema-deadline <date>` adds them to
`claim due`, and `claim log <n> fema-registered|fema-decision|fema-appeal`
moves them along.

## Maximum awards

Each household's IHP financial help for one disaster is capped, separately
for housing and for other needs; rental and lodging help and some
disability-related costs are outside the caps (44 CFR 206.110(b)). The caps
change each federal fiscal year with inflation:

| Declared | Housing | Other needs | Source |
| --- | --- | --- | --- |
| 2024-10-01 to 2025-09-30 | $43,600 | $43,600 | 89 FR 84923 |
| 2025-10-01 to 2026-09-30 | $44,800 | $44,800 | 91 FR 61429 |
| from 2026-10-01 | not yet published (checked 2026-10-15) | | |

## Insurance comes first

If the owner has insurance, FEMA helps only after a claim is filed with
every policy that may apply and it is denied, significantly delayed through
no fault of the owner (who then repays FEMA from later insurance money), or
leaves needs unmet. FEMA does not pay for what insurance covers (44 CFR
206.113(a)(2) to (6), 206.110(h)). So: file the insurance claim, keep the
insurer's settlement or denial letter, and send it to FEMA. An owner who
gets FEMA help and later insurance money for the same need must repay FEMA.

## Applying

The owner applies online at DisasterAssistance.gov, by phone at
1-800-621-3362 (FEMA's helpline), or in person at a Disaster Recovery
Center. Expect questions about the damaged address and a current address, contact
details, household members, income, insurance details, a description of the
damage, and bank details for direct deposit. FEMA may inspect the home and
ask for proof of ownership and occupancy and of identity. The owner signs
and submits everything; at a sign-in, use `comis handoff request`.

FEMA help is not counted as income for federal means-tested benefits, and
it cannot be garnished (44 CFR 206.110(f), (g)).

## Other help FEMA points to

FEMA's survivor resources page (updated 2026-08-17) lists Disaster Legal
Services (free legal help for low-income survivors, including insurance
claims and FEMA appeals), disaster case management, and disaster
unemployment assistance, when activated for a disaster. Call the helpline
to ask what is open in the area.

## Credit

This product uses the Federal Emergency Management Agency's OpenFEMA API,
but is not endorsed by FEMA. Endpoint: OpenFEMA Disaster Declarations
Summaries, version 2 (https://www.fema.gov/api/open/v2/DisasterDeclarationsSummaries);
`claim fema check` prints the time each read was made.
