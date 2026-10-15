# Writing cold email

Write like a real person sending one email to one person. If it sounds like
a pitch when read aloud, start again. The goal of a cold email is a reply,
not a sale.

## What comes first

Deliverability beats list quality, and list quality beats copy. A perfect
email to an unverified address, or from a domain that lands in spam, earns
nothing. The rules in `compliance.md` override every style rule here.

## Hard rules

`sales lint` blocks these:

- a fake `Re:` or `Fwd:` subject, or any hint of a conversation that did not
  happen;
- spam phrases and AI tells such as "click here", "act now", "limited time",
  "hope this finds you well", "picture this", "game-changer";
- unrendered merge tags such as `{{first_name}}`;
- more than one link, any HTML, a subject over 90 characters or a body over
  220 words;
- a recipient whose address is not verified (risky only when the owner
  allows it).

## Style rules

`sales lint` warns on most of these; fix them unless there is a reason.

- **Short.** Email 1 under 75 words, email 2 under 75, email 3 under 40.
- **One point.** One observation, one idea, one question. Never a feature
  list.
- **About them.** Start with them, never with "I" or "We". Do not name the
  product in email 1.
- **Plain text.** No bullets, bold, italics or headings. No exclamation
  marks. No em dashes; use a period or a comma.
- **One question.** Exactly one question or call to action per email.
- **No links in email 1.** At most one link across the sequence, and only
  when it is the point.
- **No weak openers.** Not "I'd love to", "just wanted to", "reaching out
  because", "just following up", "I know you're busy", "quick question",
  "worth a quick look?".
- **No hype or spam words.** Not "free", "guarantee", "discount", "urgent",
  "leverage", "seamless", "unlock", "elevate", "revolutionize". No all-caps
  words.
- **No fake warmth.** Not "you've clearly built something real" or "solid
  reputation". An observation beats a compliment.

## Why replies happen

Build every email on exactly one of these:

1. **Recognition.** You name a problem they live with, specifically. "Your
   booking page sends people to a phone line after 5pm" beats "businesses
   struggle with leads".
2. **A real curiosity gap.** You know something they would want to know,
   and you deliver it when they reply. Never invent one.
3. **An easy yes.** The ask costs less than deleting: "is this on your radar
   at all?" beats "do you have 30 minutes on Thursday?".
4. **True peer proof.** A named, public peer did something relevant. Only
   if it is true and public.

An offer that is useful whether or not they buy (a short teardown, a
relevant finding) usually earns more replies than a meeting request.

## The three-email sequence

Space the emails several days apart and stop after the third. Each takes a
new angle and usually a new subject. Never write "following up".

**Email 1: the observation.** One line about something specific to them,
one line linking it to a problem, one question. No product name.

```text
Subject: evening bookings

Ann, the booking page sends people to a phone number after 5pm, and the
voicemail is full.

How are evening requests handled today?
```

**Email 2: the angle.** A different problem, stated plainly. One fact that
makes it real, if you have a true one. One line on how the owner's product
solves that exact thing. One direct question.

```text
Subject: missed calls

Most clinics your size lose a few new patients a week to calls nobody
picks up after hours.

The owner's product answers those calls and books them into the calendar
you already use. Is that a gap for you, or is it handled?
```

**Email 3: the close.** Short and respectful. No pitch, no guilt.

```text
Subject: closing the loop

Ann, sounds like the timing isn't right. If evening calls become a
priority, I'm around.
```

A bad close still pitches ("you're probably losing 10 leads a month") or
fakes rapport ("hope storm season treats you well").

## Subject lines

- Lowercase, two to five words, no prospect name, never "quick question".
- Looks like an internal email: `evening bookings`, `missed calls`,
  `example co website`, `one thing`.
- `re:` only on a real earlier email in the same thread.

## Personalization

Good: their service, their market, something visible on their site, a
challenge their industry faces now. Bad: "companies like yours", "as a
VP of Marketing", empty flattery, anything you cannot point to.

Every specific must be true. A wrong specific is worse than an honest
general observation.

## Tone

Conversational and direct, like a peer. Short sentences and simple words.
Executives get even shorter emails. Technical roles get the specific
problem without emotion. Small business owners get warmth without a sales
voice.

## Several campaigns

When the owner wants more than one campaign, each must differ in angle,
tone, length and structure, not only in the pain point named.

## Before handing a draft over

1. Could a real person have written it?
2. Is there exactly one idea and one question?
3. Is every fact true and traceable to a signal, a page or the product
   notes?
4. Is the subject honest and the sender the owner's real identity?
5. Does `sales lint` pass?

If any answer is no, rewrite it.
