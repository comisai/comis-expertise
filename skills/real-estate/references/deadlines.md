# The deadline clock

A missed contingency deadline can cost the buyer the contingency or the
earnest money. The command computes dates; the contract decides how they
are counted. There is no state contract rule in this skill: forms differ by
state and by year, so every deadline is entered from the signed contract the
owner provides.

## Reading the contract

For each deadline, find in the contract:

1. **What starts the clock.** Usually the effective date, meaning the date
   of final acceptance (the last signature or delivery of the last
   counteroffer), not the date the offer was written. Some deadlines count
   from another one (a response period after the inspection deadline) or
   back from closing (the final walkthrough).
2. **Calendar or business days**, and what the contract calls a business
   day. The command's business days skip weekends and US federal holidays
   (5 U.S.C. 6103, as observed). If the contract also excludes state
   holidays, add them: `realty deal holiday <deal> 2026-11-27`.
3. **Whether the start day counts.** Most contracts count the day after
   the start as day 1; the command does too. Use `--count-start` when the
   contract counts the start day as day 1.
4. **What happens on a weekend or holiday.** Some contracts move the
   deadline to the next business day (`--roll`); many do not. Never roll
   unless the contract says so.
5. **The time of day**, such as 5:00 p.m. or 11:59 p.m., and whose time
   zone (`--time "5:00 p.m. local"`).

## Entering a deal

```
realty deal add --label "12 Oak St" --acceptance 2026-11-20 --closing 2026-12-28 --financed --client "user_a"
realty deal term 1 earnest-money --days 3 --business
realty deal term 1 inspection --days 10 --time "5:00 p.m."
realty deal term 1 inspection-response --days 2 --from inspection --roll
realty deal term 1 appraisal --days 17
realty deal term 1 financing --days 21
realty deal term 1 title-objection --on 2026-12-10
realty deal term 1 walkthrough --days 1 --before --from closing
```

Every answer shows the date, the weekday and the rule in words, such as
"2 calendar days after inspection, rolled off weekends and holidays from
2026-12-05". Show that to the owner beside the contract clause and ask them
to confirm. Running `deal term` again with the same name replaces the
rule.

`deal add` also creates tasks: `wire-warning` on the acceptance date,
`wire-reminder` five days before closing, and for a financed deal
`closing-disclosure` (below). Mark tasks and deadlines with `realty deal
mark <deal> <term> done|waived`.

## Changes

- **Extensions.** Only after every party signs the amendment: `realty deal
  extend <deal> <term> --to <date> --note "amendment 2"`. Deadlines counted
  from that one move with it.
- **A new acceptance date or a different count.** Run `deal term` again
  with the right options.
- **Termination or closing.** `realty deal close <deal> --outcome
  terminated|closed`.

Draft notices (a contingency removal, a repair request, an extension
request) for the owner and the broker to decide; never send one. Whether a
contingency is waived by silence, and what a missed deadline means, is the
broker's or an attorney's question.

## The Closing Disclosure

For most consumer mortgages the lender must make sure the borrower receives
the Closing Disclosure at least three business days before consummation.
For this rule a business day is every day except Sundays and the federal
legal public holidays on their actual dates, so Saturdays count and a
Friday observed for a Saturday holiday counts too. A disclosure that is
mailed or emailed rather than handed over counts as received three business
days after it is sent (12 CFR 1026.19(f)(1)(ii) and (iii), 1026.2(a)(6) and
its official comment).

`realty cd --closing <date>` gives the receive-by and send-by dates. A
change in the APR beyond tolerance, a change of loan product or a new
prepayment penalty restarts the three-day wait (1026.19(f)(2)(ii)). The
lender owns these dates; the agent asks the lender in time, because a late
disclosure moves the closing.

## Every day

`realty due` lists deadlines due within seven days and anything overdue;
`realty today` includes the next three days. A deadline today comes first in
the owner's brief, with its time of day.
