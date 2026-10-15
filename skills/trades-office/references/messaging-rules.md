# Messaging rules

`trades presend` applies these before any customer text or email reaches
the owner. `trades rules --topic texting` (or `calls`, `email`) prints the
rules in force with their citations. The cited text governs; these are
plain-English summaries for the owner's review, not legal advice.

## Texts and calls (US, TCPA)

- **Calling hours.** No telephone solicitation before 8 a.m. or after 9 p.m.
  at the called party's location (47 CFR 64.1200(c)(1)). The federal rule
  reaches solicitations; the skill holds every outbound text outside the
  window anyway, except a short reply to a customer who just wrote and a
  safety reply in an emergency. The owner may narrow the window with
  `trades setup --quiet 09:00-20:00`, never widen it.
- **Customer's time zone.** The hour is the customer's. Record it with
  `trades consent set <customer> --tz America/Denver` when it differs from
  the business's.
- **AI voices are artificial voices.** The FCC confirmed in February 2024
  that the TCPA's limits on artificial or prerecorded voices cover AI
  technologies that generate human voices (FCC 24-17). Such calls need prior
  express consent, and written consent for telemarketing. This skill never
  places calls and never writes scripts for a voice tool.
- **Marketing needs written consent.** Advertising or telemarketing calls
  and texts sent with an autodialer or an artificial voice need the
  person's prior express written consent: a signed agreement naming the
  number, saying that signing is not a condition of purchase (47 CFR
  64.1200(a)(2), (f)(9)). The skill treats campaigns, tune-up promotions and
  review requests as marketing and texts them only to customers with
  written consent recorded. Follow-ups, renewal notices and visit reminders
  need consent of any kind on file. A reply to a customer who wrote first
  needs none beyond their own message.
- **Opt-outs.** A customer may revoke consent by any reasonable means.
  "Stop", "quit", "end", "revoke", "opt out", "cancel" and "unsubscribe"
  count per se, and other words count if a reasonable person would read
  them that way. The law allows up to ten business days to honor it (47 CFR
  64.1200(a)(10), in force since 11 April 2025); the skill stops at once.
  One plain confirmation text is allowed, with no marketing (64.1200(a)(12)).
- **Florida.** Florida's Telemarketing Act bars commercial telephone
  sellers from solicitation calls before 8 a.m. or after 8 p.m. in the
  called person's time zone, and from more than three such calls in 24
  hours on the same subject (Fla. Stat. 501.616(6)). Whether a shop is a
  "commercial telephone seller" turns on the Act's definitions; the skill
  ends marketing texts to Florida customers at 8 p.m. as the safer choice.
  Record a customer's state with `trades consent set --state FL`.

Other states have their own telemarketing and texting laws that this skill
has not verified. When the shop texts customers in another state at volume,
the owner should ask an attorney there.

Business texting from a local number at volume usually also needs carrier
registration (10DLC) through the texting provider. That is the provider's
process; the skill does not do it.

## Email (US, CAN-SPAM)

An email whose primary purpose is advertising must offer a working opt-out,
honor it within 10 business days, give a valid physical postal address, and
say it is an advertisement unless the recipient agreed in advance (15 U.S.C.
7704(a)(3)-(5)). Transactional or relationship messages are outside this:
warranty, recall and safety information, and notices about the terms of an
ongoing agreement (15 U.S.C. 7702(17)).

- `--kind campaign` email: lint fails without an opt-out line and the
  business's postal address (`trades setup --address`).
- `--kind renewal` email: lint warns, because a renewal notice that pushes
  a sale can read as commercial.
- Recall notes, warranty reminders and visit reminders are transactional.

## Outside the United States

The UK, the EU, Canada, Australia and Israel each have their own consent
rules for marketing texts and emails, generally stricter than the US. This
skill has no verified rule file for them; say so, and point the owner to the
national regulator's guidance.

## Recording consent

Record consent the day it is given, with where it came from:

```sh
trades consent set "user_a" --phone 312-555-0101 --text express --source "booking form checkbox, 2026-10-12"
```

If the source is unknown, the consent is unknown: leave it as `none` and
use email or have the owner call.
