# Maintenance agreements and tune-ups

Agreements (memberships, service plans, comfort clubs) are recurring revenue
and fill the slow months. The risk is quiet: an agreement lapses because
nobody reminded the customer.

## The run

1. Ask for the agreements or memberships export.
2. Run `trades agreements <file>`. It lists:
   - **renewals due today**, at 30, 14 and 3 days before the end date by
     default (`trades setup --renewal-days 45,14,3` to change);
   - **lapsed** agreements that ended in the last 30 days;
   - **upcoming** reminders in the next two weeks;
   - **tune-ups due** this season for active agreements whose last visit was
     150 days ago or more, or never. The seasons are March to May for
     cooling and September to November for heating.
3. Draft one message per row, run `presend` (`--kind renewal` or
   `--kind visit-reminder`) and `lint`, and show the owner.
4. Log what went: `trades log renewal A1 30-day`, `trades log renewal A1
   renewed`, `trades log tuneup A1:2026:heating reminded` (the reference is
   agreement, year and season, as the command prints it).

Once a later reminder is logged, earlier ones are never sent late.

## What a renewal message says

- the plan, the end date and the renewal price, from the export only;
- what the plan includes, in the owner's words from the agreement;
- how to renew, and how to cancel if it renews automatically.

> Hi Pat, your Comfort Club plan with Example Heating ends on 31 October.
> Renewal is $189 for the year and includes your spring and fall tune-ups.
> Reply YES to renew, or call me with any questions. Sam

**Automatic renewals.** When the export says an agreement renews by itself,
the message is a notice: the date, the price, and how to cancel. Several
states have automatic-renewal laws that require advance notice and an easy
way to cancel; this skill has not verified them state by state. The FTC's
2024 amendments to its Negative Option Rule ("click to cancel") are not in
force: after federal court decisions the FTC recodified the rule's earlier
text, effective 12 February 2026 (91 FR 6507), and asked for comment on new
amendments in March 2026. Tell the owner to check their state's law before
changing how renewals are billed.

## Tune-up reminders

A tune-up the customer already paid for under the agreement is service
delivery, not marketing (`--kind visit-reminder`). A seasonal promotion to
customers without an agreement is marketing (`--kind campaign`): texts need
written consent on file, and emails need an opt-out and the postal address.

October is the low point of after-hours HVAC calls in ServiceTitan's
platform data, and spring comes before the summer peak; both are good
windows for tune-ups (vendor data, not a benchmark).

## Never

- promise a discount, a free visit or a price freeze the owner has not
  approved;
- say an agreement "must" be renewed or warn of breakdowns to push a sale;
- renew, charge or cancel anything: the owner does that in their system.
