# Deals, deliverables and getting paid

Brands and agencies often pay 60 to 90 days after the invoice, and many
creators are paid late. A clean record of what was agreed, what was
delivered and what was invoiced is what turns a late payment into a short,
polite chase instead of a lost fee.

## Stages

`inquiry` (a lead), `negotiating`, `contracted`, `producing`, `posted`,
`invoiced`, `paid`, then `closed` or `lost`. `creator invoice add` moves a
deal to `invoiced`, and `creator invoice paid` moves it to `paid` once every
invoice on it is paid. Change other stages with `creator deal set <id>
--stage <stage>`.

## Recording a deal

```text
creator deal add --brand "<brand>" [--agency "<agency>"] --rate <fee>
  --terms <net days> --usage-months <n> --usage-scope "organic only"
  --whitelisting-months <n> --exclusivity "<category>" --exclusivity-days <n>
  --revisions <rounds> --kill-fee "<as written>" --late-fee "<as written>"
  --signed <date> --stage contracted
```

Take every term from the signed contract or the written agreement, never
from memory. When the agency pays, record `--agency`: reminders go to the
payer, and `chase` notes when an agency may be waiting on the brand.

`creator deal show <id>` adds the dates that follow from the terms: usage
rights end (first posting date plus the usage months), paid amplification
ends, and exclusivity ends (from `--signed`, or the first posting date if
no signing date is recorded). Check the contract for its own start date.

## Deliverables

```text
creator deliverable add <deal> --what "60-second integration" --platform youtube
  --draft-due <date> --post-by <date> --rounds 2 --live-days 365
creator deliverable log <id> draft-sent|feedback|approved|posted|stats|note
```

- Log each round of brand feedback as `feedback`. When the count passes the
  rounds in the deal, the command says so; extra rounds are the owner's to
  price or decline.
- Log `posted --url <link>` on the day it goes live. The command gives the
  keep-live date and the usage end date, and reminds you to invoice.
- Log `stats --views <n>` at the points the owner reports results (for
  example a week and a month after posting). The numbers are proof of
  performance for the brand and data for the rate card (`creator rates
  --from-log`).

## Invoicing

Send the invoice when the contract allows, usually on posting. An invoice
holds: an invoice number, the date, the payer's legal name and any purchase
order (PO) number, each deliverable with its link and posting date, the
amount and currency, the payment terms and the due date, how to pay, and the
late-fee term if the contract has one. Agencies often need the creator set
up as a vendor first; ask early what forms they need. A W-9 or bank form
goes through the payer's own secure channel, sent by the owner, never pasted
into a draft.

```text
creator invoice add <deal> --number 1042 --amount 3000 --sent <date> --terms 60
```

Net 30, 60 or 90 means calendar days after the invoice date unless the
contract names another trigger (such as the posting date or the end of the
month). The command counts calendar days from `--sent` and does not move a
due date off a weekend; use `--due <date>` when the contract sets the date
another way.

## The reminder ladder

`creator chase` lists every payer with an overdue balance, one row per
payer, and holds back the ones that should not get a reminder today:

- **Disputed:** a `dispute` logged and no `resolved` after it. Settle the
  question first.
- **Promised:** a `promise --by <date>` that has not passed. A broken promise
  shows as a flag on the next reminder.
- **Too soon:** a reminder logged less than 7 days ago.

The step counts the reminders logged since the invoice fell due. A payer
that has paid late at least twice before starts at the neutral tone.

| Step | When | Tone | Holds |
| --- | --- | --- | --- |
| 1 | from 1 day overdue | gentle | the invoice facts, how to pay, a request for the expected payment date |
| 2 | 7 days after step 1 | neutral | follows up the first note; asks who handles payment and whether a PO or form is missing; for an agency, asks whether the brand has paid it |
| 3 | 7 days after step 2 | firm | one pay-by date (the command suggests five business days out); copies the finance contact; names a late fee only if the contract has one |
| then | | owner | the owner decides: a call, the brand's own contact, the platform's dispute route, small claims |

Every reminder lists each overdue invoice (number, amount with currency,
due date, days overdue) and the total, with one way to pay. Run `creator
lint <draft> --kind reminder --deal <id>`: it fails a draft that names a
lawyer, court, collections or a credit report unless the owner has decided
that step (`--owner-approved`), and lists any number the deal record does
not back.

A gentle first reminder:

```text
Subject: Invoice 1042: checking on payment

Hi <name>,

A quick note that invoice 1042 for USD 3,000.00, for the <brand> integration
that went live on <posting date>, was due on 1 October. I haven't seen the
payment yet. Could you let me know when it is scheduled?

Payment details are on the invoice. Thanks for your help.

<owner's sign-off>
```

A firm third reminder:

```text
Subject: Invoice 1042 is 28 days past due: please pay by 6 November

Hi <name>,

Invoice 1042 for USD 3,000.00 was due on 1 October and is now 28 days past
due. Please arrange payment by 6 November. I have copied <finance contact>.

If something is holding it up, tell me what you need and I will send it
today.

<owner's sign-off>
```

When the owner says a reminder went, log it: `creator invoice log 1042
reminder --note "step 2, to finance"`.

## When the payer answers

- **"It's been paid."** Ask the owner to check the bank; log a note and wait.
- **"There's a problem with the invoice."** Log `dispute`, bring it to the
  owner, and log `resolved` once settled.
- **"We'll pay on the 15th."** Log `promise --by <date>`.
- **"We pay when the brand pays us."** Check the contract
  (`creator contract`). If it has no pay-when-paid clause, the owner may
  point that out; if it has one, ask when the brand is due to pay.
- **New bank details, a different payer, or an urgent request to change
  how money moves:** hold everything, quote it to the owner, and have them
  confirm by a phone number they already know.

## Recording payments

`creator invoice paid <number> [--amount <part>] --on <date> --via <how>`
records the payment and the income for the tax ledger. A part payment leaves
the rest open. Income that did not come through an invoice (platform
payouts, affiliate commissions, memberships, royalties) goes in with
`creator income add`.

## Never

- Threaten a step the owner has not decided, or say a lawyer or collector is
  writing when none is.
- Post about a debt in public, or contact anyone but the payer's own staff.
- Remind a payer from memory; use the record.

## Sources

The reminder spacing (seven days), the three-step ladder and the dispute,
promise and too-soon holds follow the `small-business` skill in this
repository. The one-reminder-per-payer rule and the list of what each
reminder holds come, through that skill, from Anthropic's `invoice-chase`
skill (https://github.com/anthropics/knowledge-work-plugins, commit
e6b505348c39, `small-business/skills/invoice-chase/`, Apache-2.0); they were
rewritten for creators and brand deals. The stages, invoice contents, agency
notes, tone rules for repeat late payers and the payer answers are this
skill's own.
