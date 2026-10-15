# In-home sales and written estimates

## The FTC Cooling-Off Rule (16 CFR 429)

Read at the source on 2026-10-15 (`trades rules --topic cooling-off`).

**What it covers.** A consumer sale the seller solicits in person and the
buyer agrees to away from the seller's place of business: $25 or more at
the buyer's home, $130 or more elsewhere, counting interest and service
charges (429.0(a), (e)).

**What it leaves out**, among others:

- a visit the buyer asked for to repair or maintain their property. But if
  during that visit the seller sells goods or services beyond the
  replacement parts the repair needs, that additional sale is covered
  (429.0(a)(5));
- a bona fide emergency the buyer started, where the buyer gives a
  separate, dated, signed statement in their own handwriting describing the
  emergency and waiving the right to cancel (429.0(a)(3));
- a sale made entirely by phone or mail with no other contact before the
  work (429.0(a)(4)).

**The right to cancel.** The buyer may cancel until midnight of the third
business day after the sale. A business day is any calendar day except
Sunday and federal holidays, so Saturdays count (429.0(f), 429.1(a)). The
seller must give a receipt or contract with the cancellation statement near
the signature, two copies of the notice of cancellation with the cancel-by
date filled in, and tell the buyer orally. After a valid cancellation the
seller refunds within 10 business days (429.1).

**The command.**

```sh
trades cooling-off --date 2026-10-09 --amount 6500 --place home
trades cooling-off --date 2026-10-09 --amount 400 --place home --requested-repair
trades cooling-off --date 2026-10-09 --amount 9000 --place home --requested-repair --beyond-repair
```

It says whether the sale looks covered and why, and the cancel-by date. It
skips both a federal holiday and its observed day, which can only make the
date later, the safer side for the seller.

**When to run it.** When a repair visit turns into a replacement sale, a
whole new system, an add-on plan or a second job; and for any sale signed
at the kitchen table. Tell the owner the cancel-by date and that starting
work before it risks doing work the buyer then cancels. State law can give
buyers more (429.2); a state attorney answers that.

## Written estimates

Some states require a written estimate before work. The only state rule
verified at an official source for this skill:

- **California, appliance and electronics repair.** A service dealer who
  repairs major home appliances or household electronic sets must give a
  written estimate of parts and labor before any repair, may not charge more
  without the customer's prior consent, must disclose any diagnostic fee in
  writing before the work, and must state installation charges in writing
  first (Cal. Bus. & Prof. Code 9844, 9844.1, 9844.5). The chapter does not
  cover commercial equipment, nor licensed C-10 or C-7 contractors acting
  within their license (9802).

For other states and trades (home improvement contracts, contractor
licensing rules), the skill has no verified rule. Say so and point the
owner to the state contractor licensing board.

Good practice everywhere: put the scope, the price, what is excluded and
how changes are approved in writing before work starts, and get the
customer's approval for any change in writing.
