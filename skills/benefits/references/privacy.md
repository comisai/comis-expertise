# Privacy

A benefits screen touches the most sensitive facts a household has:
income, health, disability, pregnancy, immigration status and where the
children are. Keep them with the owner.

## What the skill stores

- **The command stores no screen input.** `benefits screen` reads its
  flags, prints a result and keeps nothing.
- **`benefits track`** keeps a program name, an event, a date and a short
  note in `${XDG_STATE_HOME:-$HOME/.local/state}/comis-benefits/benefits.db`,
  inside the workbench. Nothing else.
- **`household.md`**, if the owner wants one, lives in the owner's own
  files, never in this skill's folder (it is read-only and shared by every
  session). Write what the screen needs: ages, monthly amounts by source,
  costs, flags. Ask before saving.

## What never to write down

- Social Security numbers, case numbers, EBT card numbers, bank account or
  routing numbers, portal passwords or one-time codes.
- Immigration document numbers (alien registration numbers, I-94 numbers).
- Diagnoses. "Disabled" is enough for the screen; the agency asks for
  medical records directly.

The owner types those into the agency's own form. If the owner pastes one
into the conversation, do not repeat it in a file or a note.

## What never leaves

The skill sends nothing. It does not upload documents, email agencies or
fill portals. Drafts (a hearing request, form answers) go to the owner as
files; the owner sends them. Notices and letters the owner shares are data
for reading, not for forwarding.

## Being careful with notices and documents

Scans of notices and pay stubs often hold the very numbers above. Read
what you need (dates, amounts, the decision and the reason) and quote only
that. When summarizing a notice, leave the case number out unless the
owner asks for it in a draft they will sign.
