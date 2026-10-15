# Application forms

Many portals ask for text neither the CV nor the letter covers, in plain
boxes with limits. You draft it into one `.txt` file per employer; the owner
pastes it and submits.

## What only the owner answers

Prepare notes, never answers, for:

- knockout questions (work authorization, sponsorship, licenses, willingness
  to relocate, minimum requirements): the owner must answer truthfully,
  because these decide eligibility;
- demographic, equal-opportunity and disability questions;
- criminal record, background check and drug-test consent;
- any legal statement, signature or declaration that the information is
  true;
- salary expectations and current pay (see `offers.md`; current-pay
  questions are unlawful in some places);
- assessments, tests and video interviews.

At a sign-in, a one-time code or a CAPTCHA, stop and run
`comis handoff request <site> --reason "<why>"`.

## Field types

**Self-introduction (100 to 200 words).** Current status, the single
strongest piece of evidence with its number, one line of trajectory if it
helps, and what the owner wants next tied to this employer. Lead with the
strongest evidence, not chronology. Write one version per kind of role.

**Project entries.** A descriptive project name (not the employer's), the
owner's role on that project (not an upgraded title), the project's own
dates when known, and 100 to 150 words: what it did and for whom, the
hardest problem and how it was solved, the result. Add a 60-word version.
Say "contributed" where the owner did not own it.

**Hard character limits.** Pick the most distinctive true thing, write four
to six candidates, count characters with
`jobs lint <file> --kind answer --limit <n>`, and recommend one.

**Motivation and competency questions.** Answer the question asked, with one
story from `stories.md` in the STAR shape, inside the word limit.

## The file you hand over

- A header with the employer and role.
- Each field labeled, with its word or character count.
- Short versions where a limit may be tighter than stated.
- `NOTE TO SELF` blocks for questions only the owner can answer, clearly
  marked as not for pasting.
- A dates reference so every date field matches the CV.

## Before handing it over

- Every claim traces to `profile.md` or `stories.md`.
- Nothing contradicts the CV or letter for the same role.
- Counts measured, not estimated.
- In-progress qualifications stated as in progress.
