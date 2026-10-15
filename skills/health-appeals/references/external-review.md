# External review

After the plan's own appeal fails, many owners can ask an independent
reviewer to decide. For private plans the reviewer's decision binds the
plan: if it reverses the denial, the plan must cover or pay right away
(45 CFR 147.136(d)(2)(iv)). It costs the owner nothing or very little.

## Who gets it

Non-grandfathered private plans: employer plans (insured or self-funded),
Marketplace and other individual plans, and state or local government
plans. It covers denials that turn on:

- medical judgment: medical necessity, appropriateness, setting, level of
  care, effectiveness of a covered benefit;
- experimental or investigational treatment;
- No Surprises Act protections (also for grandfathered plans);
- mental health parity limits on care management, and wellness-program
  alternative standards;
- a rescission (coverage cancelled back to its start).

It does not cover a denial because the person was not eligible under the
plan's terms. (45 CFR 147.136(d)(1); 29 CFR 2590.715-2719.)

Public programs have their own independent levels instead: Medicare's
qualified independent contractor or independent review entity, Medicaid's
state fair hearing (and in some states an external medical review), OPM
for FEHB. `appeal deadline --plan <plan>` lists them.

## Deadline

- Federal process: **within 4 months after receiving** the final internal
  denial. With no matching day four months later, the deadline is the
  first day of the fifth month (a notice received October 30 is due
  March 1). A deadline on a weekend or federal holiday moves to the next
  business day, but do not rely on that: send it earlier.
  (45 CFR 147.136(d)(2)(i).)
- State processes must allow at least four months (147.136(c)(2)(vi)),
  but read each state's own rule. The data holds windows read on state
  pages on 2026-10-15: California 6 months, Ohio 180 days, Michigan 127
  days, North Carolina 120 days (which can end a few days before four
  months), and New York, Illinois, Pennsylvania and New Jersey 4 months.
  Washington's is printed in the denial letter.

`appeal deadline --plan <plan> --notice-date <date> --level external
--state <ST>` computes it, counting from the date on the notice and using
the earlier of the state's window and four months, to be safe.

## Decision times

- Standard: the reviewer decides within **45 days** after it gets the
  request (147.136(d)(2)(iii)(B)(6)).
- Expedited: **within 72 hours**, and written confirmation within 48 hours
  after an oral decision (147.136(d)(3)(iv)).
- Expedited external review can be asked at the same time as an urgent
  internal appeal when waiting would seriously jeopardize life, health or
  the ability to regain maximum function. It is also open after a final
  denial about an admission, availability of care, a continued stay, or a
  service after emergency care while the owner is still in the facility
  (147.136(d)(3)(i)).

## Which process

| Plan | Process |
| --- | --- |
| Insured employer plan, Marketplace or individual plan | The state's process, in 45 states and DC. In AL, FL, GA, TX and WI insurers use the HHS-run federal process or contract with accredited reviewers. |
| Self-funded private employer plan (ERISA) | The federal process: reviewers the plan contracts with, or the state process if the state opens it to these plans. |
| Self-funded state or local government plan | The HHS-run federal process, or a binding state process. |

Sources: CMS's state external review table (updated 2024-07-09; page
modified 2026-08-14) and 45 CFR 147.136(c)-(d). `appeal regulator <ST>`
shows the state's route and page.

The HHS-run federal process is run by MAXIMUS Federal Services:
1-888-866-6205. It was down in July 2026 and reopened on July 31, 2026.

## The request

1. Use the form named in the final denial or on the state's page.
2. Attach the final denial, the appeal and every enclosure.
3. Add anything new: a fresh clinician letter, new records, studies.
4. Say in a few lines why the decision is wrong, in the same order as the
   appeal.
5. Mark it expedited when the clinician says waiting would harm the owner,
   and have the clinician say so in writing.

The owner signs and sends it. Log it with
`appeal track log <case> filed --on <date>` once the internal level is
recorded as decided (`appeal track log <case> decision --outcome upheld`).
