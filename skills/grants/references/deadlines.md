# Deadline discipline

There is rarely an appeal for a late application. Treat every date as
exact and every portal as slow on the last day.

## Read the deadline exactly

- **Date, time and time zone.** A notice may say "11:59 p.m. Eastern", "5
  p.m. the submitting organization's local time" or "17:00 Brussels time".
  Write the time and zone into the milestone label when they matter:
  `grants date <id> "submit by 17:00 CET" --on <date>`.
- **Which deadline.** Letters of intent, pre-proposals and full proposals
  can each have their own date, and missing the first can bar the second.
  NSF's due-date feed names the kind ("Full Proposal Deadline Date",
  "Full Proposal Window").
- **Rolling and windows.** "Rolling" means reviewed as received; earlier is
  better. A window has an opening date too.
- **Changes.** Notices get amended. Before handing over, check the
  opportunity again (`grants show <id>` after the next feed, or the funder's
  page) for a changed date.

`grants show` gives `days_left` and `working_days_left`. Working days skip
weekends but not public holidays, so the real number can be smaller.

## Count back

Start from the deadline and place, in reverse:

1. the owner's submission, at least two working days early (this skill's
   default; portals slow down and validation can reject a file);
2. signatures and the authorized representative's final review;
3. a research institution's internal deadline, often days before the
   funder's;
4. partner letters, budget approval and any board vote;
5. the question deadline, usually well before the submission deadline and
   the only chance to settle an ambiguity;
6. drafting, then the owner's review;
7. registration, started on the first day if anything is not active (see
   `references/registration.md`).

Record each with `grants date <id> "<label>" --on <date>`. `grants due`
lists submission deadlines for pursuits not yet submitted, every open
milestone in the next 30 days (`--days N` to change), and anything overdue.
It also says "decide go or no-go" for undecided opportunities, and warns
when registration is not confirmed close to a deadline. Mark a milestone
finished with `grants date <id> "<label>" --done`.

## After submission

Grants.gov keeps the status of a submitted application, such as
"Validated", "Received by Agency" or "Agency Tracking Number Assigned"
(Grants.gov applicant FAQs, read 2026-10-15). The owner checks the status
while signed in; a submission that fails validation must be fixed and sent
again before the deadline. Record the confirmation number with
`grants status <id> submitted-by-owner --note "<number>"`.

## After an award

The work does not end at the award; a missed report can cost the next award
and sometimes the current one. Read the award terms with the owner and add
every date:

- progress and financial reports
- drawdown or payment request schedules
- match documentation
- budget change or no-cost extension request deadlines
- renewal or continuation applications
- closeout reports at the end of the period
- the yearly SAM.gov renewal for federal awards

Say plainly what the reporting burden is. For a small organization,
quarterly narrative and financial reports are real work that needs staff.

## After a decline or a no-go

Ask whether reviewer comments are available; they show how the
application scored. Record the reason on every no-go and decline in the
note, because most calls recur and next year's decision starts there.

## Calendar

`grants due` is the list. If the owner wants calendar entries, draft them
for the owner's approval through the calendar connector Comis offers; the
owner decides what goes on their calendar.

Parts of this file are adapted from the grant-rfp-writer skill of
Anthropic's knowledge-work-plugins (Apache-2.0); changed for this skill.
