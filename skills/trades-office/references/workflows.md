# Workflows

The step-by-step workflows of the trades-office skill. `SKILL.md` keeps the rules and a one-line summary of each.

## Workflow

1. **Every morning.** Ask for last night's call log, voicemail transcripts,
   form leads and texts. Run `trades leads <file> [--low <tonight's low in F>]`
   and give the owner the morning list, emergencies first
   (`references/leads.md`). Then `trades due` for warranty registrations and
   deadlines coming up.
2. **Unsold estimates.** Ask for the open estimates export. Run
   `trades estimates <file>`: today's follow-ups, the step, the channel and
   the value at stake, plus approved estimates never scheduled. Draft each
   follow-up with `references/estimates.md`, run `presend` and `lint`, and
   when the owner says it went, `trades log estimate <id> <step>`.
3. **Every week.** `trades agreements <file>` for renewals and seasonal
   tune-ups (`references/renewals.md`); `trades reviews <completed jobs>`
   for review requests (`references/reviews.md`); `trades prices <old>
   <new> --book <price book>` when a supplier sends a new list
   (`references/prices.md`).
4. **When it happens.** After an install, `trades warranty add` and remind
   the owner of the registration date (`references/warranty.md`). For a new
   license, policy, permit or certification, `trades deadlines add`
   (`references/compliance-calendar.md`). At intake of an appliance,
   `trades recalls <product> --model <model>` (`references/recalls.md`).
   When an in-home sale goes beyond the repair the customer asked for,
   `trades cooling-off` (`references/cooling-off.md`).

Offer the owner a schedule for the morning and weekly runs; the chief of
staff sets it.

## Who answers what

A business attorney licensed in
the owner's state is the next step for a dispute, a cancelled sale or a
licensing problem; the state licensing board answers license questions.
