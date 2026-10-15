# The security checkup

`safety checkup` builds a checklist for the owner from the Personal
Security Checklist by Alicia Sykes (CC BY 4.0), corrected to NIST SP
800-63B-4, plus Small Team items from the FTC's guidance for small
businesses. Progress lives in the store, so the checkup can run over weeks.

## Personalizing it

| Flag | Values | Effect |
| --- | --- | --- |
| `--devices` | iphone, android, mac, windows, linux, chromebook | adds Mobile Devices and Personal Computers only when the owner has them |
| `--uses` | social, smart-home, crypto | Social Media and Smart Home sections, and the crypto storage item; without the flag, Social Media is in |
| `--team` | people sharing work accounts, counting the owner | 2 or more adds the Small Team section |
| `--level` | essential, optional, advanced | essential first; widen when those are done |

The flags are saved; later runs reuse them. `--all` lists every item in
the plan with its status, `--section <name>` narrows the list.

## Pacing

Three to five items a session works better than a wall of tasks. Start
with Authentication: a password manager, unique passwords and two-factor
sign-in on email and money accounts stop most account takeovers. Mark
items the owner chooses not to do as `skipped`, not `done`.

## Passwords (NIST SP 800-63B-4)

The checklist's password advice follows NIST SP 800-63B-4 (July 2025),
which overrides the original checklist where they differ:

- At least 15 characters for a password used on its own; a long passphrase
  of several words works. (The original checklist said 12.)
- Unique for every account, generated and kept by a password manager.
- No need for character-mix rules or routine changes. Change a password
  when there is a sign it leaked, and everywhere it was reused.
- Good sites allow long passwords, paste and password managers, check new
  passwords against breach lists, and do not use password hints or
  security questions. Where a site still asks security questions, store
  made-up answers in the password manager.

`safety rules --topic passwords` prints these with the citation.

## Two-factor sign-in

`safety 2fa <service>` shows what a service offers, from the 2FA Directory.
Rank the methods for the owner:

1. **Security key or passkey.** Resists phishing: a fake site cannot reuse
   it. NIST counts these as phishing-resistant.
2. **Authenticator app codes** or the service's own app. Good, but a typed
   code can be relayed by a fake site.
3. **Email codes.** Only as strong as the email account.
4. **Text or call codes.** NIST's one restricted method, open to SIM swaps;
   still far better than a password alone.

Remind the owner to save the backup or recovery codes somewhere safe (the
password manager or on paper), because losing the second factor can lock
them out. The directory lists recovery pages where it has them. Passkey
support is tracked in a separate Passkeys Directory that this skill does
not ship.

The directory changes daily and can be wrong; the service's own security
settings page wins. A service with no two-factor gets a long, unique
password and, where offered, sign-in alerts.

## The account list

`safety track <name> --twofa on|off|unavailable --action keep|cancel|delete`
builds a list of the owner's accounts: where they are and what to do with
them. `safety accounts --todo` lists only what needs action. It never holds
passwords, codes or security answers; notes that look like secrets are
refused.

## Small teams

The Small Team items cover what the FTC's Cybersecurity for Small Business
guidance (September 2025) stresses: two-factor for everyone, sharing logins
only through the password manager, removing access the day someone leaves,
updates and backups, the office router, encryption, staff training, and a
short breach plan. For a team, the owner decides who does what; the skill
drafts the short written plan or the checklist for staff.

## Credit

Checklist items are adapted from the Personal Security Checklist by Alicia
Sykes, https://github.com/Lissy93/personal-security-checklist, licensed
under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Changes:
ids added, the password length raised to 15 characters, the periodic
password change item rewritten to follow NIST SP 800-63B-4, the coin-mixing
item left out, and Small Team items added. `safety item <id>` shows each item's source and any change.
