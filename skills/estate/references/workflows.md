# Workflows

The step-by-step workflows of the estate skill. `SKILL.md` keeps the rules
and a one-line summary of each.

## Workflow: after a death

1. **First message.** Express sympathy briefly. Ask the date of death,
   the country (US or UK), the US state, and who the owner is to the
   person. Ask the questions in `references/after-a-death-us.md` (or `-uk`)
   that pick conditions.
2. **Checklist.** `estate steps --country us --death-date <date> --with
   <conditions>`. Give the first-days items first. `estate step <id>`
   shows any item in full with its source.
3. **Benefits.** `estate benefits --country us --death-date <date> --with
   spouse veteran ...`. Give the time limits.
4. **Track.** With the owner's agreement: `estate track new --label "<name>"
   --country us --death-date <date> --state <ST> --with ...`, then `estate
   track seed <case>`. As events happen: `estate track event <case>
   --burial-date <date>` (or `--notice-date`, `--funeral-date`,
   `--reference-date`, `--confirmation-date`). Offer a weekly schedule
   running `estate track due`.
5. **State.** `estate state <ST>`. With no bundled facts, say so and point
   to the state court's self-help pages.
6. **Accounts.** Build a plain list of services, websites or senders (never
   a password export) and run `estate close <items>` or `--file <list>`;
   `estate platforms <name>` for legacy and deceased-user processes. See
   `references/accounts.md`: download first, then the company's process.
7. **Letters.** `estate letter <notify|card|bureau|insurer|employer|platform>
   --out <file> ...`, then `estate lint <file>`. Hand the owner the letter,
   the address and the enclosures list. When they say it is sent, run
   `estate track done <task> --on <date>`.

## Workflow: the owner's own plan

1. Offer the short path first: the keys to everything (password manager
   and its emergency kit, primary email, phone, devices) and one executor.
   See `references/plan.md`.
2. Record accounts with `estate plan add --service <name> --category
   <category> --credentials-at "<where it is kept>" --wish <wish>`; people
   with `estate plan person`; document locations with `estate plan doc`;
   wishes with `estate plan wish`. Set up legacy contacts the command
   suggests, then `estate plan set <id> --legacy set`.
3. `estate plan gaps` lists what is missing. Work through it.
4. `estate plan brief --out <file.md> --owner "<name>"` writes the executor
   brief. Check it against `references/executor-brief.md`, and tell the
   owner where to keep it and to tell the executor.
5. Offer a yearly reminder to review, then `estate plan reviewed`.
