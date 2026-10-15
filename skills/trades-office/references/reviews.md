# Reviews

Reviews decide which shop a homeowner calls. In BrightLocal's 2026 consumer
survey (as summarized by PinMeTo), 47% of consumers would not use a
business with fewer than 20 reviews, 74% look for reviews from the last
three months, and half are put off by generic or templated replies. Steady,
honest requests and specific replies beat any trick.

## Asking

1. Each week, ask for the completed-jobs export for the last two weeks.
2. Run `trades reviews <file> [--days 14]`. It lists every customer whose
   job was completed in the window and who has not been asked in the last
   year, with the channel the consent on file allows. It ignores any rating
   or satisfaction column on purpose.
3. Draft the same neutral request for everyone, run
   `trades lint <draft> --kind review-request --channel <channel>`, and show
   the owner.
4. Log each request the owner sends: `trades log review "<customer>" asked`.

> Thanks for choosing Example Plumbing, Dana. If you would like to share
> your experience, you can leave a review here: <review link>. We welcome
> your honest feedback. Sam

The rules behind this, read at the source on 2026-10-15:

- **FTC.** A business may not give compensation or other incentives
  conditioned on a review expressing a particular sentiment, positive or
  negative (16 CFR 465.4, in force since 21 October 2024). Fake reviews and
  undisclosed reviews by officers and managers are banned (465.2, 465.5).
  Threats, intimidation and false public accusations to suppress a review
  are banned (465.7).
- **Google Maps.** Merchants may not offer incentives such as payment,
  discounts, or free goods or services in exchange for a review, or for
  changing or removing a negative one; incentivized reviews are removed
  (Maps user-contributed content policy).
- Review requests count as marketing in this skill: texts only with written
  consent on file, otherwise email (`messaging-rules.md`). A customer with
  neither is asked in person at the next visit, the same neutral way.

Lint fails a request that offers anything (a discount, a drawing, a free
filter), asks for a rating ("5 stars") or a "positive" review, or asks only
happy customers, even with `--owner-approved`. Ask everyone or no one.

## Replying

Draft a reply for each new review and present it under the review it
answers, one at a time. The owner posts. Check each with
`trades lint <draft> --kind review-reply`.

- **Under 60 words.** A long reply reads as arguing.
- **Negative:** name the specific problem, say what changed only if
  something did, give a real way to reach the owner, stop.
- **Positive:** thank them for what they mentioned, name the technician if
  they did. Never the same line under every review.
- **Privacy:** never confirm the customer's address, system, invoice or
  visit details in public. Move it offline.
- **Never** offer anything for changing a review, admit legal fault, call a
  reviewer a liar or mention lawyers. Lint fails these.

> You waited three days for a part, and you should not have had to chase
> us for updates. We now order common water heater parts ahead. Please call
> me on 312-555-0100 and I will make it right. Sam

The small-business skill has the full review report (ratings by platform,
themes with quotes); use it when the owner wants the overview.
