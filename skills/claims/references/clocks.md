# Insurer response clocks

How fast an insurer must answer is state law, and states differ. The
command computes clocks only for states whose own statute or regulation was
read and encoded in `data/insurer-clocks.json`, and refuses every other
state. For an uncovered state, tell the owner to ask the state's insurance
department (NAIC keeps the list at
https://content.naic.org/state-insurance-departments) and keep the claim
diary anyway: dated facts are useful in any state.

## How a clock is counted

- A clock starts on an event the owner logs: `notice` (claim reported),
  `communication` (the owner wrote something that needs an answer),
  `proof` (the proof of loss and every item asked for went in), `more-time`
  (the insurer wrote that it needs more time), `accepted` or `partial`.
- It is met by a later event: for example `acknowledged`, `reply`,
  `accepted`, `partial`, `denied`, `paid`, `status-letter`.
- Status: met, late (done after the due date), extended (the insurer gave a
  timely more-time notice, so the follow-up clock governs), open, overdue.
  Owner rows without a completing event show open or passed; coverage rows
  show runs or ended.
- Calendar-day rules do not roll past weekends or holidays. Business-day
  rules skip weekends and the state's own holidays, listed in the data file
  for 2024 to 2027.
- The clock for a decision usually starts when the insurer has everything it
  asked for, which is a judgment call. Log `proof` on the day the last item
  was sent, and keep proof of sending.
- A clock that passes is a fact to record and, if it keeps happening, to
  report. It never extends the owner's own deadlines.

## The covered states

**California** (calendar days; 10 CCR 2695.5 and 2695.7; Insurance Code
2051.5, 2060, 2061, 2071 and 10103.7). Acknowledge, send forms and begin
investigating within 15 days of notice; answer other communications within
15 days; accept or deny within 40 days of proof of claim, or send written
notice of the need for more time and repeat it every 30 days; pay within 30
days of accepting. Owner side under the standard fire policy: proof of loss
within 60 days unless extended in writing; suit within 12 months of the
loss (24 for a state of emergency). State-of-emergency losses add longer
living-expense coverage, a four-month advance, a contents advance of 60
percent of the limit up to $350,000 (from 2026-01-01), at least 100 days
before proof of loss can be required and at least 36 months to collect
replacement cost. Open such a claim with `--emergency`.

**Florida** (calendar days; Fla. Stat. 627.70131 and 627.70132). Acknowledge
within 7 days and send forms; begin investigating within 7 days of the proof
of loss; inspect, if needed, within 30 days of it; pay or deny within 60 days
of notice of an initial, reopened or supplemental claim, with interest after
that. The 60 days pause during state mediation and while an information
request goes unanswered past 10 days. Owner side: notice of a new or
reopened claim within 1 year of the date of loss, of a supplemental claim
within 18 months; a lawsuit within 5 years of the loss after a pre-suit
notice. The Department of Financial Services runs free mediation.

**New York** (business days; 11 NYCRR 216.4 and 216.6). Acknowledge within 15
business days; reply to other communications within 15 business days;
accept or reject in writing within 15 business days of a properly executed
proof of loss and every item requested (30 if arson is suspected), or say
more time is needed and write again every 90 days; pay an agreed amount
within 5 business days.

**Texas** (Insurance Code chapter 542, subchapter B). Acknowledge, begin the
investigation and request what is needed within 15 days of notice (30
business days for an eligible surplus lines insurer); accept or reject in
writing within 15 business days of receiving every item required, or say
why more time is needed and decide within 45 days of that notice; pay within
5 business days of accepting (20 for surplus lines). When the commissioner
defines a weather catastrophe or major natural disaster, every deadline gets
15 more days: open the claim with `--emergency`. Non-compliance carries
interest and attorney's fees under 542.060; that is a lawyer's matter.

**Flood (NFIP), every state.** Federal rules apply instead of state ones:
`references/flood.md`.

## The NAIC model regulation

The National Association of Insurance Commissioners' Unfair Property and
Casualty Claims Settlement Practices Model Regulation (Model 902, copyright
1997 NAIC) is a template many states adapted, often with changes. Its
timelines, summarized: acknowledge in 15 days (section 6A); reply to other
communications in 15 days (6C); accept or deny within 21 days after proofs
of loss (7A); if more time is needed, say so within 21 days and write every
45 days (7B); pay undisputed amounts within 30 days of affirming liability
(7F); days are calendar days (3D). `claim model` prints the list. It is not
law in any state by itself, and the command never computes a date from it.
Its only use is to know what to ask the state's insurance department.

## Refreshing the data

Each state rule names its citation, a link, and the date it was read. To add
a state: read the state's own statute or regulation (not a summary), add
rules with `in_force_from` where known, add its holidays if it counts
business days, add a test that checks a computed date against the text, and
only then list it under `states`. Recheck every state each year and move
`covers.until` only after that recheck.
