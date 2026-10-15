# The appeal process by plan type

Who decides, in what order, and how fast, for each kind of US coverage.
The numbers live in `references/data/plans.json` with their sources;
`appeal deadline` computes dates from them. The deadline printed on the
owner's notice wins when it is earlier.

## First: which plan is it?

| Clue on the card or letter | Plan type |
| --- | --- |
| Coverage through a private job or a union; the letter mentions ERISA or "section 502(a)" | `erisa` |
| Bought on HealthCare.gov, a state marketplace or straight from an insurer | `marketplace` |
| A state, county, city or school-district job | `government` |
| Red, white and blue Medicare card; a Medicare Summary Notice | `medicare` |
| A private plan card for Medicare; "Notice of Denial of Medical Coverage" | `medicare_advantage` |
| A Medicare drug denial or refused exception | `part_d` |
| A Medicaid plan's "adverse benefit determination" | `medicaid` |
| A notice from the state Medicaid agency itself | `medicaid_ffs` |
| A federal job or federal retirement | `fehb` |
| VA care, community care or CHAMPVA | `va` |

`appeal scan <letter>` reports these clues as `plan_hints`. When it is
unclear, ask the owner. `appeal plans` lists every type.

### Insured or self-funded?

An employer plan is either insured (an insurance company carries the
risk) or self-funded (the employer pays claims, often with an insurer
hired only to administer them). The card may name a big insurer either
way. It matters because:

- state insurance laws, state external review and many state
  prior-authorization and AI laws reach **insured** plans;
- a private employer's **self-funded** plan answers to the US Department
  of Labor, uses reviewers the plan contracts with for external review,
  and is outside most state insurance law.

How to tell: the denial letter's appeal-rights section (a state
insurance department named there usually means insured); the summary
plan description, which says how the plan is funded (29 CFR
2520.102-3(q)); or ask HR: "Is our plan fully insured or self-funded?"

## Private plans: employer, Marketplace, government

1. **Internal appeal.** File within **180 days** of receiving the denial.
   The plan decides in **30 days** for care not yet received, **60 days**
   for a claim for care received, **72 hours** for urgent care.
   Individual plans have one level; an employer plan may have two, then
   15 and 30 days each.
2. **External review.** File within **4 months** of receiving the final
   internal denial. Decided in **45 days**, or **72 hours** expedited.
   Binding on the plan. See `references/external-review.md`.
3. **Court** for employer plans under ERISA section 502(a), after the
   appeals. That is a lawyer's step.

Rights along the way (employer plans; individual plans have the same):
free copies of everything relevant to the claim, the criteria relied on,
the names of medical experts consulted, a reviewer who did not make the
first decision and who consults a qualified professional, and any new
evidence before the decision. If the plan breaks the rules or misses its
deadlines, the owner can go straight to external review.

**Urgent care**: when waiting could seriously jeopardize life, health or
the ability to regain maximum function, or a physician with knowledge of
the condition says so (29 CFR 2560.503-1(m)(1)). The owner can ask by
phone; the decision comes within 72 hours; expedited external review can
run at the same time.

## Original Medicare

1. **Redetermination** by the Medicare contractor: within **120 days** of
   receiving the notice (presumed 5 days after its date). Decided in 60
   days.
2. **Reconsideration** by a Qualified Independent Contractor: within
   **180 days**. Decided in 60 days; if late, the owner can escalate.
3. **ALJ hearing**: within **60 days**, if at least **$200** is in dispute
   (2026 and 2027). Decided in 90 days.
4. **Medicare Appeals Council**: within 60 days.
5. **Federal court**: within 60 days, at least **$1,960** in 2026 and
   **$2,000** in 2027.

Late? Medicare can extend for good cause; ask in writing and say why.

**Fast appeals**: leaving a hospital, ask the Quality Improvement
Organization by the day of discharge. Services ending at a skilled
nursing facility, home health, hospice or rehabilitation facility: by
noon of the day after receiving the notice (usually noon the day before
services end). The notice names the organization and its phone number.

## Medicare Advantage

1. **Reconsideration** by the plan: within **60 days of receiving** its
   decision (Medicare.gov says 65 days from the notice date; the rule
   presumes receipt 5 days after the date). Decided in 30 days for care
   not yet received, 60 days for payment, 7 days for a Part B drug, 72
   hours expedited. A physician's request for an expedited appeal must be
   granted when they say waiting could seriously jeopardize health.
2. **Independent review entity**: automatic. If the plan upholds any part
   of the denial, or misses its deadline, it must send the file. The
   owner files nothing but can send new evidence.
3. **ALJ**, **Council**, **court**: 60 days each, with the same dollar
   minimums as Original Medicare.

Since 2026 a plan must decide standard prior-authorization requests in 7
days, expedited in 72 hours, and give a specific reason for a denial.
Medical necessity must rest on the person's own history, physician
recommendations and clinical notes, not an algorithm's larger data set.

## Medicare Part D

1. **Coverage determination or exception**: 72 hours, or 24 expedited.
2. **Redetermination** by the plan: within **60 days of receiving** the
   decision; decided in 7 days (14 for payment, 72 hours expedited).
3. **Independent review entity**: the owner or prescriber must ask,
   within 60 days of receiving the redetermination.
4. **ALJ**, **Council**, **court** as above.

## Medicaid managed care (and CHIP managed care)

1. **Plan appeal**: within **60 days** of the date on the notice. Decided
   in 30 days (72 hours expedited), with up to 14 more days in some cases.
   A plan that misses the rules counts as having decided.
2. **State fair hearing**: within the state's window, **90 to 120 days**
   from the plan's appeal decision; the notice says which. `appeal
   deadline` uses 90 to be safe.
3. Some states add an external medical review.

**Keep the service going**: ask for continued benefits within 10 days of
the notice being sent or by the date the change takes effect, whichever
is later, and again within 10 days after a lost plan appeal. The owner
may have to repay if they lose; say so.

## Medicaid without a plan

A **state fair hearing**, within the state's limit, which can be no more
than 90 days from the mailing of the notice and may be shorter: the
notice governs. Asking before the date of action keeps the service going.
Record the printed deadline with `appeal track log <case> deadline --on
<date>`.

## Federal employees (FEHB)

1. **Carrier reconsideration**: within **6 months** of the date of the
   denial notice. The carrier answers in 30 days or asks for information.
2. **OPM review**: within **90 days** of the carrier's answer (120 days
   from the request if the carrier never answers). OPM decides or reports
   status within 90 days.

Urgent claims: the plan brochure's Section 8 sets them (72 hours in the
2026 Service Benefit Plan brochure).

## VA

- **Benefit decisions**, including community care and CHAMPVA payment:
  Higher-Level Review or Board Appeal within **one year** of the decision
  letter; a Supplemental Claim with new evidence any time, but within the
  year to protect the effective date.
- **Clinical appeals** (disagreeing with a medical decision, including
  community care eligibility): no deadline, but file within 60 days to
  avoid a re-evaluation step. Ask the facility's patient advocate.

## After the last level

Say plainly what is left: a complaint to the regulator, a new claim with
new evidence, a lawyer for court. See `references/getting-help.md`.
