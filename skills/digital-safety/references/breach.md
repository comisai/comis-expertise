# Breaches, takeovers and losses

`safety breach <kind>` lists the steps for one situation, each with its
source, and the legal clocks that apply. `--save` tracks it as an
incident. The owner does every step: the skill never signs in, never
changes a password and never calls a bank.

## Kinds

| Kind | When |
| --- | --- |
| `breach` | a service the owner uses announced a data breach |
| `takeover` | someone got into an account |
| `email` | someone got into the email account; this adds forwarding rules, sent mail and password resets |
| `identity` | someone used the owner's identity or Social Security number |
| `card` | charges or transfers the owner did not make; add `--paid-by credit-card` or `debit-card` |
| `device` | a scammer had remote access to a computer or phone |
| `paid` | the owner paid a scammer; `--paid-by` credit-card, debit-card, bank-transfer, gift-card, wire, payment-app, crypto or cash |

## Order matters

1. **Stop the money.** For `card` and `paid`, the first call is to the card
   issuer, bank, gift card company, wire service, payment app or crypto
   exchange, today. Use the number on the card or in the app, never one
   from the scammer's message.
2. **Take back the accounts.** Start from a device the owner trusts:
   update its security software and scan it. Then the email account, the
   password manager and money accounts, then the rest. Change the
   password, sign out other sessions, turn on two-factor, check recovery
   email and phone.
3. **Close the doors left open.** Forwarding rules, unknown devices,
   linked apps, payment methods, and the same password elsewhere.
4. **Protect credit.** A freeze at all three bureaus is free and lasts until
   lifted; a fraud alert at one bureau reaches the others.
5. **Report.** ReportFraud.ftc.gov, IC3 for internet crime, and
   IdentityTheft.gov for identity theft, which builds a recovery plan.

## Legal clocks

The command computes these from `--learned` (the day the owner learned of
a lost or stolen card or PIN) and `--statement` (the day the statement
showing the charge was sent):

| Clock | Rule |
| --- | --- |
| Tell the bank about a lost or stolen debit card or PIN within 2 business days: liability up to $50, then up to $500 | 12 CFR 1005.6(b)(1)-(2) |
| Report an unauthorized transfer on a bank statement within 60 days of the statement being sent | 12 CFR 1005.6(b)(3) |
| A written billing-error notice must reach the credit card issuer within 60 days of the first statement showing it | 12 CFR 1026.13(b) |
| Unauthorized credit card use: liability at most $50 | 12 CFR 1026.12(b) |

These protect against transfers and charges the owner did not make.
Payments the owner made because a scammer tricked them are generally not
"unauthorized"; the bank or app may still help, so ask. Business days skip
weekends and US federal holidays. Act well before any date: these are
outer limits, and the bank's own terms may be kinder. For a large loss or a
refusal, a consumer lawyer or the state attorney general can advise.

## Credit freeze and fraud alerts

- A freeze stops new credit in the owner's name. Each bureau must place it
  free within 1 business day of an online or phone request (3 by mail) and
  lift it within 1 hour (3 business days by mail). The owner places it at
  each of Equifax, Experian and TransUnion; `safety breach identity` prints
  their freeze pages.
- An initial fraud alert lasts at least a year and one bureau passes it to
  the others. An extended alert, with an identity theft report, lasts 7
  years. With an alert, each bureau must offer a free copy of the file.

Source: 15 U.S.C. 1681c-1, and the FTC's What To Know About Credit Freezes
and Fraud Alerts (August 2025). Bureau freeze pages: USA.gov (updated
November 13, 2025).

## Is a password in breach data?

**Best:** the password manager's own breach or "exposed passwords" report,
which checks on the owner's device. The owner then tells you only the
account names, and you build the change list with `safety track`.

**Pwned Passwords**, through `safety pwned`, is the alternative. It never
takes a password. The owner computes the SHA-1 hash of the password on
their own device, with a tool they trust and with the password never typed
into a chat, a message or this conversation. Then either:

- `safety pwned --sha1 <40 hex characters>`: only the first five
  characters leave the worker (the k-anonymity range API); the rest is
  compared locally, never stored or printed. The worker does see the full
  hash, which for a weak password can be cracked, so prefer the next way.
- `safety pwned --prefix <first 5 characters> --out <file>`: only the five
  characters are given to the worker. The command saves the range of
  matching hashes (with padding removed) to the file, and the owner
  searches it on their own device for the other 35 characters.

A hit means the password is in known breach data: stop using it
everywhere. A miss proves nothing about strength. The check is one HTTPS
GET to `api.pwnedpasswords.com/range/<prefix>` with an `Add-Padding`
header; it needs no key and has no attribution requirement.

## Have I Been Pwned breach search (owner option)

Searching which breaches an email address appears in needs a paid Have I
Been Pwned subscription key, sent in the `hibp-api-key` header. This skill
does not call it and does not need it. If the owner wants it, the owner
buys the key, and the Comis owner adds it as a Gate service that fills that
header; the skill never holds the key. The free alternative is the owner
checking haveibeenpwned.com in their own browser and signing up for its
alerts. Breach data from HIBP is licensed CC BY 4.0 and must name Have I
Been Pwned with a link wherever it is shown.

## Sources

FTC: What To Do if You Were Scammed (June 2026); How To Recover Your
Hacked Email or Social Media Account (August 2023); What To Know About
Credit Freezes and Fraud Alerts (August 2025). 15 U.S.C. 1681c-1; 12 CFR
1005.6; 12 CFR 1026.12 and 1026.13 (read at eCFR, current to 2026-10-13).
Have I Been Pwned API v3 documentation (read 2026-10-15). Step sources are
in `data/steps.json`; steps with no official source are labelled as this
skill's practice.
