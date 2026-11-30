# Where the facts come from

`dating sources` prints each data file with its checked date and the
window of dates it covers. Every fact below was read at its own page on
2026-10-15. Nothing is copied: US government works are restated in this
skill's words, and apps' and services' pages are cited as facts.

## Data files

| File | What | Sources | Licence |
| --- | --- | --- | --- |
| `scam-signs.json` | romance-scam and safety signs, with weights and English patterns | FTC, FBI IC3, Tinder safety tips, Pub. L. 119-12, DOJ OVW | US government works restated; patterns and weights are this skill's own |
| `help.json` | contacts and laws by country and topic | the pages below | facts, cited |

Both use the dated rule format: each entry has an `id`, `in_force_from` /
`in_force_until`, and a `source` with `cite` and `url`; the file has a
`checked` date and a `covers` window (2026-10-01 to 2027-06-30) outside
which the command refuses to answer.

## US government

- FTC, What To Know About Romance Scams (August 2022),
  https://consumer.ftc.gov/articles/what-know-about-romance-scams: never
  send money or gifts to someone not met in person; lies about living
  abroad, oil rigs, military, international organizations; requests by
  wire, gift card, payment app and crypto; reverse image search; report at
  ReportFraud.ftc.gov and to the app.
- FTC Data Spotlight, Romance scammers' favorite lies exposed (February 9,
  2023), https://www.ftc.gov/news-events/data-visualizations/data-spotlight/2023/02/romance-scammers-favorite-lies-exposed:
  anyone who asks for crypto, gift card numbers or a wire is a scammer; a
  fee to receive a package is a scam; moves to WhatsApp, Google Chat or
  Telegram; talk to friends and family; reverse image search.
- FBI IC3 public service announcements, https://www.ic3.gov/PSA:
  I-090221-PSA (September 2, 2021, sextortion begins on dating apps);
  I-031423-PSA (March 14, 2023, crypto investment schemes);
  I-060523-PSA (June 5, 2023, manipulated images and sextortion; paying
  guarantees nothing; Take It Down);
  I-042624-PSA (April 26, 2024, dating "verification" schemes);
  I-120324-PSA (December 3, 2024, generative AI in fraud, including fake
  video);
  I-081325-PSA (August 13, 2025, fake recovery firms);
  I-061526-PSA (June 15, 2026, cash couriers; love bombing defined);
  I-081026-PSA (August 10, 2026, stolen intimate images; ncii.ic3.gov;
  takeitdown.ftc.gov).
- TAKE IT DOWN Act, Public Law 119-12, 139 Stat. 55 (S. 146), approved May
  19, 2025, https://www.govinfo.gov/content/pkg/PLAW-119publ12/html/PLAW-119publ12.htm.
  Congress.gov refused automated reads (HTTP 403); the GPO text is the
  enacted law.
- FTC, TakeItDown.ftc.gov, https://takeitdown.ftc.gov/: reports of
  platforms that do not remove an intimate image within 48 hours.
- US DOJ Office on Violence Against Women: Sexual Assault (updated August
  25, 2025), https://www.justice.gov/ovw/sexual-assault (911; RAINN
  800-656-4673 and chat); Domestic Violence (updated January 22, 2025),
  https://www.justice.gov/ovw/domestic-violence (Hotline 800-799-7233,
  TTY 800-787-3224). RAINN's own site refused automated reads.

## Services

- 988 Lifeline, Get Help, https://988lifeline.org/get-help/.
- The National Domestic Violence Hotline, https://www.thehotline.org/
  (text START to 88788).
- NCMEC CyberTipline, https://www.missingkids.org/gethelpnow/cybertipline
  (1-800-843-5678, report.cybertip.org); Take It Down,
  https://takeitdown.ncmec.org/.
- StopNCII.org, https://stopncii.org/ (adults 18+ when the image was
  taken; operated by the Revenge Porn Helpline, part of SWGfL).
- Revenge Porn Helpline (UK), https://revengepornhelpline.org.uk/.

## UK and EU

- GOV.UK, Domestic abuse: how to get help (updated April 29, 2025),
  https://www.gov.uk/guidance/domestic-abuse-how-to-get-help, read
  through the GOV.UK content API.
- NHS, Where to get urgent help for mental health (reviewed April 26,
  2023),
  https://www.nhs.uk/nhs-services/mental-health-services/where-to-get-urgent-help-for-mental-health/.
- UK Government, Stop! Think Fraud: Reporting fraud,
  https://stopthinkfraud.campaign.gov.uk/reporting-fraud/.
- European Commission, 112: the EU's emergency phone number,
  https://digital-strategy.ec.europa.eu/en/policies/112.

## Dating apps (facts cited, not copied)

- Tinder, Safety tips, https://policies.tinder.com/safety/intl/en/.
- Tinder, Terms of Use (US, effective March 5, 2026),
  https://policies.tinder.com/terms/us/en/: users at least 18; no
  misrepresenting identity, age or employment; no soliciting money; no
  robots or crawlers; no spreading others' personal information.
- Hinge, Terms of Service (effective August 25, 2025),
  https://hinge.co/terms: users at least 18.
- Bumble, Safety, https://bumble.com/en/safety: photo verification, video
  chat, general occupation, photos at places you frequent.

## Left out

- App bio and prompt length limits: not shipped. They change without
  notice; the owner reads them on the app's edit screen.
- State laws on intimate images, stalking or dating: not checked at their
  sources, so not stated.
- UK and EU laws: not checked, not stated.

## Refreshing

Contacts and guidance change. Before 2027-06-30, reread each page above,
update `checked`, the entries and `covers`, and rerun the tests.

## The command, its data and its store

The command is `scripts/dating` in this skill's folder, the folder that
holds this file. Run it by that full path. It prints compact TOON with a
`help` footer; add `--json` for JSON. It reads no network. Its data ships
in `references/data/`, checked on 2026-10-15 and covering 2026-10-01 to
2027-06-30; it refuses other dates. It keeps match notes in
`${XDG_STATE_HOME:-$HOME/.local/state}/comis-dating/dating.db`.
