# Sources and licenses

## Adapted content

**Common Paper standard agreements**, by Common Paper, Inc., under CC BY
4.0 (https://creativecommons.org/licenses/by/4.0/). The repositories carry
no LICENSE file; each README states "Common Paper agreements are free to
use and modify under CC BY 4.0", and each posted agreement carries the same
line.

| Agreement | Version | Repository and commit | Posted at |
| --- | --- | --- | --- |
| Professional Services Agreement | 1.1 | github.com/CommonPaper/PSA, 3fb650a72d229f6d6e6d64abebae5e83c6699535 | commonpaper.com/standards/professional-services-agreement/1.1 |
| Mutual Non-Disclosure Agreement | 1.0 | github.com/CommonPaper/Mutual-NDA, 2a3068b6c0ab6015c440f541d5b215bc3ac2f4cb | commonpaper.com/standards/mutual-nda/1.0 |
| Data Processing Agreement | 1.1 | github.com/CommonPaper/DPA, 9f1c40d3fb0bb900397a919d058a9c0870f6b0f0 | commonpaper.com/standards/data-processing-agreement/1.1 |

What changed:

- `standard-terms/*.md`: HTML span markup removed, clause numbers written
  out, clause titles in bold, and one invisible left-to-right mark removed
  from the DPA. No words changed, except one: the repository's Mutual NDA
  section 2 reads "no less protective of the Disclosing Party than", while
  the posted Version 1.0 reads "no less protective than"; the skill ships
  the posted wording, because a cover page incorporates the posted version.
  The repository copies of the PSA and DPA match their posted versions word
  for word. `tools/build-freelance-contracts-data.py` makes these files and
  checks the words.
- Cover pages (in `scripts/contract` and `data/agreements.json`): adapted
  from the cover pages posted on commonpaper.com and the repository's
  Mutual NDA cover page. Rearranged as filled Markdown tables; options are
  chosen from the owner's answers instead of check boxes; "capitalized and
  highlighted words" became "capitalized words defined on this Cover Page";
  the publicity options were reworded; the SOW gained a deliverables table
  with acceptance criteria and dates, a payment schedule, revisions,
  exclusions, assumptions and a note restating the Change Order rule; a typo
  in the posted Customer Covered Claims ("tha") was corrected.
- The guide sentences that call ownership on payment provider-favorable,
  and the DPA's intended scope, paraphrase Common Paper's annotated guides.

Every generated document keeps Common Paper's license line and link.

## Ideas, not text

- **zkrige/freelancer_contract** (MIT, Copyright (c) 2017 Zayin Krige),
  https://github.com/zkrige/freelancer_contract, commit
  8f88c5862d93d593d5e478989e642a504c2c2b86: the standard-terms and
  project-schedule split, the out-of-scope and assumptions sections, and
  milestone triggers in the statement of work. No text was copied; its
  terms are written for South African law.
- **alirezarezvani/claude-skills, contract-and-proposal-writer** (MIT,
  Copyright (c) 2025 Alireza Rezvani),
  https://github.com/alirezarezvani/claude-skills, commit
  19392f7a08264ed00486a251f5b2098321771f94: the questions to gather before
  drafting, and the pitfalls (vague acceptance, no change process, no
  liability cap, oral amendments, jurisdiction mismatch). No text was
  copied, and its jurisdiction claims were not used.
- **The small-business skill in this repository**: the reminder sequence,
  tones, spacing and holds, written fresh here.

Not used: The Plain Contract (CC BY-SA 4.0) and Contract Killer (no
license).

## Facts and law

Read at the official sources on 2026-10-15:

- New York City: DCWP, Freelance Workers page,
  https://www.nyc.gov/site/dca/workers/workersrights/freelancer-workers.page,
  and Freelance Isn't Free Act: Frequently Asked Questions (updated
  05/14/2018), https://www.nyc.gov/assets/dca/downloads/pdf/workers/FAQs-Freelance.pdf.
- New York State: General Business Law article 44-A, sections 1410 to 1415,
  https://www.nysenate.gov/legislation/laws/GBS/A44-A; effective date from
  the Department of Labor, https://dol.ny.gov/freelance-isnt-free-act, and
  its model Freelance Worker Agreement.
- Illinois: Department of Labor, Freelance Worker Protection Act page and
  fact sheet,
  https://labor.illinois.gov/laws-rules/legal/freelance-worker-protection-act.html.
  The statute site (ilga.gov) could not be reached, so only the
  department's summary is used.
- United Kingdom: GOV.UK, Late commercial payments: charging interest and
  debt recovery, https://www.gov.uk/late-commercial-payments-interest-debt-recovery;
  Late Payment of Commercial Debts (Interest) Act 1998, section 5A,
  https://www.legislation.gov.uk/ukpga/1998/20/section/5A; SI 2002/1675,
  article 4, https://www.legislation.gov.uk/uksi/2002/1675/article/4.
- 17 U.S.C. 101, definition of "work made for hire",
  https://www.law.cornell.edu/uscode/text/17/101.

Left out because no official source could be read: California's
freelance law and city ordinances elsewhere.
