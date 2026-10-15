# Letters

Every letter `debt letter` drafts is a Consumer Financial Protection Bureau
sample letter, a US government work in the public domain. The CFPB says
its sample letters are not legal advice. The templates are in
`data/letters.json` with their source links.

## Which letter

| Kind | CFPB title | Use it when the owner wants to |
| --- | --- | --- |
| `dispute` | "Tell me more about this debt" | ask for proof and treat the debt as disputed; best sent within the validation period |
| `not-mine` | "This is not my debt" | say they are not responsible, and ask for documents or no further contact |
| `stop` | "Stop contacting me" | stop contact; `--dispute` adds the dispute paragraph |
| `lawyer` | "Only contact my lawyer" | send all contact to their lawyer (`--lawyer "<contact details>"`) |
| `contact` | "Here's how to contact me" | limit how and when (`--contact-at "<how and when>"`; `--employer-prohibits`) |
| `bureau` | "Credit report dispute" | correct an item with Equifax, Experian or TransUnion |
| `furnisher` | "Dispute information provided for your credit report" | correct an item with the company that reported it |

The choice is the owner's. Explain what each letter does, using the CFPB's
own background notes below, and let the owner pick.

- The `dispute` letter's optional paragraph (`--ask-settlement`) asks
  whether the collector will accept less. Include it only if the owner asks.
- Stopping contact does not cancel the debt. The collector could still sue
  or report it, and the CFPB notes the owner may want information first.
- Limiting contact too much can make it harder to work something out; the
  CFPB says phone calls are sometimes the easiest way to make a deal.
- If the owner may be past the state time limit, avoid any words that admit
  the debt or promise payment; the CFPB suggests talking to a lawyer before
  paying a debt that may be past it.

## Filling it

- Facts come from the collector's notice, the credit report or the owner:
  the date and way the collector made contact, how it described the debt,
  the account or reference number, the address for disputes.
- `--address` and `--to-address` take lines separated by `|`.
- Unknown fields stay as `{{ field }}`; `debt lint` blocks the draft until
  every one is filled. If the owner has no account number, use the
  collector's reference number from the notice.
- Bureau and furnisher letters list each item with `--item "account=...;
  source=...; type=...; dates=...; why=..."`. The CFPB's example reasons are
  in `data/letters.json` (`dispute_reasons`); use one only if it is true.
- The bureau letter leaves a blank line for the date of birth, written by
  hand. The CFPB lists the Social Security number as optional; never put it
  in a draft. The skill ships no bureau mailing addresses because they
  change: use the address printed on the owner's report or the bureau's
  mail-dispute page (`data/credit.json`, `bureau-dispute-pages`).
- A dispute sent to a furnisher must go to its address for disputes: the
  one on the report, one it gave in writing, or else any business address
  (12 CFR 1022.43(c)). A furnisher may ignore a dispute prepared by a credit
  repair organization (1022.43(b)(2)); the owner writes and sends their own.

## Before it goes

1. `debt lint <file> --kind <kind> --sources <notice or report> <owner
   notes>`. Errors (unfilled fields, a Social Security or card number, a
   statement over 100 words) must be fixed. Warnings (numbers or names the
   sources do not show, words that admit the debt, legal conclusions) go to
   the owner to decide.
2. The owner reads, signs and sends it. The CFPB suggests certified mail or
   another method that shows when it was received, and keeping a copy. For
   bureau and furnisher letters, send copies of documents, not originals,
   and a copy of the report with the items circled.
3. Log it when the owner says it is sent: `debt track log <debt> letter
   --on <date> --type <type>`, or `bureau-dispute` / `furnisher-dispute`
   with `--received` once delivery is confirmed.

## What changed from the CFPB text

The bracketed blanks became named fields; the phone-or-mail choice became
a field; optional paragraphs became flags; one missing word was restored in
the contact letter ("in any other way"); the CFPB's instructions moved into
this file. The wording is otherwise the CFPB's.

## Sources

- CFPB, sample letters for responding to debt collectors (five letters),
  linked from "What should I do when a debt collector contacts me?":
  https://www.consumerfinance.gov/ask-cfpb/what-should-i-do-when-a-debt-collector-contacts-me-en-1695/
- CFPB, Sample letter: Credit report dispute (September 2016):
  https://files.consumerfinance.gov/f/documents/092016_cfpb__CreditReportingSampleLetter.pdf
- CFPB, Sample letter: Dispute information provided for your credit report
  (September 2016):
  https://files.consumerfinance.gov/f/documents/092016_cfpb_FurnisherSampleLetter.pdf
