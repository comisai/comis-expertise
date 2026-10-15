# Writing a statement of work

A statement of work (SOW) says what the owner will do, what the client
gets, how the client checks it, when, and what it costs. Most freelance
disputes start in a vague SOW, so this is where care pays.

## Gather first

Ask the owner, and never invent any of these:

1. The client's legal name and address, and who signs.
2. What the client asked for, in the client's words (the brief, email or
   call notes).
3. Each thing the client receives: files, pages, reports, sessions.
4. For each, how the client can tell it is done.
5. Dates: start, each delivery, the end.
6. The price and how it is structured: fixed, by milestone, hourly, daily
   or a monthly retainer. The currency.
7. When the owner invoices and how fast the client must pay.
8. What the client must provide, and by when.
9. What is not included.
10. How many rounds of revisions the price covers.

## The parts

**Services.** An itemized list of what the owner does. New York and
Illinois freelance laws ask for an itemized list of services.

**Deliverables.** One row per thing the client receives, each with an
acceptance criterion and a due date. `contract check` refuses a row
without either.

**Acceptance criteria** name something the client can check without
opinion:

| Weak | Checkable |
| --- | --- |
| "to the client's satisfaction" | "five page layouts, desktop and mobile, as listed in the brief" |
| "a good logo" | "logo in SVG and PNG, colour and one-colour versions" |
| "working website" | "the 12 items on the attached launch checklist pass" |
| "final report" | "report of 15 to 20 pages covering the four questions in the brief" |

The Professional Services Agreement adds a clock: the client has a
Rejection Period to reject in writing with reasons, or the deliverable is
accepted; the owner then has a Resubmission Period to fix it. The owner
picks both periods, for example ten business days each.

**Payment schedule.** For fixed prices, tie each payment to a trigger the
owner controls or can see: signature, acceptance of a deliverable, a date.
A deposit on signature protects the owner's time. The parts must add up to the total fee; `contract check` tests it.
For hourly or daily work, say how often the owner invoices and whether
there is a ceiling without a Change Order.

**Payment Period.** Days from the client's receipt of each invoice. The
skill's checks flag anything over 30 days by default (`--max-payment-days`
changes that). New York State's law also asks the contract to say when the
freelancer submits the list of services rendered (the invoice); fill
`sow.services_list_due`.

**Revisions.** How many rounds per deliverable, and the price of more.

**Not included.** A plain list: copywriting, hosting, stock photo
licenses, translations, training, support after launch. This list does
more to prevent scope creep than any clause.

**Assumptions.** What the price depends on: the client sends content by a
date, one point of contact, feedback within five business days.

**Customer Obligations.** What the client must do, with dates. Under the
Standard Terms the owner is not responsible for delays the client's lack of
cooperation causes (1.2).

**Changes.** Under the Standard Terms a Change Order binds only when both
sides agree in writing (1.3). Before starting changed work, the owner
writes down the change, its price and its effect on dates, and gets a yes
in writing.

## Checks

`contract check answers.json` runs every check before anything is written:

- every deliverable has a name, an acceptance criterion and a real date;
- dates fall inside the SOW Term and are not in the past;
- the payment schedule adds up to the fee;
- warnings: opinion-based acceptance words, a Payment Period over the
  owner's limit, ownership before payment, no revision limit, no
  exclusions, no payment method, and what a freelance law in the owner's
  place (`--place`) asks the contract to state.

`contract check sow.md` checks a statement of work someone already wrote:
it finds the deliverables table (columns for the deliverable, its
acceptance criteria and its due date) and checks each row, then looks for
a change process, exclusions, payment terms and acceptance. It cannot read
tables inside a .docx; give the Markdown or the answers.

## Credit

The split of fixed standard terms from per-project schedules, the
out-of-scope and assumptions sections, and milestone triggers follow
zkrige/freelancer_contract (MIT). The rules that acceptance must be
defined and that a fixed price needs a change process follow
alirezarezvani's contract-and-proposal-writer (MIT). Wording here is this
skill's own. See `sources.md`.
