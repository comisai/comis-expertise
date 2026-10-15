# NFIP flood claims

Standard homeowners and renters policies exclude flood. Flood damage is
covered only by a flood policy: most often the National Flood Insurance
Program's Standard Flood Insurance Policy (SFIP), sold through private
"Write Your Own" insurers or NFIP Direct. Its terms are a federal regulation
and the same in every state. Private flood policies follow state law
instead; treat them like a homeowners claim in the owner's state.

Source: 44 CFR part 61, appendix A(1), the SFIP Dwelling Form (also used
for renters' contents), and 44 CFR 62.20, read in the eCFR on 2026-10-15.

## Deadlines

| What | When | Rule |
| --- | --- | --- |
| Written notice of loss | promptly | Dwelling Form VII.G.1 |
| Proof of loss, signed and sworn | within 60 days after the loss (an amended one in the same window) | VII.G.4, VII.J.2 |
| Payment | 60 days after the insurer receives the proof of loss, once the amount is agreed, judged or set by appraisal | VII.J.1 |
| Appeal to FEMA | within 60 days from the date of the insurer's written denial (in whole or part) | 44 CFR 62.20(e)(1) |
| Lawsuit | within one year after the date of the written denial, in the US District Court where the property is | VII.O |

`claim clock --kind flood --loss <date> [--proof <date>] [--denied <date>]`
computes them; a tracked claim opened with `--kind flood` uses them.

FEMA sometimes extends the proof-of-loss deadline after a large flood by a
written waiver. Only a written extension counts: ask the flood insurer and
keep the answer.

## What the policy asks after a flood

The Dwelling Form's duties include: prompt written notice; separating
damaged from undamaged property and keeping it for inspection; an inventory
showing quantity, description, actual cash value and amount of loss, with
bills and receipts; and the proof of loss with the date and cause of loss,
the owner's interest, other insurance, repair estimates and mortgage
holders (VII.G). The inventory tools in this skill produce that list:
`references/inventory.md`.

## Appeals and appraisal

- An NFIP appeal goes to FEMA after the insurer's written denial. Include
  the denial, the policy and claim details, the basis for the appeal and
  supporting documents such as the proof of loss, room-by-room estimates,
  photos, contents inventories with ages, and receipts (44 CFR 62.20(e)).
- Appraisal settles disagreements about the actual cash value or
  replacement cost only (VII.M). An issue taken to appraisal cannot be
  appealed, and an issue appealed can no longer go to appraisal (62.20(c)).
- Filing an appeal does not extend the policy's other time limits,
  including the one-year lawsuit limit (62.20(c)). Filing a lawsuit ends a
  pending appeal (62.20(d)). A lawyer should advise before either.

## FEMA help after a flood

An insured flood loss still counts toward FEMA's "insurance first" rule:
file the flood claim, then give FEMA the settlement or denial
(`references/fema.md`).
