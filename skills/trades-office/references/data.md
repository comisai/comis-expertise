# Finding the data

The command reads exports the owner already has. It finds columns by common
names and reports which header it used for each field (the `columns` block
in `trades estimates`). When a header is unusual, name it:
`--map customer="Client Full Name"`. When dates such as 03/04/2026 could be
read two ways, the command stops and asks for `--dates mdy` or `--dates dmy`.

Ask for files, not summaries. A summary drops the dates and amounts the
follow-up depends on.

## What to ask for

| Job | Export | Fields the command uses |
| --- | --- | --- |
| Estimate follow-up | open quotes or estimates, all statuses | number, customer, phone, email, status, total, sent or created date, approved date, job or scheduled column |
| Lead triage | last night's call log, voicemail transcripts, form leads, texts | date and time, name, phone, email, message or transcript, status |
| Renewals | maintenance agreements or memberships | agreement, plan, customer, phone, email, end date (or start date and term), price, last visit, status, auto-renew |
| Review requests | completed jobs for the last two weeks | job, customer, phone, email, completed date, status, technician |
| Price changes | the supplier's old and new price lists, and the owner's price book | part number, description, cost; for the book also the sell price |
| Warranty | install jobs | customer, brand, model, serial, install date, state |

Where each system keeps these, in general terms (menus change; ask the owner
to look rather than guess):

- **Jobber.** Quotes, clients, jobs and invoices can be exported from their
  lists. Jobber's own assistant connector lists approved quotes never
  scheduled and completed jobs never invoiced; if the owner has connected it
  in Comis, read those lists from it.
- **Housecall Pro.** Estimates, customers and jobs lists. API access is on
  its top plan only, so most small shops will export.
- **ServiceTitan.** Estimate and membership reports; statuses are usually
  Open, Sold and Dismissed.
- **Workiz, ServiceM8, FieldEdge.** Their job and quote lists export to CSV.
- **Spreadsheets.** Any sheet with a header row works. Save as CSV if the
  workbench cannot open the `.xlsx`.
- **Call tracking and receptionists** (CallRail, RingCentral, an AI
  receptionist add-on). Export the call log with transcripts or summaries.
  A plain text file of messages also works: put a line of three dashes
  (`---`) between messages, and optional `From:`, `Name:`, `Phone:` and
  `Date:` lines at the top of each.

## Statuses

`trades estimates` treats these as open: open, sent, awaiting response,
pending, viewed, changes requested, expired, and any status it does not
know. Approved, accepted, sold, converted and booked are won; declined,
rejected, lost, dismissed, archived, cancelled and closed are lost; draft is
skipped. When an estimate has several options on several rows, the value at
stake counts the largest, because the customer buys one.

## Consent records

Consent is per customer, recorded by the owner, never assumed:

```sh
trades consent set "user_a" --phone 312-555-0101 --text express \
  --source "web estimate form, texting box ticked, 2026-10-12"
trades consent set "user_a" --text written --source "signed agreement 2026-10-01"
trades consent stop 312-555-0101 --words "STOP"
```

`express` means the customer gave the number and agreed to texts about their
job. `written` means a signed agreement to receive marketing texts at that
number. Record where it came from, so the owner can show it later. See
`messaging-rules.md`.

## Personal data

Customer names, phone numbers and addresses are the owner's data. Keep them
in the owner's files and this skill's store. Never paste them into a web
search, a public reply or another task. License and policy numbers: the last
four digits are enough for the tracker. Never store card or bank numbers.

## How the command runs and what it stores

The command is `scripts/trades` in this skill's folder, the folder that holds
this file. Run it by that full path. It prints compact TOON with a `help`
footer naming likely next commands; add `--json` for JSON. Its rules ship in
`references/data/`, checked on 2026-10-15; it refuses dates those files do
not cover. It keeps settings, consent, follow-ups, units and deadlines in
`${XDG_STATE_HOME:-$HOME/.local/state}/comis-trades-office/trades-office.db`.
Only `trades recalls` reads the network: one GET of CPSC's public recall
service through the Gate.

Table commands read CSV, TSV or `.xlsx`, find columns by common names,
take `--map field=Header` for others, and `--dates dmy|mdy` for dates such
as 03/04/2026.
