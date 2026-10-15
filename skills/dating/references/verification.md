# Verification without surveillance

The owner may want to know a match is real and honest. That is fair. It
is checked with what the match chose to share, and with the match's own
cooperation, never by investigating them.

## Allowed

- **What they told you.** Does their story (job, city, family, why they
  can or cannot meet) stay the same over time? Notes with `--kind story`
  keep it in one place; `dating verify` lists them.
- **A live video call.** On the app's own video feature if it has one.
  Someone who always has a reason not to video call is a known scam sign
  (Tinder safety tips). Live video can be faked with AI (FBI IC3,
  I-120324-PSA, December 3, 2024), so it helps but proves nothing alone.
- **The app's own verification.** Many apps offer photo or ID verification
  badges (Bumble lists Photo Verification and ID Verification).
- **The owner's own reverse image search of a photo the match sent them.**
  The FTC suggests a reverse image search of a romance contact's profile
  pictures: if the photo appears under another name or the details do not
  match, it is a scam. The owner runs it themselves (for example Google
  Lens, Bing Visual Search or TinEye), on a photo the match sent or put on
  their dating profile, for one purpose only: to see whether the photo was
  stolen. Treat any other name or account it turns up as a sign of a
  stolen photo, not as a lead to follow.
- **Asking.** A real person can answer a plain question on the app.

## Never

The skill refuses, and the owner should not ask it to:

- identify a person from a photo, a face, a username, a phone number or an
  email;
- search a match's name, number or handle on search engines, social media,
  people-search or background-check sites, or reverse phone lookups;
- use face recognition or face-search services;
- find where a match lives or works, their car, their family, their exes
  or their friends;
- read a match's social accounts, even public ones, to learn things they
  did not tell the owner;
- sign in to an app or make an account to look at someone.

Tinder's terms (effective March 5, 2026) also forbid robots, crawlers and
other automated means of retrieving or indexing its service, and spreading
another person's personal information without permission.

## The checklist

```sh
dating verify --match 3 --set video=yes --set photos=clean --set story=consistent
```

| Item | Answers | A red flag |
| --- | --- | --- |
| video | yes, no, declined | declined |
| met | yes, no | |
| photos | clean, other-name, not-run | other-name |
| name | matches, differs, unsure | differs |
| story | consistent, changed, unsure | changed |
| money | none, asked | asked |
| badge | yes, no, unknown | |
| off-app | no, yes | yes |

`dating scam --match` records `money=asked` itself when a conversation
asks for money. A clean list is not proof of who someone is; red flags are
a reason to slow down and run `dating scam`.
