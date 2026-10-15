# Offers and negotiation

This is general guidance, not legal or tax advice. The owner decides and
sends every word.

## Before an offer

- When asked for salary expectations early, the owner can deflect politely
  ("I'd like to learn more about the role first; I'm sure we can find a
  number that works") or give a researched range whose bottom is above
  their floor.
- Never volunteer current pay. In many US states and cities, and under the
  EU pay transparency rules, employers may not ask for pay history; tell the
  owner when a question may be unlawful where they live.
- Research the range: the posting itself (many places now require one),
  other postings for the same title and city, public wage statistics such
  as the US Bureau of Labor Statistics occupational wage data, and US H-1B
  wage filings for the employer. Note each source and its date.

## When an offer arrives

1. **Get it in writing,** with every component: base, bonus (target and how
   it is paid), equity (type, amount, vesting, strike price), sign-on,
   benefits, leave, start date, title, place and remote policy.
2. **Do not accept on the call.** Thank them, show enthusiasm, ask for the
   written offer and a few days.
3. **Compare** the annual value: base, plus expected bonus, plus equity's
   yearly vesting at a cautious value, plus sign-on spread over the years
   the owner expects to stay, plus benefits that differ (pension match,
   health costs, paid leave). Put each offer in a table with the
   assumptions written down.

## Negotiating

The well-known guides agree on a few principles; write the owner's
messages in their own words around them:

- Negotiate only once there is an offer.
- Be warm and clear that they want to join; a negotiation is a joint
  problem to solve.
- Give a reason for every ask: market data, a competing offer, scope of the
  role, what the owner gives up by moving.
- Ask for a specific number, a little above the target, in writing.
- Have alternatives, and never bluff about them.
- If base is fixed, ask about sign-on, equity, title, start date, remote
  days, leave, or a review in six months.
- Ask once per item, accept graciously, and get the final terms in writing.

Draft the counter as an email for the owner to send, and run
`jobs lint <file> --kind answer` on it.

## Reading the contract

Describe; do not judge. Walk the owner through each clause in plain words
and flag what to ask a lawyer about:

- probation period and notice on each side;
- non-compete, non-solicitation and confidentiality scope and length;
- ownership of inventions and side projects;
- bonus and equity conditions, clawbacks and what happens on leaving;
- relocation or training repayment;
- working time, overtime and on-call.

Also list what is missing compared with the offer letter, and any numbers
that differ between them. Close with: "This is a description, not legal
advice. A lawyer licensed where you work should review anything you plan to
rely on."

When the owner accepts or declines, record it: `jobs status <key> accepted`
or `withdrawn`, and offer to draft polite notes withdrawing the other open
applications.

Further reading for the owner: Patrick McKenzie, "Salary Negotiation: Make
More Money, Be More Valued"; Haseeb Qureshi, "Ten Rules for Negotiating a
Job Offer"; Josh Doody, "Fearless Salary Negotiation".
