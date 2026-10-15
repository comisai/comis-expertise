# Reviewing a prepared return

The goal is a short list of questions for the owner's preparer: credits the
facts point to that the return does not claim, and amounts that differ from
what the facts support. It is never a corrected return, and a difference is
never called an error: the preparer may know a fact the owner did not
mention.

## Documents to gather

Ask for files (photos or PDFs) and read the figures from them.

| Document | Gives |
| --- | --- |
| The prepared Form 1040 with Schedules 2, 3, 8812 and EIC, Forms 2441, 8880, 8962 | filing status, AGI, line 18 tax, every credit line |
| W-2s | wages (box 1), social security and Medicare tax (boxes 4 and 6), dependent care benefits (box 10), retirement deferrals (box 12) |
| 1099-NEC, 1099-K and business records | self-employment earnings |
| 1099-INT, 1099-DIV, 1099-B | investment income for the earned income credit |
| Birth dates, Social Security cards, school or medical records for each child | ages, SSNs, where each child lived |
| Care provider statements and Form W-10 | care expenses and the provider's ID |
| IRA, 401(k) and ABLE records; 1099-R | contributions and distributions for the saver's credit |
| Form 1095-A | Marketplace coverage and advance payments |
| Last year's return and any IRS letters | carry-overs, earlier denials (Form 8862) |

Each person's SSN stays on the documents. Never copy it into the summary,
a message or a note.

## Steps

1. `credits template --year <y>` writes a blank summary to the state
   directory. The template names each return line for that year: Form 1040
   line 27 (2024) or 27a (2025) for the earned income credit, line 19 for the
   child tax credit and credit for other dependents, line 28 for the
   additional child tax credit, Schedule 3 lines 2, 4 and 9, Schedule 2 line
   1a, and line 18 for tax.
2. Fill the facts from the documents and the `claimed_` fields from the
   return. Leave a field empty when it is not known; the review lists it.
3. `credits review <file>`. Each credit gets a finding: `matches`, `none
   expected`, `possible miss`, `possible miss: confirm the missing facts`,
   `possible miss: depends on the tax on Form 1040 line 18` (fill the `tax`
   field to settle it), `claimed less than the facts support`, `claimed
   more than the facts support`, `claimed, but the facts given rule it
   out`, or, for the premium tax credit, whether Form 8962 belongs on the
   return.
4. For every finding other than `matches` and `none expected`, run the
   credit's own command with the same facts to see the working, and read
   the credit's reference.
5. Tell the owner what you found in plain words, with the form line and
   the rule. Offer a short draft note to the preparer listing the questions.
   The owner reviews and sends it.

## The usual misses

- The earned income credit for a worker aged 25 to 64 with no qualifying
  child, or for someone whose income was low enough that they thought they
  need not file.
- The saver's credit for payroll 401(k) or 403(b) deferrals (W-2 box 12).
- The $500 credit for other dependents: a 17- or 18-year-old, a college
  student aged 19 to 23, a supported parent.
- The refundable additional child tax credit when no tax was owed.
- Head of household for a single parent who was filed as single.
- The care credit for day camp or after-school care, and the care credit
  wrongly claimed on expenses already paid by a dependent care FSA.
- No Form 8962 when Form 1095-A shows advance payments.

## Over-claims to raise gently

A credit claimed above what the facts support usually means a fact differs:
a child who lived elsewhere more than half the year, a child also claimed by
another parent, a 17-year-old counted for the child tax credit, care paid
with FSA money, or investment income over the earned income credit limit.
Ask; do not accuse. An over-claim can bring a bill with interest and, for
the earned income credit and the child tax credit, a ban of 2 or 10 years
after reckless or fraudulent claims.

## If the return is already filed

A missed credit can be claimed with Form 1040-X; see `help.md` for the time
limit. The owner or the preparer files it.
