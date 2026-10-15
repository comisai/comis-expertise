# Go or no-go

The checks that come before anyone writes a word, in the order they kill a
bid fastest. Writing an application the owner is not eligible for is the
most common and most expensive failure in this work: it costs evenings the
owner does not have, and the rejection comes without a score.

A fast, well-reasoned no is a result. Record it, because calls recur.

Read the whole notice first (`grants show <id> --full`, then the full
notice on the funder's site or the file the owner gave). Quote its exact
words for every check you fail or cannot settle.

## 1. Eligibility (`--eligible`)

Hard stops. Any single miss is a no.

- **Entity type.** Read exactly which applicants the notice names.
  "Eligible applicants are units of local government" excludes the nonprofit
  that works with one. Partnering may be the answer, but it is a different
  application with a different lead applicant.
- **Set-asides and certifications.** 8(a), HUBZone, WOSB, SDVOSB, small
  business only.
- **Size standard.** Under the threshold for the stated NAICS code, by the
  stated measure.
- **Geography.** Place of performance, service area, state of
  incorporation.
- **Prior awards.** Some programs exclude current or recent grantees, or
  limit applications per organization or per investigator.

`pass` when the notice clearly includes the owner; `fail` when it clearly
excludes them; `unverified` when it is silent or ambiguous, or the
Grants.gov code is 25 ("others") or 99 with an eligibility note you have
not read. An unverified check holds the decision until it is settled; ask
the funder's contact only through the owner.

## 2. Registration (`--registration`)

`pass` when everything the submission needs is active: for US federal
grants, SAM.gov (unexpired) with a UEI, a Grants.gov account with the right
role, and any agency system the notice names. `fail` when something is not
active. `unverified` when nobody has checked.

Grants.gov tells organizations to "allow up to 10 business days for SAM
registration to become active", and weeks or months when information is
missing (https://www.grants.gov/applicants/applicant-registration, read
2026-10-15). So `grants decide` returns:

- registration `fail` with fewer than 10 working days left: no-go, register
  now for the next cycle;
- `fail` with more time: hold, start registration today;
- `unverified` with fewer than 10 working days: hold, confirm today, and it
  becomes a no-go if registration is not active.

See `references/registration.md`.

## 3. Mandatory requirements (`--musts <met>/<total>`)

List every requirement written with "shall", "must", "is required" or
"will be required to". These are disqualifiers. Count them, count the ones
the owner meets from evidence, and name each unmet one with `--unmet`.
Common ones:

- past performance thresholds ("three contracts of similar scope in five
  years"); good writing does not replace the third contract
- licences and professional certifications
- bonding and insurance at stated amounts
- named key personnel with stated credentials and effort
- a cost share or match the owner really has, in cash or in kind as the
  notice allows
- an audit, an accounting system or an indirect cost rate the notice names
- a required letter of intent, pre-application or mandatory briefing

**Separate "must" from "should".** Reviewers are usually required to reject
a missed must and merely allowed to score down a missed should. Getting this
backwards either kills a winnable application or wastes an evening on a
dead one. A should goes into the fit score, not the musts.

## 4. Time and effort (`--effort`, `--capacity`)

Count backwards from the deadline: writing, partner letters, budget
approval, signature routing, the sponsored-programs office's internal
deadline, and portal upload. A three-week window is not three weeks of
writing.

`--effort` is the honest hours to prepare it. `--capacity` is the hours a
week the owner's team can give. The command plans to finish two working
days before the deadline (this skill's own default) and returns no-go when
the hours do not fit: more weeks needed than remain at that capacity, or
without a capacity, more than eight hours every working day.

## 5. Fit and odds (`--fit`, 0 to 100)

Reached only if everything above passes. Score it with the owner:

| Score | Means |
| --- | --- |
| 80–100 | core work, strong evidence for every scored criterion, realistic odds, award worth the effort |
| 60–79 | good match with one or two weaker criteria the owner can address |
| 40–59 | partial match, thin evidence, a crowded field or a stretch of the owner's work |
| below 40 | adjacent work, missing evidence for heavily weighted criteria, or an award not worth the effort |

Weigh:

- **Scope.** How much is the owner's core work and how much a stretch.
- **Evaluation criteria.** Can the owner show evidence for the
  heavily weighted ones.
- **Competition.** Set-aside pools are smaller; open national
  competitions draw many applicants. An expected-awards count helps.
- **Incumbents.** A recompete against a satisfied incumbent is usually a
  no.
- **Award against effort.** The command prints the award ceiling per hour
  of effort. A small award with a long application and quarterly reporting
  may not be worth it.
- **Capacity to deliver.** Staff, cash flow through a reimbursement award,
  reporting burden. Winning something the owner cannot deliver damages the
  past performance that wins everything later.
- **Match.** When the command notes cost sharing, confirm the owner has it.

`grants decide` returns go at 60 and above, "discuss" from 40 to 59 (ask the
owner) and no-go below 40. These thresholds are this skill's defaults, not
any funder's.

## The verdicts

| Verdict | State | Next |
| --- | --- | --- |
| `no-go: <reason>` | `no-go` | Tell the owner the reason in one line, and what would change it. |
| `no-go: the deadline passed` | `missed` | Note whether it recurs. |
| `hold: <actions>` | `reviewing` | Do the named checks, then run `grants decide` again. |
| `discuss: moderate fit` | `reviewing` | Ask the owner whether to pursue. |
| `go` | `go` | Ask the owner to confirm, then plan and draft. |

## Writing the decision

Both answers are short and name the reason.

```
NO-GO: EX-1001, facility maintenance, Example Agency
Reason: the notice requires three federal contracts over $500,000 in five
years ("Offerors must demonstrate...", Section L). The owner has one.
Worth noting: it recurs; two more qualifying contracts make it a target.
```

```
GO: Adult Literacy Expansion, Example Agency, due 2026-11-13, 5 p.m. ET
Eligible: 501(c)(3) named in the notice; registrations active.
Musts: 5 of 5 met. Match 10% in kind, covered by volunteer hours.
Time: 21 working days; 60 hours at 20 a week fits.
Fit: 72. New program, no incumbent; ceiling $1,000,000, 35 awards expected.
Recommend go. Flag: the board must approve the match by 2026-10-30.
```

## Recording and revisiting

Every no-go keeps its reason in the store. Next year the same call takes
minutes. Revisit a no-go when its reason changes: more past performance, a
new certification, a registration finished. A no-go list reviewed once a
year becomes a target list.

Parts of this file are adapted from the `go_no_go.md` reference of
Anthropic's knowledge-work-plugins (Apache-2.0); changed for this skill.
