# The care brief

One living brief per person: a dated snapshot of what is going on, what to
do next and what to ask. The structure, the source-of-truth rule, the
three-action limit, the five-question limit and the no-contact rule are
adapted from petergyang/fuck-cancer (MIT; see NOTICE), widened from cancer
to any condition and to caring for an older parent.

## One source of truth

- Keep the facts in the care record (`care add`, `care med add`, `care doc`)
  and render the brief from it with `care brief <label> --out <file>`. Never
  keep a second tracker in another file or task.
- At the start of each care conversation, read the record first:
  `care show <label>` or the saved brief. Then change only what the owner's
  new information changes.
- Save the brief where the owner asks, in the owner's folder. The command
  refuses to write into the skill folder.
- If the owner wants to approve changes first, show the exact entries you
  will add, then add them.

## What goes in it

`care brief` writes these sections, in this order, and leaves out nothing
silently: an empty section says "None recorded".

1. **Title and date.** "<Label>'s care brief" and the date it was prepared.
   Never put a diagnosis or alarming words in the title.
2. **What to do next.** At most three dated items: the next appointment,
   a refill to ask for, a task, a records request that is due. Each names
   the thing and the date.
3. **Questions for the next appointment.** At most five, the owner's own
   first. Questions for the office (for example, what authorization it
   needs) are marked.
4. **Questions for the pharmacist.** Recalls, shortages and label
   mentions the record raised, at most five.
5. **Conditions.** As the owner or the records state them, with the date
   they began when known. Past conditions are marked.
6. **Medicines.** The matched name, what the bottle says, the directions as
   printed on the prescription label, the reminder times the owner chose,
   the prescriber and when the supply runs out.
7. **Allergies.** With the reaction. If none are recorded, the brief says
   that no record is not the same as no allergy.
8. **Care team.** Name, role, NPI and phone.
9. **Recent visits.** The last 180 days, newest first.
10. **Who does what.** Open tasks with the person doing them and the due
    date, and records requests waiting on a provider.
11. **Documents.** Advance directive, health care proxy, HIPAA
    authorization, POLST and financial power of attorney: have, missing,
    outdated or unknown, and where each is kept.
12. **Care log.** Short dated notes, newest first: what happened, what
    changed, what was decided and by whom.
13. **Sources.** The NLM statement when RxNorm matched a medicine, and the
    openFDA credit and "unvalidated" disclaimer when FDA data raised a
    question.

## Writing the entries

- Use the owner's words for facts and the records' words for results. Do
  not upgrade "possible" to "confirmed" or a symptom to a diagnosis.
- Never invent a date. A visit without a date is a task ("book the
  cardiology follow-up"), not a visit.
- A pending result is folded into the related item ("biopsy result
  pending, expected next week"), not a separate line.
- Keep identifiers out of the record: the command refuses six or more
  digits in a row and Social Security or card numbers. Member IDs and
  record numbers belong on the insurance card and the owner's own copy of
  the brief, added by the owner if they want them there.

## Questions for clinicians

Good questions are short, first person, respectful and about the decision
in front of the person:

- "What are the choices, and what would each change for her day to day?"
- "What should we watch for at home, and when should we call?"
- "Would it be useful to involve a specialist, or palliative care?"
- "Can we go through the medication list together?"

Do not ask for facts the report already states, imply the clinician missed
something, or name a treatment the owner has not heard about from the care
team. A question about a dose or a combination is fine; a statement about
one is not (see `boundaries.md`).

## After an appointment

1. Close answered questions with `care close <id> --answer "<the answer as
   the owner reports it>"`.
2. Mark the visit done (`care close <id>`) and log what happened
   (`care add <label> note "<what changed>"`).
3. Add or stop medicines only as the prescriber decided:
   `care med add`, `care med stop <id> --on <date>`.
4. Re-render the brief and run `care check <brief file> --sources <the
   owner's notes>`. Tell the owner what changed and name one next step.

## Tone

Write like a calm person who has read everything. Use the relationship the
owner uses ("your mom"), not "the patient". Acknowledge worry in a sentence,
then give one manageable next step. No battle language, no false
reassurance, no alarm.

## Caring for an older parent

Add these when they apply: who holds the health care proxy and where the
original is, the POLST if a clinician completed one, the pharmacy and how
refills are picked up, who goes to which appointment, and which sibling or
helper does what (`care add <label> task "<task>" --who <name> --due
<date>`). `caregiving.md` has the full checklist.
