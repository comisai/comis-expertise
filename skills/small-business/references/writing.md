# Writing in the owner's voice

Every reminder, reply and post goes out under the owner's name. A draft
that does not sound like them gets rewritten by hand, which wastes the work.

## The voice profile

Build it once and keep it in `voice.md` next to the store. Reuse it for
every draft, so a correction made once holds everywhere.

**Sources, best first:** 15 to 30 emails the owner sent to customers (read
through the `gmail` or `microsoft` skill only with the owner's go-ahead);
their website, newsletter or posts; three messages they paste and say they
liked.

**Capture what can be imitated:**

| Trait | Example of what to note |
| --- | --- |
| Greeting | "Hi Dana," or "Dana -" or "Good morning Dana," |
| Sign-off | exact, including first name or full name |
| Sentence length | short and clipped, or long and chatty |
| Contractions | "I'll" or "I will" |
| Exclamation marks | never, rare or often |
| Directness | the ask in line two or line six |
| Their words | what they call their own service |
| Never says | phrases absent from every sample, such as "circle back" |

"Friendly and professional" describes every business email ever written; it
is not a profile. When there are no samples and the owner declines to share
any, write plainly and say the draft is not in their voice yet.

## Handing drafts over

- **A table first,** then each draft in full: for reminders, customer,
  amount, days late, tone; for replies, the review or ticket beside it.
- **Each draft ready to copy:** subject line first for emails (`Subject:
  ...`), no notes inside the text unless they mark a gap the owner must fill.
- **Name what is missing** in one line under the table: sources that were
  not read, payments that could not be checked.
- **Ask for the decision:** send these, edit, or skip. For review replies,
  one at a time.

## The lint

`biz lint <file> --kind <kind>` reads a file, or `-` for standard input.
Errors exit 1 and must be fixed; warnings are style to weigh.

| Kind | Word limit | Also checks |
| --- | --- | --- |
| `reminder` | 150 | names an invoice, amount and date; one link |
| `review-reply` | 60 | no incentive or request to change the review, even if approved; no threats; no private details; no links; no policy citing |
| `support` | 200 | one link |
| `post` | 120 | at most three hashtags; `--limit <n>` for a platform's character limit |

Every kind fails on unfilled placeholders (`{{name}}`, `[Customer]`,
`<payment link>`, TODO), a number that passes the card-number check, a
promise of a refund, discount, credit or anything free, words that admit
fault or liability, and mentions of lawyers, courts, collection agencies,
credit reports or the police. Pass `--owner-approved` only when the owner
has approved that exact offer or step; it turns those three into warnings,
except in review replies. Warnings cover more than one exclamation mark,
all-caps words, salesy phrases ("act now", "limited time"), stock or
defensive phrases ("sorry you feel", "per our policy", "just checking in")
and em dashes.

## House style

Short sentences, plain words, one request per message. Amounts with the
currency code. Dates written out ("2 May") so no one misreads 02/05. No
capitals for emphasis. Thank people for the specific thing.

## Sources

The voice profile traits and method are adapted from Anthropic's shared
`voice-profile.md` (`small-business/shared/voice-profile.md`),
knowledge-work-plugins commit e6b5053, Apache-2.0. Changed: shortened and
tied to the `biz lint` check.
