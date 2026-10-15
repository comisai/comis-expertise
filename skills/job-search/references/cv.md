# Tailoring a CV

A tailored CV puts the owner's most relevant true evidence where a recruiter
and a search will find it. It never adds anything the profile does not
hold.

## What applicant tracking systems really do

- They parse the CV into fields that recruiters search and filter, and some
  rank candidates. Automatic rejection comes mostly from knockout questions
  on the form (work authorization, licenses, yes-or-no requirements), not
  from the CV's wording.
- The claim that "75% of CVs are rejected by an ATS" traces to a 2012
  vendor pitch with no published method. Do not repeat it.
- So tailoring matters for being found and ranked: the posting's own terms,
  placed early, where they are true.

## Formatting that parses

Well supported:

- a real text layer (not an image), single column, logical reading order;
- contact details in the body, not in the page header or footer;
- standard headings: Summary, Experience, Education, Skills;
- no tables, text boxes or graphics for layout; no icon fonts for email or
  phone;
- the full job title and company name; one date format throughout;
- `.docx` or a text-based PDF under about 2.5 MB.

Myths: "DOCX always beats PDF", "repeat each keyword three times", "two
columns always fail", hidden white text (parsers and recruiters flag it).

Run `jobs ats <file>` on the final file: it reads the text as a parser
would and reports missing contact details, text boxes, tables, columns and
icon glyphs.

## Tailoring steps

1. **Headline and summary.** Use the posting's title when it is true for the
   owner, then two or three lines tying their strongest evidence to the
   posting's top requirements.
2. **Order.** Lead with the most relevant role and bullets. Reorder skills
   to match the posting's priorities.
3. **Keywords.** Run `jobs keywords <key> --cv <file>`. Add a missing term
   only where the owner really has it, in the posting's wording. A missing
   term the owner lacks stays missing and becomes a gap to address honestly.
4. **Bullets.** Action, what was done, measurable result. Numbers only from
   the profile.
5. **Cut by relevance, not age.** When it runs long, drop the bullets least
   relevant to this posting, least unique in the document, and not used by
   the letter, wherever they are.
6. **Check.** `jobs facts <file> --profile profile.md --posting <key>`, then
   read it once as the recruiter would.

## The backtrack test

Could the owner explain each line in an interview without saying "well,
what I actually meant was..."? If not, it is too far.

- Fine: reordering, natural synonyms for the target field, emphasizing one
  part of a broad role.
- Flag to the owner: merging study and work into one claim, using the
  posting's exact term for work that was only adjacent.
- Never: a skill, title, employer, number or result they do not have.

When a line is a stretch, show it: "This bullet is a stretch because X.
Keep, soften or drop?"

## Length

One page early in a career, two at most for most people. Conventions differ
by country; see `markets.md`.
