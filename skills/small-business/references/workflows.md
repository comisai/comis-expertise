# Workflows

The step-by-step workflows of the small-business skill. `SKILL.md` keeps the rules
and a one-line summary of each.

## Workflow

1. **Getting paid.** Ask for the invoice list or aged receivables export,
   and a payments export from each processor. Run `biz aging <invoices>
   --payments <payments>`. It buckets what is owed, classes each customer
   from a year of payments, holds anyone who paid in the last 14 days, and
   names today's reminder and tone. Draft one reminder per customer with
   `references/getting-paid.md`. Show the table first, then each draft.
   When the owner says one went, run `biz log <customer> reminder`; record
   promises (`promise --by <date>`) and disputes the same way.
2. **Answering customers.** Read the inbox through the `gmail`, `microsoft`
   or `intercom` skill where connected, or take a help-desk export. Run
   `biz triage <tickets>` for duplicates and keyword hints, read every
   ticket, and decide category and priority yourself. Draft replies from the
   written policy with `references/customer-support.md`. Bring safety, legal,
   fraud and chargeback tickets to the owner at once.
3. **Reviews.** Take each platform's export or a pasted table and run
   `biz reviews <file>`. Report each platform's rating separately, the trend,
   the themes with verbatim quotes, and the unanswered reviews oldest first.
   Draft a reply to each with `references/reviews.md` and present it beside
   the review it answers.
4. **Being found.** Run `biz seo <https-address>` on the home page and each
   service or location page. Go through the business profile and listings
   with the owner, who opens them; you never sign in. Give field-level edits
   (current value, proposed value, why) using `references/local-seo.md`.
5. **Every week.** Offer the routine in `references/weekly-routine.md`. If
   the owner wants it weekly, ask the chief of staff to schedule it.
