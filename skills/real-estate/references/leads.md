# Leads: getting them in, the cadence, the replies

## Why the first reply comes first

An industry mystery-shopping audit by Pied Piper (June to July 2026, 2,198
inquiries to 21 large brokerage brands) found that 68% of web inquiries got
no response within 24 hours and only 10% got contact within an hour; by
phone, 73% got no follow-up within 24 hours (reported by Real Estate News on
2026-10-06; see `sources.md`). Buyers contact several agents and often go
with the first good answer. Speed here comes from drafting at once; the
owner still approves every message.

## Getting leads in

`realty leads import <file> [<file> ...]` reads:

- **CRM exports** as CSV, TSV or XLSX: Follow Up Boss people exports,
  BoldTrail/kvCORE lead exports, Lofty, or any spreadsheet. Columns are
  matched by name, ignoring case and punctuation: name or first and last
  name, email (`Email 1`), phone (`Phone 1`, `Mobile`), source, stage or
  status, created or date added, last activity, property address, message
  or notes, lead type, state, and opt-out columns (`Do Not Text`,
  `Unsubscribed`, `Do Not Call`). For any other header, name it:
  `--map inquired="Registration Timestamp"`. The fields are name, first,
  last, email, phone, source, stage, inquired, last_contact, property,
  message, kind, state, text_opt_out, call_opt_out and email_opt_out.
- **Inquiry emails** forwarded from Zillow, Realtor.com, a brokerage site or
  a contact form, saved as `.eml` or pasted into a `.txt` file. The command
  reads labeled lines (`Name:`, `Email:`, `Phone:`, `Property:`,
  `Message:`), skips portal and no-reply addresses, and takes the email's
  date as the inquiry time. Portal formats vary and change, so check the
  result with `realty lead show <lead>` and fix it with `realty lead set`.

Numeric dates such as 03/04/2026 are read month first unless the file shows
otherwise; if a file is ambiguous the command says so, and `--dates dmy`
settles it.

A second import merges by email, then by phone: empty fields fill in, the
earliest inquiry date wins, and the latest contact date wins. Stages that
say closed, past client or sold close the lead; trash, lost, dead or
archived mark it lost. Opt-out columns become recorded opt-outs. Consent to
text is never taken from an export; record it per lead (`texting.md`).

## The cadence

The default plan, counted from the inquiry: a first reply the same day,
then follow-ups on days 1, 3, 7, 14 and 30, then one every 30 days until
the lead closes or is lost. It is a working habit, not a rule; change it
with `realty setup --cadence 0,1,2,5,10,30`. A follow-up is never due the
same day as the last contact. A reply from the lead puts it at the top of
`realty today` until the owner answers.

Record what happens:

```
realty log <lead> contacted --channel email|text|call|in-person
realty log <lead> replied
realty log <lead> tour --on <date>        # a planned tour
realty log <lead> agreement --on <date> --expires <date>
realty log <lead> closed|lost|reopened
```

## Writing the first reply

- Answer the question the lead asked: is it available, can we see it, what
  is the price, from facts the owner has. Never invent a tax figure, an HOA
  fee, a school assignment or a condition detail; ask the owner.
- Offer one next step: a call, or showing times the owner gave you. When
  the step is a tour, mention the buyer agreement in the owner's words, for
  example: "Before we tour, we sign a short agreement that sets out what I
  do for you and how I am paid."
- Keep it short: a text under 320 characters, an email under 120 words.
- Sign with the owner's name and brokerage as the broker's rules require.
- Describe homes, never people or neighborhoods' residents
  (`fair-housing.md`).

A first reply by email, in plain words:

> Hi Dana, yes, 44 Elm St is still available. I can show it Saturday at 11
> or 2. Which works? Before we tour I'll send a short buyer agreement that
> covers what I do for you and how I'm paid. User A, Example Realty

## Follow-ups

Each follow-up brings something new: a similar listing, a price change, an
answer to an earlier question, a market fact from `realty market`. Do not
write "just checking in" or "touching base"; `realty lint` warns on them.
After the last step of the cadence, send one short note that leaves the
door open, then move the lead to monthly market notes. Marketing texts need
written consent; email them instead when only express consent is on file.

## Before handing over

Run `realty lint <draft> --kind email` or `--kind text --lead <lead>`.
Errors block: unfilled placeholders, fair-housing flags, bank details,
identifiers, and for texts no consent, an opt-out or quiet hours. Fix every
error; read the warnings.
