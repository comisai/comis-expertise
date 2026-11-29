# Workflows

The step-by-step workflows of the dating skill. `SKILL.md` keeps the rules
and a one-line summary of each.

## Workflow: the owner's profile

1. Ask for the bio and prompt answers in one file, one `#` heading per
   prompt, and the owner's real age. Ask them to read each app's limits on
   its own edit screen; save them with `dating profile limits`.
2. Run `dating profile check <file> --app <app> --age <n>`. Fix every
   `fix`; offer the `consider` items.
3. Rewrite in the owner's voice from facts they gave you. Photo advice is
   in `references/profile.md`. The owner posts.

## Workflow: a match and a message

1. Add the match from their profile: `dating match add --name <first
   name> --app <app> --interests "<a; b>"`. As they share things, `dating
   match note <id> "<text>" --kind remember|interest|boundary|dealbreaker|story`.
2. Track replies with `match set <id> --unanswered <n>` or `--replied`.
   Record `--sexual-talk mutual-yes` only when both said yes in words.
3. Draft from the chat and the notes (`references/conversation.md`). Save
   the chat with the owner's lines labelled `Me:` and run `dating draft
   check <draft> --match <id> --context <chat>`.
4. Blocked after a no: offer `dating end --kind after-no`, or no reply.
   When it ends, `match close <id> --reason <reason>`, then offer `match
   forget <id>`.

## Workflow: a suspicious match

1. Run `dating scam <chat file> --match <id>` (or `--text`).
2. Tell the owner the verdict, the signs with their sources and the `do`
   list. Never draft a reply that engages with a money, crypto or
   "verification" request (`references/scams.md`).
3. Offer drafts of the reports listed; the owner files them.
4. `dating verify --match <id>` gives the consistency checklist; record
   the owner's answers with `--set item=answer`.

## Workflow: a first date

1. Ask who, where (public), when, how the owner gets there and home,
   which friend gets the plan, and the check-in time.
2. Run `dating plan ...`. Give the owner the plan and the home-safe text
   to send their friend (`references/date-safety.md`).
3. Offer the `comis schedule add` reminder it prints; run it only if the
   owner says yes. This skill schedules nothing itself.
