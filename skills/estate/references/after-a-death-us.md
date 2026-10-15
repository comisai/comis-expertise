# After a death in the United States

How to walk the owner through the first days, weeks and months. The facts
and dates come from `references/data/us.json`, read at the official pages
named there on 2026-10-15 and covering deaths from 2025-01-01 to
2027-12-31. Run `estate steps --country us --death-date <date>` for the
checklist with dates; this file explains how to use it.

This is information, not legal or tax advice. Probate is state law: for
anything about the court, the will or who may act, the next step is the
state court's self-help pages and a probate lawyer licensed in the state.

## Pace

The owner may be grieving. Give the next three things, not fifty. Ask one
question at a time. The checklist exists so nothing is forgotten, not so
everything is said at once.

Ask early, because each answer adds steps (`--with`):

- Was the person getting Social Security or SSI? (`got-benefits`)
- Is there a surviving spouse, or a child under 18 or disabled? (`spouse`, `child`)
- Was the person a veteran, a military retiree, or a federal retiree or employee?
- Did family members have health coverage through the person's job? (`employer-coverage`)
- Was the person working? Did they have credit cards? State benefits?
- Could the estate be worth more than the federal estate tax threshold? (`large-estate`)

If the person is alive but unable to act, this is the wrong checklist.
Nothing is closed or memorialized for a living person; bills keep being
paid, and a power of attorney is what lets someone act. Say so and stop.

## The first days

1. **Funeral director and Social Security.** Give the funeral director
   the Social Security number; they normally report the death, and Social
   Security tells Medicare. If not, the family reports it by phone
   (1-800-772-1213) or in person. Social Security does not take reports
   online or by email.
2. **Death certificates.** Order certified copies from the vital records
   office of the state where the death happened. Banks, card companies, insurers, pension plans and Social
   Security usually want a certified copy; others take a photocopy. Ask
   each organization before ordering a large number.
3. **The month-of-death payment.** Social Security does not pay for the
   month a person dies. The payment that arrives the next month goes back.
   For direct deposit, tell the bank to return it; do not cash a check.
4. **Phone and devices.** Keep the phone charged and the line paid; it
   receives the codes for other accounts. Do not reset devices or
   passwords, and never sign in as the person.

## The first weeks

- **Credit bureau.** One bureau is enough; it tells the other two. Draft
  with `estate letter bureau`. The Social Security number is written by
  hand on the printed letter, never typed into a draft.
- **Banks and cards.** Before an account closes, move the bills it pays
  that the household still needs. Card issuers must give the estate's
  administrator the balance within a reasonable time (30 days is the safe
  harbor) and stop fees and rate increases after the request
  (`estate letter card`). FDIC insurance stays as it was for six months
  after an owner's death.
- **Debts.** They are paid from the estate. Family members usually do not
  pay from their own money unless they cosigned, live in a community
  property state as the spouse, live in a state that makes spouses pay
  some debts such as certain healthcare costs, or did not follow the
  probate law while handling the estate. Tell the
  owner not to pay a collector from personal funds before checking.
- **Employer and insurers.** Ask about final pay, group life insurance,
  retirement plan beneficiaries and family health coverage. If family
  members had the person's job-based health plan, watch for the COBRA
  election notice: the window is at least 60 days after the later of the
  loss of coverage or the notice. Record the notice date with
  `estate track event <case> --notice-date <date>`.
- **Mail.** Someone at the same address may manage the mail. Forwarding
  to another address needs the appointed executor in person at a Post
  Office with proof of appointment.
- **Veterans, military and federal retirees.** Tell the VA, DFAS or OPM.
  Ask about burial benefits and survivor payments at the same time.
- **Probate.** Find the original will and the probate court of the
  county where the person lived. Run `estate state <ST>`. Most states have
  no facts bundled here: read the state court's own site.

## The first months and later

- Motor vehicles office (licence, vehicle title), passport, voter
  registration, utilities and subscriptions. Keep essential services
  running until the household decides.
- Online accounts: download what the family wants first, check for a
  legacy contact, then use the company's process (`estate platforms`,
  `estate close`, `references/accounts.md`).
- Taxes: the final Form 1040 is due 15 April after the year of death.
  An appointed executor files Form 56. The estate files Form 1041 if it
  has $600 or more of gross income in a year. A large estate may need
  Form 706, due 9 months after the death. These are a tax preparer's or
  CPA's work; the skill only gives the dates and the forms.

## Survivor benefits

Run `estate benefits --country us --death-date <date> --with ...`.
Social Security survivor benefits and the $255 lump-sum death payment
(apply within 2 years), VA burial allowances (no limit for a
service-connected death; otherwise within 2 years after the burial for the
burial allowance), VA Dependency and Indemnity Compensation and Survivors
Pension, OPM survivor annuities, and the military Survivor Benefit Plan.
The amounts change; the benefit pages list them. The `benefits` skill, if
installed, screens wider programs.

## Turning it into tasks

`estate track new --label "<name>" --country us --death-date <date>
--state <ST> --with ...`, then `estate track seed <case>`. Each task keeps
its source. When a burial, a notice or another event happens, date the
tasks that count from it with `estate track event`. The owner can add any
deadline with `estate track add`; a court or agency deadline gets
`--source-url` with the official page it was read on.
