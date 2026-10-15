# Debt collectors: Regulation F and the FDCPA

Information for the owner, not legal advice. Sources: Regulation F, 12 CFR
part 1006 (eCFR, in force 2026-10-13, last amended 2023-04-19), and the
Fair Debt Collection Practices Act, 15 U.S.C. 1692 and following. Every
rule is in `data/collection.json` with its citation; `debt rules` lists them.

## 1. Who the rules cover

Regulation F covers debt collectors collecting consumer debt: money owed
for personal, family or household purposes (12 CFR 1006.2(h)). A debt
collector is a business whose main purpose is collecting debts, or one that
regularly collects debts owed to someone else (1006.2(i)). A creditor
collecting its own debt in its own name is generally not covered, so a
bank's own collections department usually is not. Ask who wrote the
letter before applying these rules.

## 2. The validation notice

A collector must give the validation information in its first
communication or within five days after it (1006.34(a)). Most use the
CFPB's Model Form B-1. The notice must show:

- that it is from a debt collector trying to collect a debt;
- the collector's name and the mailing address for disputes;
- the creditor on the itemization date, the account number (or part of it)
  and the current creditor;
- the itemization date and the amount on that date, then interest, fees,
  payments and credits since, and the current amount;
- the end date of the validation period, with the rights to dispute and to
  ask for the original creditor by that date, and a statement that the
  collector will assume the debt is valid otherwise;
- for consumer financial products, a pointer to www.cfpb.gov/debt-collection;
- a response section ("How do you want to respond?") with prompts such as
  "This is not my debt." and "The amount is wrong."

`debt scan <file>` checks for these by keyword. A keyword check misses
things and finds false matches: read the notice before telling the owner
anything is missing. A missing item is a fact for a CFPB complaint, not a
reason to ignore the debt.

## 3. The validation period

The period starts when the collector provides the validation information
and ends 30 days after the consumer receives it or is assumed to receive
it. The collector may assume receipt on any date at least five days after
providing it, not counting Saturdays, Sundays and the legal public holidays
named in 5 U.S.C. 6103(a) (1006.34(b)(5)). So:

    earliest end date = date provided + 5 business days + 30 calendar days

Example: a notice mailed on Wednesday 25 November 2026. Thanksgiving (26
November) and the weekend do not count, so assumed receipt is Thursday 3
December, and the earliest end date is Saturday 2 January 2027. The rule
does not move an end date that falls on a weekend or holiday.

Points to know:

- **The printed date governs** when it is later than the earliest date: a
  collector may choose a later assumed receipt date. If the printed date is
  earlier than the earliest allowed date, `debt deadline validation` says
  so. Keep the notice and the envelope, and still act by the printed date.
- **Observed holidays.** 6103(a) names fixed holidays by date (4 July,
  25 December). When one falls on a weekend, federal offices observe the
  Friday or Monday under 6103(b), which covers pay and leave. The command
  counts the 6103(a) dates and, when the observed day would change the
  answer, shows both dates. Use the earlier one.
- **Late mail.** If the notice arrives later than the assumed date, the
  collector may still use the assumed date (Supplement I, comment
  34(b)(5)-1). If a notice is returned and resent, the new notice gets a
  new period (comment 34(b)(5)-2).
- **Mail early.** The rule does not say whether a mailed dispute counts on
  the day it is sent or the day it arrives. `mail_by` is a planning date
  five business days before the end date. The CFPB suggests a mailing
  method that shows when the letter was received, and keeping a copy.

## 4. Disputes and verification

- If the owner disputes in writing within the validation period, the
  collector must stop collecting the debt, or the disputed part, until it
  sends verification or a copy of a judgment (1006.38(d)(2); 15 U.S.C.
  1692g(b)). Regulation F sets no deadline for verification: collection just
  stays paused until it arrives.
- A written request for the original creditor's name and address within
  the period also pauses collection until the collector answers
  (1006.38(c)).
- Not disputing is not an admission of owing the debt (1006.38(d)(1)).
- During the period, the collector must not overshadow these rights, for
  example with demands that hide them (1006.38(b)).
- A dispute after the period is still worth sending: a collector that
  reports the debt must report it as disputed (1006.18(c)(2)), and the
  owner can still dispute with the credit bureaus.
- The owner can dispute on the notice's own response form, or with the
  CFPB's sample letter (`debt letter dispute` or `not-mine`). A letter gives
  the owner a copy of exactly what they said.

## 5. Calls and other contact

- **Seven in seven.** A collector is presumed to violate the ban on
  repeated calls if it calls a person about one debt more than seven times
  within seven consecutive days, or calls within seven days after a phone
  conversation about the debt, counting the conversation day as day one
  (1006.14(b)(2)). Calls with the person's prior consent (for seven days),
  calls that do not connect, and calls to the person's lawyer or the
  creditor do not count (1006.14(b)(3)). The presumption is rebuttable,
  counts calls only, and applies per person and per debt; student loans
  under one account number count as one debt (1006.14(b)(4)).
  `debt calls` checks a log.
- **Times and places.** Without other knowledge, before 8 a.m. and after
  9 p.m. local time are inconvenient. A collector must not contact the
  owner at work if it knows the employer forbids it, or directly if it knows
  a lawyer represents the owner on the debt (1006.6(b)).
- **Media.** The owner can ask a collector not to use a medium (phone,
  text, email), and every electronic message must offer a simple opt-out
  (1006.14(h); 1006.6(e)). No postcards, no collection words on envelopes,
  and no public social media messages (1006.22(f)).
- `debt letter contact` limits how and when the collector may contact the
  owner; `debt letter lawyer` sends contact to the owner's lawyer.

## 6. Stopping contact

A written request to stop communicating, or a written refusal to pay, ends
contact except a final notice that the collector is stopping, or that it or
the creditor may use, or intends to use, a specific remedy such as a
lawsuit (1006.6(c); 15 U.S.C. 1692c(c)). Stopping contact does not cancel
the debt: the collector or creditor may still sue or report it. The CFPB's
own advice is to consider asking for more information before telling a
collector to stop. Use `debt letter stop` (add `--dispute` to dispute too).

## 7. Time-barred debt

A collector must not sue or threaten to sue on a time-barred debt, one
whose state statute of limitations has run (1006.26(b)). The time limit is
set by state law and varies by state and kind of debt. The skill ships no
state table: ask the owner's state and the last payment date, and point the
owner to the state's own code, legal aid or a consumer attorney. The FTC
warns that in some states a payment, a promise to pay or a written
acknowledgment can revive the debt and restart the clock. This is separate
from how long a debt may stay on a credit report (seven years and 180 days
from the first delinquency; `debt deadline reporting`).

## 8. Threats and false claims

A collector must not suggest arrest, jail, or seizure or garnishment of
wages or property unless the action is lawful and intended; must not
threaten what it cannot or will not do; must not misstate the amount or
legal status of the debt; must not pretend to be the government, a credit
bureau or a lawyer; and must collect only amounts the agreement or the law
allows (1006.18; 1006.22(b)). `debt scan` flags such language with a quote.
Report it to the owner as a fact with the rule; a lawyer decides whether it
is a violation.

## 9. Collectors and credit reports

Before first reporting a debt, a collector must speak with the owner or
mail a letter or send a message and wait a reasonable time for a notice
that it could not be delivered (1006.30(a)). A collector that reports a
disputed debt must report that it is disputed (1006.18(c)(2)). Errors on the
report itself go through `references/credit-reports.md`.

## 10. Medical debt

- **Nonprofit hospitals** must offer financial assistance and wait at least
  120 days after the first bill, with 30 days' written notice, before
  credit reporting, selling the debt or suing; applications stay open at
  least 240 days (26 CFR 1.501(r)-6(c), 1.501(r)-1(b)(3)). The health-appeals
  skill covers hospital bills, charity care and surprise bills in depth.
- **Credit reports.** The CFPB's 2025 rule to remove medical debt from most
  reports was vacated on 11 July 2025 and never took effect. There is no
  federal ban on reporting medical debt. Not law, but useful: the three
  nationwide bureaus' own policy, as the CFPB described it in January 2025,
  leaves off medical collections under $500, less than a year old, or paid.
  Veterans' medical debt has its own limits (15 U.S.C. 1681c(a)(7)-(8)).
  State laws vary, and since October 2025 the CFPB says the FCRA generally
  preempts state credit-reporting laws; whether a state law applies is a
  question for a lawyer.
- **Withdrawn guidance.** The CFPB's 2024 advisory opinion on collecting
  medical debt and its 2022 No Surprises Act bulletin were withdrawn on
  12 May 2025. Do not cite them.

## 11. If the owner is sued

The FTC's advice is plain: do not ignore a lawsuit, and respond by the date
in the court papers. Log `sued`, find the answer date on the summons with
the owner, log it as a `deadline`, and escalate the same day: the
legal-self-help skill if installed, legal aid, or a consumer attorney. A
lawsuit to enforce the FDCPA itself must be brought within one year of the
violation (15 U.S.C. 1692k(d)); `debt deadline suit-limit --law fdcpa`
gives the date to raise with the attorney.
