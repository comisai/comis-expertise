# Workflows

The step-by-step workflows of the creator-office skill. `SKILL.md` keeps the rules and a one-line summary of each.

## Workflow

1. **Sponsor inbox.** Save each message as `.eml`, or as text starting with
   its `From:`, `Reply-To:` and `Subject:` lines. Run `creator screen <file>
   --brand <brand> [--attachment <name>]`, then read the message yourself.
   `scam-risk`: stop and tell the owner why. `verify_first`: the owner checks
   the sender on the brand's own site before any reply. Otherwise draft the
   reply from `references/inbox.md`, lint it, and record the lead with
   `creator deal add`.
2. **Rate card.** `creator rates --file <export> --last 10 --cpm <low-high>`
   (or `--views`). The owner chooses the CPM range and the add-on
   percentages; save the card with `--save`. See `references/rates.md`.
3. **Contract.** `creator contract <file> --deal <id>`. Explain each flag and
   missing clause with `references/contracts.md`, then draft the reply with
   the owner's questions and counters. The owner negotiates and signs.
4. **Deliverables.** `creator deliverable add <deal> --what ... --post-by
   <date>`; log `draft-sent`, `feedback`, `approved`, `posted --url` and
   `stats --views`. Tell the owner when `over_rounds` appears.
5. **Disclosure.** Before anything sponsored goes live, run `creator disclose
   <draft> --platform <p> --kind <paid|gifted|affiliate|own-brand> --brand
   <brand> --kids yes|no --ai <answer> --used yes|no`. Fix every error, then
   give the owner the `flags` to set. See `references/disclosure.md`.
6. **Getting paid.** Record the invoice when it is sent (`creator invoice
   add <deal> --number <n> --amount <a> --terms 30|60|90`). `creator chase`
   names each overdue payer, the step and the tone; draft one reminder per
   payer from `references/deals.md`, run `creator lint <file> --kind
   reminder --deal <id>`, and log it when the owner sends it.
7. **Taxes.** `creator tax dates`, `creator tax setaside --year <y> --profit
   <n>` (or `--from-ledger --expenses <n>`) and `creator tax forms --year
   <y>`. Record income that did not come through an invoice with `creator
   income add`. See `references/taxes.md`.
8. **Every week.** Offer the routine: `creator due --within 14`, then
   `creator chase`. If the owner wants it weekly, ask the chief of staff to
   schedule it.
