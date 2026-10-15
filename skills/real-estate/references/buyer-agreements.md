# Buyer agreements

## The rule

Since 2024-08-17, an MLS Participant working with a buyer must have a
written agreement with the buyer before the buyer tours a home, in person or
by live virtual tour. This is a practice change from the NAR settlement,
binding in MLSs that adopted it. As NAR states it (`data/buyer-agreements.json`):

- **Working with** a buyer means providing brokerage services for the
  buyer: finding properties, arranging tours, negotiating, presenting
  offers. Hosting an open house, or showing a listing for the seller only,
  is not working with the buyer.
- **Touring** means the buyer or the agent entering the home, including the
  agent entering to give a live virtual tour. A home is a residential
  property of one to four units.
- State law may require a written agreement earlier, or add terms.

The agreement must:

1. Specify and conspicuously disclose the amount or rate of compensation
   the agent will receive from any source, or how it will be determined.
   It must be objectively ascertainable, not open-ended ("whatever the
   seller offers" does not qualify).
2. State that the agent may not receive compensation from any source that
   exceeds the amount or rate agreed with the buyer.
3. Disclose in conspicuous language that broker commissions are not set by
   law and are fully negotiable.
4. Include any provisions the owner's state requires.

NAR also suggests considering the services provided, the term and how it
ends, the Equal Housing Opportunity statement and a wire-fraud warning.

## Using the command

- `realty agreement` prints the checklist.
- `realty agreement <lead> --file <agreement.pdf|.docx|.txt>` checks the
  wording: a stated amount or rate, no open-ended phrasing, the no-exceed
  statement, and both "not set by law" and "negotiable". The result per item
  is found, missing, partial, fails or check. It finds phrases, not legal
  sufficiency; the broker's form and state law govern.
- `realty log <lead> tour --on <date>` records a planned tour and warns
  when no agreement is valid that day.
- `realty log <lead> agreement --on <signed date> --expires <date>` records
  the signed agreement. `realty today` lists tours without one and
  agreements ending within 14 days.

## In practice

- Raise the agreement in the first reply that offers a tour, in the
  owner's words, and send the broker's form, not a draft of your own.
- Never pre-fill the compensation or the term; the owner and the buyer
  negotiate them. Never tell a buyer that commissions are fixed or "the
  standard rate".
- If the buyer will not sign before a tour, the owner decides: the
  owner can still talk with the buyer and meet at an open house.
- Questions about agency, dual agency or state disclosure forms go to the
  broker.
