# The weekly half hour

A short, fixed routine keeps small problems small. Offer it to the owner
once they have run each job a first time. If they want it every week, ask
the chief of staff to schedule it, on the day they choose.

## Each week

1. **Money (10 minutes).** Ask for this week's invoice and payments exports.
   Run `biz aging <invoices> --payments <payments>`. Draft the reminders that
   are due; log the ones the owner sends. Name anything that moved into
   `61-90` or `90+` this week, and any promise that was not kept.
2. **Customers (10 minutes).** Run `biz triage` on the open messages. Answer
   every P1 and P2 first. Bring patterns to the owner: three customers with
   the same problem is one fault to fix.
3. **Reviews (5 minutes).** Run `biz reviews <file> --days 7` on new reviews.
   Draft a reply to each; negative ones first.
4. **The one thing (2 minutes).** Close with the single action that matters
   most this week and why: the amount, the deadline or the person waiting.
   "Example Bistro owes USD 467.00, 92 days late, and nothing has gone out
   since the second reminder. Call them before Friday."

## Each month

- Run `biz reviews <file> --days 90` for the themes, and compare with last
  month's.
- Check the business profile with the owner: hours (holidays coming up?),
  phone, photos, unanswered reviews.
- Run `biz seo` on the home page and the main service page.

## Each quarter

- Check name, address and phone across the website, the business profile
  and the main directories.
- Read the refund and returns policy with the owner against the past
  quarter's tickets: what keeps coming up that the policy does not answer?
- Refresh `voice.md` with a few recent emails if drafts needed many edits.

## The report

One page, in this order: money owed and what went out, customers waiting,
review picture and replies drafted, the one thing. Missing sources are named
once, in a short line at the end. Every number carries its comparison with
last week where there is one.

## Sources

The single closing action and the one-page brief with missing sources named
once are adapted from Anthropic's `monday-brief` skill
(`small-business/skills/monday-brief/SKILL.md`), knowledge-work-plugins
commit e6b5053, Apache-2.0. Changed: rebuilt around this skill's four jobs
and the `biz` command.
