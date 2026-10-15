# Getting paid

Most late payers forgot, or are waiting on someone else. Clear invoice
terms and a polite, steady reminder sequence fix most of it. Nothing goes
out until the owner says so.

## Invoice terms

Every invoice carries: the invoice number and date, the owner's and the
client's names and addresses, the contract or SOW it bills, each item with
its amount, the total with its currency code, the due date written as a
date (not just "net 15"), and how to pay. Use the Payment Period from the
contract. Send invoices on the schedule the SOW sets; New York State's law
asks the contract to say when the freelancer submits the list of services
rendered.

A late fee or interest can be charged only if the contract set it in
advance and the law where the owner works allows it, except where a law
adds interest on its own (the UK rule below). The skill computes no late
fee from a contract; it gives the rule and its source.

## Tracking and the reminder sequence

```text
contract invoice add --number 1042 --contract 1 --amount 4000 --issued 2026-10-01
contract invoice list
contract chase 1042 --name "<owner>" --greet "<client contact>" --pay-link "<link>"
contract invoice log 1042 reminder        # after the owner sends it
```

`invoice add` takes the due date from `--due`, `--days`, or the contract's
Payment Period. If no date was agreed and the owner works in a place whose
law sets one (`--place` with `--completed`), it uses that law's default.

| Step | When | Tone | Holds |
| --- | --- | --- | --- |
| Reminder 1 | from 1 day overdue | gentle: assumes an oversight | the invoice facts and how to pay |
| Reminder 2 | 7 days after reminder 1 | neutral: facts only | names a broken promise, if any |
| Reminder 3 | 7 days after reminder 2 | firm: one pay-by date, 7 days out | no warmth, no threats |
| Then | | | the owner decides: a call, a payment plan, a late fee the contract allows, a formal step |

`chase` holds a reminder, and says why, when: the invoice is paid; a
dispute is logged and not resolved; a promise to pay has not yet passed;
the last reminder was under 7 days ago; or the invoice is not yet due.
Log what happens:

```text
contract invoice log 1042 promise --by 2026-11-07
contract invoice log 1042 dispute --note "client says item 2 was not ordered"
contract invoice log 1042 resolved
contract invoice log 1042 paid --on 2026-11-05
```

Each draft names the invoice number, the amount with its currency, the due
date, the days overdue and one way to pay. Bracketed parts (`[your payment
link]`, `[your name]`) must be filled; `chase` reports them and
`contract lint` fails while any is left.

When the client answers "it's paid", log a note and ask the owner to check
the bank. New bank details, an urgent request or a different payer: hold,
quote it to the owner, and have the owner verify by a known phone number.

## Never threaten

A reminder states facts. It never mentions lawyers, courts, collection
agencies, credit reports or the police unless the owner has decided on
that step; `contract lint --kind reminder` fails such a draft without
`--owner-approved`. Never contact the client's other staff, family or
public channels about a debt, and never misstate the amount.

`--cite-law` adds one factual sentence about the law to reminder 2 or 3,
only when the owner asks for it.

## Freelance payment laws in the data

`contract laws --place <NYC|NY|IL|UK>` lists them with sources. As read
at the official sources on 2026-10-15 (the rule file covers 2025 to 2027):

**New York City, Freelance Isn't Free Act** (from 15 May 2017). Contracts
worth USD 800 or more, alone or over 120 days with the same client, must be
in writing, stating both parties' names and mailing addresses, an itemized
list of services, their value, the rate and method of pay, and the payment
date or how it is set. Without a date, payment is due 30 days after the
work is completed. The client may not demand that the freelancer accept
less to be paid on time. Late payment can bring double damages and
attorneys' fees; retaliation is barred. The city's Department of Consumer
and Worker Protection takes complaints (nyc.gov/workers, 311, or
freelancer@dcwp.nyc.gov) and its navigators explain the court process.

**New York State, Freelance Isn't Free Act** (General Business Law article
44-A, from 28 August 2024). The same USD 800 and 120-day threshold and the
same 30-day default; the contract must also state the date by which the
freelancer submits a list of services rendered, and the hiring party keeps
it six years. Remedies include double damages for late payment, USD 250
for a missing written contract, and damages equal to the contract's value
for retaliation; the Attorney General takes complaints. Exclusions include
sales representatives, attorneys, licensed medical professionals and
construction contractors.

**Illinois, Freelance Worker Protection Act** (820 ILCS 193, for contracts
taking effect after 1 July 2024). Work worth USD 500 or more over 120 days
needs a written contract with names and contact information, itemized
products or services, the rate and method of pay, the date pay is due and
the dates of service. Without a due date, payment is due within 30 days of
completing the services. Retaliation is barred; the Illinois Department of
Labor takes complaints (dol.freelance@illinois.gov, 312-793-1819).

**United Kingdom, business to business.** Without an agreed date, a
payment is late 30 days after the later of the client receiving the
invoice and the work being delivered; agreed terms are usually at most 60
days. Unless the contract sets another rate, statutory interest runs at 8%
a year over the Bank of England reference rate (its official rate on the
30 June or 31 December just before interest starts to run), plus a fixed
recovery sum once per invoice: GBP 40 for a debt under GBP 1,000, GBP 70
under GBP 10,000, and GBP 100 for GBP 10,000 or more.
`contract chase --b2b --base-rate <rate>` computes both. Consumers are not
covered.

**Everywhere else.** The skill holds no data. In the European Union,
Directive 2011/7/EU sets late-payment minimums that each member state's own
law carries out; other US states and cities may have freelance laws of
their own. Say the skill has no figures for them, and point the owner to
the official source or a local adviser.

These laws mostly bind the hiring party. A freelancer is not breaking them
by sending a contract that lacks a required item, but filling every item
protects the freelancer's claim. Whether a law covers a given owner
depends on the facts (where the work is done, who the client is, the
amount); say "may apply", never "applies".

## Credit

The three-step sequence, the tones, the seven-day spacing and the holds
follow the `small-business` skill in this repository, whose tones and
subject shapes adapt Anthropic's `invoice-chase` skill (Apache-2.0). The
wording here and in the command is this skill's own.
