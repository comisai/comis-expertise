# Workflows

The step-by-step workflows of the claims skill. `SKILL.md` keeps the rules
and a one-line summary of each.

## Workflow: a claim

1. **Report and date it.** If the owner has not reported the claim, help
   them do it in writing (`references/letters.md`). Log every step:
   `claim log <n> notice --on <date>`, then `acknowledged`, `proof`,
   `inspection`, `estimate`, `more-time`, `accepted`, `partial`, `denied`,
   `paid` as they happen. `claim show <n>` lists every clock and its status.
2. **Document the loss** (`references/inventory.md`). Photos first
   (`claim photo add`), then the room-by-room inventory (`claim item add`
   or `claim item import <n> <csv>`; `claim template inventory` gives the
   columns), then additional living expenses (`claim ale add`). `claim
   items` and `claim ale list` give exact totals and show what lacks proof.
3. **Proof of loss.** Help the owner assemble it from the inventory, the
   estimates and the expense log (`claim export <n> --out <file>`). The owner
   signs and swears to it.
4. **Track the insurer.** `claim due` lists what is due or overdue. Offer
   the owner a weekly schedule that runs it. When a clock is overdue, draft
   `claim letter <n> --kind status --out <file>`.
5. **Settle or dispute** (`references/dispute.md`). Compare the offer with
   `claim compare <n> --offer <amount> [--estimate <n>] [--deductible <n>]`.
   For more damage found later, `claim letter <n> --kind supplement --since
   <date>`. For a low offer, `--kind dispute`. Explain appraisal and, in
   Florida, state mediation; the owner decides.
6. **Escalate.** Draft `claim letter <n> --kind complaint` for the state
   department named in `claim states`; the owner files it on the
   department's site.

## Workflow: a disaster

1. `claim fema check --state <ST> --county <name>` shows declarations and
   whether individual assistance is open, with FEMA's last date to apply.
2. `claim fema deadlines --declared <date> [--decision <date>]` gives the
   registration, late registration and appeal deadlines and the IHP
   maximum. File with insurance first; FEMA covers only what insurance does
   not (`references/fema.md`). The owner applies at DisasterAssistance.gov.
3. Flood damage needs a flood policy: `claim clock --kind flood --loss
   <date>` (`references/flood.md`).
4. Before a disaster: `claim ready --people <n> --days <n>` and `claim
   alerts --state <ST>` (`references/readiness.md`).
