# Unsold estimates

An estimate nobody follows up is the quietest leak in a trades business. A
large contractor survey (ServiceTitan with Thrive Analytics, 2025, vendor
data) found that 47% of contractors with $10M+ revenue say estimate
follow-up brings 11-15% of their income. A texting vendor (Hatch) reports a
60% average response to a follow-up sent two days after the estimate. Treat
both as direction, not benchmarks: they are vendor figures.

## The run

1. `trades estimates <export>`. Read the summary line to the owner first:
   open estimates, their total, and what is due today.
2. Show `approved_not_scheduled` next. Money already won and not yet booked
   is the fastest to collect.
3. For each row in `due`, draft one message for its `step` and `channel`.
   `held` rows get no draft; say why (a message went out in the last two
   days, the customer asked for changes, or there is no way to reach them).
4. Run `trades presend <customer> --channel <channel> --kind followup` and
   `trades lint <draft> --kind followup --channel <channel> --sources
   <estimate file or notes>` for each draft.
5. Show the owner the drafts one by one with the estimate beside each.
6. When the owner says a message went, log it:
   `trades log estimate <number> <step> --channel text`. A won or lost
   estimate: `trades log estimate <number> won` (or `lost`). Reopening a
   closed one: `reopened`.

The command sends only the latest step that is due. An estimate 10 days
old that was never followed up gets the day-7 message, not day 2 and day 7
together. A step already logged is never repeated, and an earlier step never
comes back after a later one.

## The steps

Default cadence: day 2, day 7, day 21, close-out at day 30. The owner can
change it: `trades setup --cadence 3,10,25 --close-after 35`.

- **First (day 2): a short check-in.** Name the job, offer to answer
  questions or walk through the options. No pressure.

  > Hi Dana, it's Sam from Example Plumbing. Any questions about the water
  > heater estimate we sent Thursday? Happy to walk you through the two
  > options. Sam

- **Middle (day 7): add something useful.** The photo of the worn part, the
  difference between the options, a lower-cost option if the estimate has
  one, financing only if the owner offers it. One idea per message.
- **Last (day 21): one last check.** Ask if anything changed or if the
  timing is wrong.
- **Close-out (day 30): close it politely.** Say the estimate will be closed
  and that a reply reopens it. Close-outs draw replies because they are
  honest.

  > Hi Dana, I'll close out the water heater estimate for now so it doesn't
  > clutter your inbox. If you want it later, just reply and I'll reopen it.
  > Sam

Texts stay under about 320 characters (two message segments). Emails can
say more but should still fit on a phone screen.

## Never

- Invent urgency: "price goes up tomorrow", "only today", "last chance".
  Use a date only when it is true and the owner set it (a manufacturer price
  increase with its effective date, an estimate's printed expiry).
- Offer a discount, a free add-on or financing the owner has not approved.
  `lint` blocks these until `--owner-approved` is passed, and then the draft
  must say exactly what the owner agreed.
- Quote a number the estimate does not hold. `lint --sources` lists every
  number the sources do not back.
- Follow up an estimate marked "changes requested" before the owner revises
  it, or one the customer declined.
- Text a customer without consent on file. With only an email, use email;
  with only a phone and no consent, the owner calls in person.

## Stale estimates

The command flags anything older than 90 days. Ask the owner whether to
revive it with a fresh price or drop it. A revived estimate needs a new
price, because costs move (see `prices.md`).

## In-home sales

When an estimate written during a repair visit sells more than the repair
the customer asked for (a whole new system during a repair call), the FTC
Cooling-Off Rule may give a three-day right to cancel. Run
`trades cooling-off` and see `cooling-off.md`.
