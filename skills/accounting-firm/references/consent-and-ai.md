# Section 7216 consent and AI tools

## The rule

A tax return preparer who discloses or uses tax return information for
anything other than preparing the return, without the taxpayer's written
consent or a regulatory exception, faces a civil penalty of 250 dollars per
disclosure or use, up to 10,000 dollars a year (26 U.S.C. 6713), and a
criminal misdemeanor for a knowing or reckless one (26 U.S.C. 7216). The
amounts are higher when the disclosure is connected with identity theft.
"Tax return information" is everything the client gives the firm to prepare
a return and everything the firm derives from it.

## When no consent is needed (26 CFR 301.7216-2)

- People of the same firm, located in the United States, using or sharing
  the information to prepare the return or provide auxiliary services.
- Disclosure to another preparer or processor **located in the United
  States** to prepare or help prepare the return, "so long as the services
  provided are not substantive determinations or advice affecting the tax
  liability". A substantive determination "involves an analysis,
  interpretation, or application of the law".
- A firm lawfully practicing law or accountancy using the information for
  other legal or accounting services for the same client.

Anything leaving the United States needs consent first, including a
contractor abroad who only views data kept on a US server (301.7216-2(d),
Example 3).

## What a consent must contain

From 26 CFR 301.7216-3 and, for Form 1040 filers, Rev. Proc. 2013-14:

- the preparer's and the taxpayer's names; for a disclosure, the purpose
  and each specific recipient; for a use, the particular use; the
  information covered; the taxpayer's signature and date;
- written and signed **before** the disclosure or use; never retroactive;
- voluntary: preparing the return may not be conditioned on it, except a
  disclosure to another preparer for preparation;
- for Form 1040 filers, a separate document for each disclosure or use (it
  may be attached to the engagement letter); several disclosures may share
  one document if each is separately selectable, but disclosures and uses
  never share one;
- the **mandatory statements** of Rev. Proc. 2013-14 section 5.04, in
  order, with the TIGTA statement; the preparer may put its name where
  "we" or "our" appears;
- affirmative consent (no opt-out boxes), no blanks to fill in after
  signing, a note that the taxpayer may limit a whole-return disclosure,
  and a copy for the taxpayer at signing;
- on paper, 12-point type or larger on 8.5 by 11 inch sheets; electronically,
  a PIN of at least 5 characters, the typed name, or 5 or more characters
  the taxpayer enters;
- duration as the taxpayer chooses; one year from signing if none is given.

**SSNs abroad.** For a Form 1040 filer, a US preparer may not obtain
consent to send the SSN to a preparer outside the United States unless both
keep an adequate data protection safeguard, and the consent says so in the
wording of section 5.04(1)(e)(ii). Masking the SSN avoids the limit.

## Drafting and checking

```
firm consent draft --kind disclose --preparer "Example Tax LLC" --taxpayer "Alex Example" \
  --recipient "Example Model API" --info "your 2026 return information with the SSN masked" \
  --purpose "checking the return with an AI model hosted in the United States" --duration "December 31, 2027"
firm consent check <file> --kind disclose
```

`draft` writes the form with the statements quoted exactly from
`data/consent.json` and refuses an SSN-abroad consent without
`--safeguard`. `check` compares any consent (one the firm already uses, a
vendor's form) against the statements, their order, the authorization, the
signature line, opt-out wording and blanks. It checks the IRS wording as
written; if the firm put its name in place of "we", read those lines by eye.

## AI tools

No IRS regulation or ruling names AI tools. Reason from the rule:

1. **A model on the firm's own hardware** discloses nothing to anyone. The
   firm's own people using it are covered by 301.7216-2(c).
2. **A cloud model provider** receives whatever text it is sent. Treat it as
   a recipient. Record in the WISP where it processes data, how long it
   keeps it and whether it trains on it.
3. If the provider is outside the United States, or processes data there,
   **consent comes first**.
4. If the provider only processes, inside the United States, to help
   prepare the return, the preparer-to-processor exception may apply. If
   the tool analyzes or applies the law (it decides a position, a
   deduction, a credit), that is a substantive determination and the
   exception does not cover it. When unsure, get consent; it costs a
   signature.
5. Using return information for anything but the return (marketing, a
   newsletter, training a model) is a use that needs consent.

The decision is the owner's, with counsel where needed. Draft the consent,
the engagement-letter paragraph on AI use and the WISP provider entry; do
not decide the legal question for the firm.

Keep client data out of everything else: no client names, SSNs or figures
in web searches, task titles, other skills' trackers or messages to people
outside the engagement.
