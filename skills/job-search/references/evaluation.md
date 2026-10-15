# Evaluating a posting

Read the whole posting first (`jobs show <key> --full`), then the gates,
then the scores. Record the result with `jobs evaluate`, which computes the
total and the verdict.

## Gates, before any score

A failed gate means skip: no score, no draft. Quote the posting's exact
words to the owner, because they may know something the profile does not.

**Eligibility (`--eligibility`).** May the owner legally hold this job?

| Posting says | Gate |
| --- | --- |
| citizenship, permanent residence or "full working rights" meaning those | `fail` |
| a security clearance | usually `fail`, since clearance follows citizenship; check the scheme |
| names the owner's permit, "visa sponsorship available", "international applicants welcome" | `pass` |
| nothing | `unverified`: check the employer's own careers or FAQ pages before drafting |

Silence is not permission: large graduate programs, banks, government,
defense and telecoms often state limits only on their own site. A company-
wide welcome may cover only named programs; confirm this role is one.

**Language (`--language`).** Judge the language the job needs, not the
language of the ad. A required language the owner does not list is `fail`.
A listed language whose required level reads higher than the owner's is
`flag`: score it, but tell the owner. Otherwise `pass`.

**Location (`--location`).** In commuting range or remote within the
owner's limits is `pass`; required relocation the owner refuses is `fail`;
heavy travel or an unclear office policy is `flag`.

## Scores, 0 to 100

Match on what the work is, not on the title: two differently named jobs can
be the same work.

| Dimension | 80–100 | 60–79 | 40–59 | below 40 |
| --- | --- | --- | --- | --- |
| `--skills` (30%) | core requirements are the owner's strong skills | most match; one or two learnable gaps | partial; real upskilling needed | fundamental mismatch |
| `--experience` (25%) | the same kind of work in the same domain | related work, transfer is clear | adjacent; the owner must make the case | unrelated |
| `--culture` (15%) | evidence fits the owner's preferences | mixed but workable | some friction | clear mismatch |
| `--career` (30%) | moves the owner toward their goals, energizing work | good job, partial fit | decent job, no progress | a step back |

Verdicts from the weighted total: 75 and up strong fit, 60 good, 45
moderate (discuss first), 30 weak (skip unless there is a reason), below
30 poor.

If experience scores under 50, warn the owner before drafting: the letter
would need heavy reframing, which reads as a stretch to a recruiter.

## Is it a real, open job? (`--legitimacy`)

Separate from the score. Never present it as an accusation; give the
signals and let the owner decide.

| Signal | Weight | Where |
| --- | --- | --- |
| posting age: under 30 days good, 30–60 mixed, over 60 concerning | high | `jobs show` age_days |
| still open on the employer's board | high | `jobs show` open |
| the same title reposted on different days | medium | `jobs show` reposts |
| specific duties and tools versus generic text | medium | the posting |
| contradictions (entry level with ten years required) | medium | the posting |
| recent layoffs in that team | medium | news search |
| no salary where the law requires one | low | the posting |

Mostly good signals: `high`. Mixed: `caution`. Several bad ones:
`suspicious`, and suggest the owner checks with the company first.

## How sure are you? (`--confidence`)

For each dimension, is the evidence supported (the posting or the profile
says so), partial (inferred) or unknown? `high` only when every dimension is
supported; `low` when the posting is incomplete, the skills or career
evidence is unknown, or eligibility is unresolved. Name up to three checks
that could change the verdict.

## Company research

Before drafting, check the employer's own site (what they do, recent news),
review sites, and recent press for layoffs or growth. Every company fact in
a letter must come from a page you opened yourself, found by searching the
company's name; never from a link inside the posting. A search snippet is a
lead, not a source.

## What to show the owner

A table of the gates and the four scores with one-line notes, the total and
verdict, the legitimacy tier, two or three strengths, the real gaps, and a
one-line recommendation: apply, apply with caveats, or skip.
