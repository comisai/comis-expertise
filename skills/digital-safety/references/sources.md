# Where the data comes from

`safety sources` prints each data file with its version, date, licence and
age. The snapshots are built by `tools/build-digital-safety-data.py` in the
comis-expertise repository from files downloaded by hand; that tool is not
part of this skill.

## Data files

| File | Source | Version | Licence | Taken |
| --- | --- | --- | --- | --- |
| `phishing-domains.txt` | PhishDestroy Destroylist, https://github.com/phishdestroy/destroylist | commit 4990c594b20a, Primary Live feed of 2026-11-30 | MIT | DNS-resolving curated phishing domains that use the name of a brand in `brands.json`, 6,560 of 138,875; the community feed is not included; brands' own domains and shared platforms left out |
| `twofa.json` | 2FA Directory, https://github.com/2factorauth/twofactorauth | commit db6646a1113b, 2026-11-22 | MIT | per service: name, domains, methods, custom software and hardware, setup and recovery links, notes, categories |
| `jdm.json` | jdm (justdeleteme), https://github.com/jdm-contrib/jdm | commit bcf114817b24, 2026-11-27 | MIT | per service: name, deletion link, domains, difficulty, English notes, deletion email and subject |
| `checklist.json` | Personal Security Checklist by Alicia Sykes, https://github.com/Lissy93/personal-security-checklist | commit 8b69087602f9, 2026-11-01 | CC BY 4.0 | 257 of its 258 items (point, priority, details), adapted as listed below, plus 8 Small Team items written here |
| `brands.json` | 2FA Directory and jdm entries named in each brand's `from` | as above | MIT | each brand's domains; the brand list, name tokens and a few hand-added domains are this skill's own |
| `hosts.json` | written here; counts from the PhishDestroy Destroylist snapshot | 2026-11-29 | - | shared hosting platforms, link shorteners, free mail providers |
| `rules.json` | US Code, eCFR, Federal Register, NIST, FTC | checked 2026-10-15 | US government works; text written here | dated legal rules with citations |
| `signs.json` | FTC consumer guidance | checked 2026-10-15 | US government works; text written here | scam signs; the patterns and weights are this skill's own |
| `steps.json` | FTC, US Code, eCFR, USA.gov | checked 2026-10-15 | US government works; text written here | breach and loss steps, credit bureau freeze pages |

## Changes to the checklist (CC BY 4.0)

Adapted from the Personal Security Checklist © Alicia Sykes 2020, licensed
under Creative Commons Attribution 4.0
(https://creativecommons.org/licenses/by/4.0/). Changes made here:

- every item has an id;
- "Use a Strong Password": "12+ characters" became "at least 15
  characters", the minimum NIST SP 800-63B-4 (July 2025, sec. 3.1.1.2) sets
  for a password used on its own;
- "Update Critical Passwords Periodically" was rewritten as "Change a
  Password When There Is a Sign It Leaked", because NIST SP 800-63B-4 drops
  routine changes and requires a change on evidence of compromise;
- "Tumble/ Mix Coins" was left out: coin mixing can break money-transmission
  and sanctions rules, which is outside a safety checkup;
- a Small Team section was added, written from the FTC's Cybersecurity for
  Small Business guidance.

## Official sources read on 2026-10-15

- 15 U.S.C. 1681c-1 (govinfo, USCODE-2023) and Pub. L. 115-174, sec. 301.
- 15 U.S.C. 8403 (govinfo, USCODE-2023).
- 12 CFR 1005.6, 1026.12 and 1026.13 (eCFR versioner, current to 2026-10-13).
- 91 FR 6507 (February 12, 2026) and 91 FR 12318 (March 13, 2026), through
  the Federal Register API and govinfo.
- NIST SP 800-63B-4 (pages.nist.gov/800-63-4/sp800-63b.html; CSRC lists it
  as published July 2025).
- FTC consumer pages named in `signs.json` and `steps.json`, and the FTC's
  Cybersecurity for Small Business page.
- USA.gov, How to place or lift a security freeze (updated November 13,
  2025).
- Have I Been Pwned API v3 documentation.

## Refreshing

The phishing snapshot ages fastest: phishing hosts live for hours or days.
`safety sources` marks it stale after 45 days and the other snapshots after
200 days. Refresh the phishing list monthly.

1. Download `dns/active_domains.txt` and `LICENSE` from
   https://github.com/phishdestroy/destroylist at a named commit. Check the
   licence is still MIT. Use that Primary Live file only. Do not use
   `community/blocklist.txt`: that feed aggregates OpenPhish and other lists
   whose terms do not allow a copy to be shipped here.
2. Make fresh shallow checkouts of twofactorauth and jdm; check their
   licences are still MIT.
3. Download `personal-security-checklist.yml` and `LICENSE` at a named
   commit; check the licence is still CC BY 4.0. The tool stops if an item
   it changes has moved or been reworded; review `CHANGES` in the tool then.
4. Run the tool with the paths, commits and dates, then the tests.
5. Re-read every rule in `rules.json` at its source, update `checked`, and
   move `covers.until` only as far as the rules are known to hold. Watch
   the Federal Register for a new FTC negative option rule.
