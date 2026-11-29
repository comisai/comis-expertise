# Workflows

The step-by-step workflows of the care skill. `SKILL.md` keeps the rules
and a one-line summary of each.

## Workflow: the care brief

1. `care person add <label> --relation <relation> --private "<full name>"`.
2. Record what the owner gives: `care add <label> condition|allergy|
   clinician|visit|question|task|note <text> [--on D] [--due D] [--who W]
   [--detail T] [--npi N]`.
3. Before an appointment: `care questions <label>`; the owner's questions
   come first, five at most for the visit.
4. `care brief <label> --out <owner folder>/<label>-brief.md`, then
   `care check` it. Tell the owner what changed and the next step.
5. After the visit: `care close <id> --answer "<answer>"`, a note, and
   any medicine the prescriber started or stopped
   (`references/brief.md`).

## Workflow: the medication desk

1. `care med add <label> <as written> --instructions "<as printed>"
   [--times HH:MM,...] [--supply-days N --filled D --refills N]` for each
   bottle, supplements included. Read the `check` line back to the owner.
2. `care med label <id>` quotes the label, dated, and says if DailyMed has
   a newer version. `care med mentions <label>` lists where labels name
   each other or an allergy.
3. `care med watch` lists recalls and shortages and marks what is new.
   Offer a weekly run through the chief of staff. Never tell the owner to
   stop a medicine; ask the pharmacist about the bottle's lot.
4. `care med filled <id> --on D`, `care due` for refills,
   `care med schedule <label>` for the day's times
   (`references/medications.md`).

## Workflow: finding care

- Clinicians: `care find clinician --specialty <word> --zip <zip>`, then
  `care find npi <npi>` before adding one to the care team.
- Facilities: `care find facility nursing-home|home-health|hospice|hospital
  --state ST [--city C]`. Ratings are one input; show the parts and the
  flags, and offer the visit questions.
- Trials: `care find trial --condition <c> [--near LAT,LON]`; three to
  five, explained plainly, each ending "Ask your doctor whether you
  qualify" (`references/finding-care.md`).

## Workflow: caregiving

`care docs <label>` tracks the advance directive, health care proxy, HIPAA
authorization, POLST and financial power of attorney; `care authcheck
<file>` checks an authorization form; `care records <label> --provider P
--received D --as self|representative|authorization` tracks a records
request against the 30-day federal rule. Tasks with `--who` say who does
what (`references/caregiving.md`).
