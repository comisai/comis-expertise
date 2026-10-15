# Air passenger rights

`trip rights` applies three sets of rules to one disrupted flight and shows
which reach it. The rules are in `data/rights-eu.json`, `rights-uk.json` and
`rights-us.json`, each with its article or judgment; `trip rules --regime
<r> --on <date>` lists them. The flight's scheduled departure date picks the
rules in force.

## What decides the answer

| Fact | Why it matters | Ask for |
| --- | --- | --- |
| First departure and final destination airports | Scope and distance band; with connections, the great circle distance from the first departure to the final destination (Bossen, C-559/16) | the booking confirmation |
| Operating airline's licence (EU, UK or other) | Flights into the EU or UK are covered only on certain airlines | the airline that flew the plane, not the one that sold the ticket |
| Arrival delay at the final destination | Compensation thresholds; arrival is when a door opens (Germanwings, C-452/13) | scheduled and actual arrival times |
| Notice of a cancellation, and the replacement offered | Exceptions for early notice | the airline's messages with dates |
| The reason the airline gave | Extraordinary circumstances | the airline's words |

## EU: Regulation (EC) No 261/2004

- **Scope**: departures from an EU airport (any airline); arrivals in the
  EU from outside on an EU airline. The EU includes its outermost regions
  (Canary Islands, Madeira, Azores, Reunion, Guadeloupe, Martinique, French
  Guiana, Mayotte, Saint-Martin); EU rules also apply to flights to and
  from Iceland, Norway and Switzerland.
- **Compensation**: EUR 250 / 400 / 600 by distance (1,500 km; 3,500 km;
  intra-EU flights over 1,500 km stay at 400). A delay at the final
  destination of three hours or more counts (Sturgeon; Nelson). Cancellations
  count unless notice was early enough (Art. 5(1)(c)). Denied boarding
  counts at once (Art. 4(3)).
- **Cuts**: 50% when re-routing arrives within 2, 3 or 4 hours by band; and
  for band (c) delays of three to four hours (Sturgeon para. 63).
- **Extraordinary circumstances**: the airline must prove them and that it
  took all reasonable measures. A technical fault is usually not one
  (Sturgeon, ruling 3).
- **Care and refund**: meals, calls and a hotel from a 2, 3 or 4 hour
  departure delay; a refund choice from five hours or after a cancellation.
- **Time limit**: none in the regulation; national limitation applies
  (More, C-139/11). Do not state a number unless the owner names the
  country and you can cite its law.

### From 23 October 2027: Regulation (EU) 2026/2202

Published in the Official Journal on 2 October 2026, in force on 22 October
2026, applying from 23 October 2027. Same amounts; the delay must exceed
three hours; the 50% cut is for band (c) only, up to four hours late;
cancellation notice of 14 days, or later with a close replacement; claims
within nine months of departure; the airline must pay or explain within 30
days, naming the circumstance from the new Annex. The command switches by
flight date.

## UK: UK261

Retained Regulation 261/2004 as amended for the UK. Departures from a UK
airport; arrivals in the UK on a UK or EU airline; arrivals in the EU on a
UK airline. GBP 220 / 350 / 520 (no intra-EU band). Delay of three hours or
more (Art. 6(3), since 14 December 2023). Limitation under Limitation Act
1980 s. 9: six years in England and Wales; the CAA notes five in Scotland.
Escalation (CAA): if the airline has not given a final answer within eight
weeks, or the answer is unsatisfactory, go to its ADR body (AviationADR or
CEDR) or, if none, the CAA's Passenger Advice and Complaints Team; ADR
within 12 months of the final response.

If both EU and UK rules reach a flight (for example Paris to London on a UK
airline), the owner claims once.

## US: refunds, not compensation

The US has no cash compensation for delays or cancellations. 14 CFR Part
260 gives a **full refund** (fare, taxes, fees, to the original payment)
when the flight is cancelled or significantly changed (3 hours domestic, 6
international, a different airport, more connections or a downgrade) and
the owner does not fly or accept an alternative. Refunds are due within 7
business days (card) or 20 calendar days (other) of becoming due: `trip
refund`. A voucher is only an option the owner may accept; it must last at
least five years. Bag fees come back when a bag is more than 12, 15 or 30
hours late, with a Mishandled Baggage Report. Involuntary bumping from an
oversold flight leaving the US pays 200% or 400% of the fare, capped at USD
1,075 or 2,150 (Part 250). DOT is not enforcing the cancellation refund for
a flight that only changed its number until 7 July 2027.

## Evidence to keep

Booking confirmation; every airline message; boarding pass; photos of
departure boards with times; receipts for meals, transport and hotels; the
bag report reference. Ask the airline in writing for the reason.

## When to bring in others

- EU: the national enforcement body of the country of the incident (list in
  `rights-eu.json`), a European Consumer Centre, or the European Small
  Claims Procedure.
- UK: ADR or the CAA, as above; the small claims track after that.
- US: a DOT complaint.
- A lawyer: injury, a package holiday dispute, large consequential losses,
  or when the owner is sued. Avoid claims agencies' fees unless the owner
  chooses one.
