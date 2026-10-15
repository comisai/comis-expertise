# Getting paid

The aim is money in without losing the customer. Most late payers forgot or
are waiting on someone else; a clear, polite reminder at the right moment
fixes most of it. Nothing goes out until the owner says so.

## The run

1. Ask for the invoice list or aged receivables export, with paid dates if
   the tool can include them, and a payments export from each processor for
   the last 30 days.
2. Run `biz aging <invoices> --payments <payments>`.
3. Read `skipped` and `notes` first. Tell the owner about rows left out and
   payments the files cannot show (cheques, bank transfers not yet booked).
4. Where the `gmail` or `microsoft` skill is connected, read the latest
   thread with each customer due a reminder. A reply saying "paid yesterday"
   or "this is wrong" changes the plan: log it and hold.
5. Show the owner the customer table, then one draft per customer. Wait for
   "send these" or a yes per draft. The owner sends.
6. Log what went: `biz log <customer> reminder --note "<what was sent>"`.

## How `biz aging` decides

**Buckets.** Days past the due date as of today: `current` (not yet due),
`1-30`, `31-60`, `61-90` and `90+`.

**Payer class,** from invoices paid in the last 365 days, where "on time"
means paid on or before the due date:

| Class | Rule | Tone |
| --- | --- | --- |
| `good-payer` | late on 25% or fewer of paid invoices | gentle |
| `occasionally-late` | late on more than 25% and up to 50%, or fewer than 3 paid invoices on record | neutral |
| `repeat-late` | late on more than 50% | firm |

**Holds.** No reminder today, with the reason shown:

- **Possibly paid.** A payment from the customer in the last 14 days, in the
  invoice file or the payments file. Match is by email where both sides have
  one. A payment matched by name only keeps the customer in the queue,
  flagged `name match only; verify`, because two customers can share a name.
- **Internal or test.** A name with "test", "internal" or "demo", or an
  email at the owner's own domain.
- **Disputed.** A `dispute` logged and not yet `resolved`. Settle the
  question first; a reminder on a disputed invoice reads as not listening.
- **Promised.** A `promise` whose date has not passed. A broken promise
  shows as a flag.
- **Too soon.** A reminder logged less than 7 days ago.

**Tone and sequence.** The tone starts at the payer class and rises with
each reminder logged since the oldest overdue invoice fell due:

| Step | When | Tone at least | Adds |
| --- | --- | --- | --- |
| Reminder 1 | from 1 day overdue | the class tone | the invoice facts and how to pay |
| Reminder 2 | 7 days later, no payment | neutral | "following up on" the first |
| Reminder 3 | 7 days later | firm | one pay-by date |
| Then | | | the owner calls. Any further step is the owner's decision |

The class rules and tones come from Anthropic's `invoice-chase` skill; the
seven-day spacing and three-step sequence are this skill's defaults, and the
owner may change them by telling you.

## Writing a reminder

- **One per customer.** List every overdue invoice (number, amount, due
  date), then the combined total. Use the customer's class, not the oldest
  invoice's.
- **Every reminder holds:** the invoice numbers, the amount with its currency
  code, the original due date, the days overdue, and how to pay.
- **One call to action.** One payment link or one set of instructions.
- **Gentle:** one sentence that assumes an oversight, such as "I know things
  get busy". **Neutral:** facts only. **Firm:** one sentence with a pay-by
  date. No warmth, no accusation, no capitals.
- Check it with `biz lint <file> --kind reminder`.

Subject lines:

- Gentle: `Reminder: invoice 1042 for USD 1,200.00`
- Neutral: `Following up: invoice 1042, USD 1,200.00 past due`
- Firm: `Past due: invoice 1042, USD 1,200.00 (47 days overdue)`

A gentle first reminder:

```text
Subject: Reminder: invoice 1042 for USD 1,200.00

Hi Sam,

A quick note that invoice 1042 for USD 1,200.00 was due on 9 April and I
have not seen the payment yet. I know things get busy, so if it is already
on its way, please ignore this. If not, you can pay here: <payment link>.

Let me know if anything on the invoice looks wrong.

<owner's sign-off>
```

A firm third reminder:

```text
Subject: Past due: invoice 1038, USD 450.00 (47 days overdue)

Hi Tom,

Invoice 1038 for USD 450.00 is now 47 days past due. It was due on 11 March.

Please pay by 2 May. You can pay here: <payment link>.

If there is a question about this invoice, reply and I will sort it out.

<owner's sign-off>
```

The angle-bracket parts are filled from the owner's data before lint;
lint fails while any placeholder is left.

## Late fees and interest

Charge only what the invoice terms or the contract stated in advance, and
only what the law where the business trades allows. `biz` computes no late
fee or interest. When the owner asks for an amount, give the rule and its
source, and leave the calculation to the owner or their accountant.

**United Kingdom, business to business.** Under the Late Payment of
Commercial Debts (Interest) Act 1998, unless the contract sets another rate:

- statutory interest is 8% plus the Bank of England base rate;
- a fixed sum for recovery costs, charged once per invoice: GBP 40 for a debt
  under GBP 1,000, GBP 70 for GBP 1,000 to 9,999.99, GBP 100 for GBP 10,000
  or more;
- with no agreed date, payment is late 30 days after the customer gets the
  invoice or the goods or service, whichever is later; agreed terms are
  usually at most 60 days between businesses.

Source: GOV.UK, "Late commercial payments: charging interest and debt
recovery", https://www.gov.uk/late-commercial-payments-interest-debt-recovery,
read 2026-10-15. The base rate changes; look it up on the day.

**European Union, business to business.** Directive 2011/7/EU sets minimums
that each member state's own law carries out: statutory interest of at least
the European Central Bank's main refinancing rate (or the national central
bank's rate outside the euro) plus 8 percentage points; at least EUR 40 for
recovery costs; and, when the contract sets no date, interest due 30 days
after the debtor receives the invoice. Source: Directive 2011/7/EU, articles
2, 3 and 6, https://www.legislation.gov.uk/eudr/2011/7/contents, read
2026-10-15. Check the member state's own rate and rules.

**Everywhere else, and consumers.** Rules on late fees and interest differ
by country and, in the United States, by state, and consumer debts carry
extra protections. The skill holds no data for them: say so, and suggest
the owner check their own terms and ask a local adviser.

## What never to threaten or do

United States federal law on collecting consumer debts lists conduct that is
false or misleading. It binds third-party collectors, and a business
collecting its own debts under another name that suggests a third party
(15 U.S.C. 1692a(6)). Some state laws reach a business collecting its own
consumer debts; California's Rosenthal Act (Cal. Civ. Code 1788.2(c)) is one.
Use the federal list as the floor for every reminder, anywhere:

- never threaten arrest or prison (15 U.S.C. 1692e(4));
- never threaten a step that cannot legally be taken or that the owner does
  not intend to take (1692e(5)); "we will pass this to a collection agency"
  only when the owner has decided to;
- never misstate the amount or legal status of the debt (1692e(2)(A));
- never threaten to share credit information known to be false (1692e(8));
- never pretend a lawyer or collection agency is writing.

Source: 15 U.S.C. 1692a and 1692e, https://www.law.cornell.edu/uscode/text/15/1692e,
read 2026-10-15.

Also never: contact the customer's employer, family or neighbours about the
debt; post about it in public; or call at night. `biz lint` fails a draft
that mentions lawyers, courts, collection agencies, credit reports or the
police unless the owner has decided that step and you pass `--owner-approved`.

## When the customer answers

- **"It's paid."** Log a note, hold, and ask the owner to check the bank.
- **"This is wrong."** Log `dispute`. Bring the question to the owner; the
  reminder waits until `resolved`.
- **"I'll pay on Friday."** Log `promise --by <date>`. If the date passes,
  the next reminder names the promise plainly.
- **"Can I pay in parts?"** The owner decides. Draft a confirmation with each
  date and amount once they agree.
- **New bank details, an urgent request, a different payer.** Hold, quote
  it, and tell the owner to verify by a known phone number.

## Failure modes

- A customer paid by cheque or bank transfer and the files do not show it.
  Say which payments the files cover before anything goes out.
- The same invoice in two systems (the invoicing tool and a processor).
  Match on the invoice number first, then amount and due date. When unsure,
  send one reminder, not two.
- A truncated export: totals describe the file, not the books.
- A reminder to a customer who is not in the export. Never remind from
  memory alone.

## Sources

Payer classes, tones, subject-line shapes, the body checklist, the
consolidation rule, the 14-day recent-payment hold, name-only matching and
the failure modes are adapted from Anthropic's `invoice-chase` skill
(`small-business/skills/invoice-chase/`), knowledge-work-plugins commit
e6b5053, Apache-2.0. Changed: connectors replaced by exports and Comis mail
skills, a reminder sequence and a record of promises and disputes added,
examples rewritten.
