# Texting and calling: consent, opt-outs, quiet hours

`realty check <lead> --channel text|call|email [--marketing] [--at <time>]`
answers one question: may this message go now? `realty lint --kind text
--lead <lead>` runs the same checks on a draft. The rules are in
`data/texting.json` with their sources. This is a pre-send check, not legal
advice; the owner's broker or a lawyer answers whether a program of texts
is lawful.

## Consent, per lead

Record consent from the lead's own act, and say how:

```
realty consent <lead> --channel text --kind express --how "Zillow inquiry with phone, 2026-10-14"
realty consent <lead> --channel text --kind written --how "signed opt-in on example.com/optin, 2026-10-15"
realty consent <lead> --channel text --kind revoked --how "replied STOP 2026-10-16"
realty consent <lead> --channel call --kind dnc           # on the national registry, from your scrub
```

- **express**: the lead gave the number and asked to be contacted, such as
  an inquiry form or a text to the owner. It covers replies to the lead's
  own question.
- **written**: prior express written consent, a signed agreement
  (electronic signatures count) that names the number and clearly says the
  person agrees to marketing messages and need not agree to buy anything
  (47 CFR 64.1200(f)(9)). Marketing texts need it: the federal rule
  requires it for marketing sent with an autodialer, and whether a texting
  tool is one is a legal question, so the check asks for it for every
  marketing text.
- **revoked**: the lead asked to stop.

A text needs express or written consent on file. A call does not; the
check warns that a live, hand-dialed call is outside the consent rule while
an autodialed or prerecorded one is not.

## Opt-outs

Since 2025-04-11 a person may revoke consent by any reasonable means. A
reply of stop, quit, end, revoke, opt out, cancel or unsubscribe always
counts, and other words count when a reasonable person would read them as
"stop". The sender must honor it within 10 business days at most and may
not insist on one way to opt out. One confirmation text with no marketing
is allowed, presumed fine within five minutes (47 CFR 64.1200(a)(10),
(a)(12)).

Record any of these at once. The check treats a revocation by text as
stopping calls too, the safe reading of "may not send additional robocalls
and robotexts". A later signed consent on the same channel restores it. An
email unsubscribe is recorded with `--channel email`.

## Quiet hours and frequency

The check converts the send time to the lead's time zone (`realty lead set
<lead> --timezone America/Chicago`, or the owner's from `realty setup`) and
uses the lead's state, or the owner's.

| Where | Allowed, recipient's local time | Source |
| --- | --- | --- |
| Everywhere | 8 a.m. to 9 p.m. | 47 CFR 64.1200(c)(1), (e) |
| Florida | 8 a.m. to 8 p.m.; at most 3 calls or texts in 24 hours on the same subject | Fla. Stat. 501.616(6) |
| Oklahoma | 8 a.m. to 8 p.m.; at most 3 in 24 hours on the same subject | 15 O.S. 775C.4 |
| Washington | 8 a.m. to 8 p.m. | RCW 80.36.390(8) |

These limits are written for telephone solicitations. Washington's law
does not count a call made in response to the person's own inquiry, and
federal law does not count one made with the person's invitation or under
an established business relationship. The check applies the hours to every
text and call anyway: it is the safe habit, and a reply to an inquiry can
still be read as a solicitation. Other states have their own laws that this
file does not list; check yours.

## The Do Not Call registry

No telephone solicitation to a number on the national registry, unless the
person invited it or there is an established business relationship: an
inquiry within the last three months, or a purchase or transaction within
the last 18 months (47 CFR 64.1200(c)(2), (f)(5), (f)(15)). A request to the
owner not to call ends that relationship. For a number marked `dnc`, the
check refuses a marketing text or call unless written consent is on file or
the inquiry is under three months old. The owner scrubs lists against the
registry with their own account; the skill cannot.

## What the check does not cover

The owner's texting provider's registration rules, state laws not listed
here, call recording laws, and email marketing law. When in doubt, the
owner asks the broker.

## What `realty check` refuses

It refuses
without recorded consent, after an opt-out, outside quiet hours in the
lead's time zone and past state limits.
