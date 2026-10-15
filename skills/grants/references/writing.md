# Writing the application

Mechanics first, prose second. A strong narrative that misses a required
form scores nothing, and reviewers are usually required to reject rather
than allowed to overlook.

## 1. The compliance matrix

Build it before writing. Extract from the notice:

- every required section, in the order the notice names them
- page, word and character limits, per section and overall
- format rules: font, size, margins, spacing, file type, file size, names
- every required form, certification and attachment, and who signs each
- the evaluation criteria and their points or weights
- the question deadline, the submission deadline with its time zone, and
  the submission method

Map each requirement to the section that answers it, with a status:

```
Req   Where in notice   Requirement                       Answered in   Status
1     Sec. IV.2, p.14   Project narrative, max 10 pages   Narrative     drafting
2     Sec. IV.2, p.15   Logic model                       Attachment B  missing
3     Sec. IV.3, p.16   SF-424 signed by the AOR          Forms         owner signs
4     Sec. V.1, p.19    Key personnel CVs                 Attachment C  1 of 3
```

A requirement with no row is the one that gets missed. The owner gets the
matrix with the drafts, and its last column is the hand-over checklist.

**Weight the writing by the criteria.** If the approach is worth 40 points
and the management plan 10, the pages follow that ratio. **Use the
reviewers' words.** If a criterion says "demonstrated experience serving
rural adults", say that, where the evidence supports it, so a reviewer
scoring against a sheet finds the match.

## 2. The sections

Write each from the evidence registered with `grants evidence add`. When a
fact is missing, write a gap marker, never a guess:

```
[NEEDS DIRECTOR: exact number of adults served in 2025 and where it comes
from; the 2024 application said "about 400" with no source]
```

A good marker names who can answer, what is needed and why the old figure
will not do. `grants check` lists every marker; none may remain in the
final draft.

**Summary or abstract.** Who the owner is, the problem, what the project
will do, for whom, the main outcomes, the amount and the period. Write it
last; many reviewers read it first.

**Need statement.** The problem, for these people, in this place, now.
Use the owner's own data first, then public data with its source and year.
Show the gap the project fills. Not "the need is great": numbers with
sources.

**Goals and objectives.** A goal is the change sought. Each objective is
specific, measurable, achievable, relevant and time-bound: "By June 2028,
120 enrolled adults will each gain two reading levels, measured by pre- and
post-tests." Every number in an objective is a commitment; the owner
confirms it.

**Methods or approach.** What the project will do, who does it, when, and
why this approach fits the need, citing evidence of what worked before.
Answer the question the notice asked, literally; the most common scoring
failure is a good section that answers a nearby question. A timeline or
work plan table helps.

**Evaluation.** Outputs (what is delivered) and outcomes (what changes),
each with its measure, data source, schedule and who collects it. Name an
outside evaluator only if the owner has one.

**Organizational capacity and past performance.** What the owner has done
that proves they can do this: similar projects with dates, numbers and
results, staff and their real credentials, systems for finance and
reporting. This is where invented or stretched claims do the most harm.

**Budget and budget justification.** Every line ties to an activity in the
methods. Follow the notice's categories and limits. For US federal awards
the cost principles are in 2 CFR part 200; an organization without a
negotiated indirect cost rate may elect a de minimis rate of up to 15
percent of modified total direct costs (2 CFR 200.414(f), eCFR, read
2026-10-15). The owner, and their accountant where they have one, confirms
every figure; draft the narrative, never invent costs or rates.

**Sustainability.** What continues after the award and who pays: other
funders already committed, earned income, a partner taking it on. Only what
is real or clearly labelled as planned.

**Letters of support and commitment.** Only from partners who agreed.
Draft a letter for the partner to change, put on their letterhead, sign and
send; never sign, paste a signature or send it for them. A commitment
letter (staff time, space, match) states only what the partner confirmed.

**Research proposals.** Follow the funder's guide to the letter. NSF
reviews proposals on intellectual merit and broader impacts (as every NSF
award abstract states); NIH and others have their own criteria and formats.
Read the solicitation's own review criteria and build the matrix from them.

**AI rules.** Some funders restrict applications written with AI or ask
for disclosure. NIH announced in July 2025 (notice NOT-OD-25-132) that it
will not treat applications substantially developed by AI as the
applicant's original ideas; confirm the current notice on grants.nih.gov.
Read every notice for such a rule and tell the owner. The ideas, the
judgements and the final words are the owner's.

## 3. Writing that scores

- Be specific. "Since 2019 we have served 380 adults a year in four
  counties" beats "extensive experience", and it must be true and sourced.
- Respect every limit exactly; `grants check --max-words` or `--max-chars`
  measures a section. Page limits are measured in the final file.
- No padding. Reviewers read many applications in a sitting.
- Plain English, short sentences, active voice, the funder's terms.
- Reuse old text only after reading it against the current notice: the old
  funder's name, an old number and last year's question are the usual
  survivors.

## 4. Before the owner sees the final draft

1. Every matrix row has a status, and every required item exists.
2. `grants check <draft> --opportunity <id>` passes: no unbacked numbers,
   no gaps, no authority sentences, within limits.
3. Every name it lists is confirmed against the evidence.
4. File names and formats match the notice.
5. The deadline, time and zone are confirmed and on `grants due`.
6. The owner knows what they will certify and what an award commits them
   to: delivery, reporting and any match.

Then the owner reviews, signs and submits, early.

Parts of this file are adapted from the `drafting.md` and `gotchas.md`
references of Anthropic's knowledge-work-plugins (Apache-2.0); changed for
this skill.
