# Sources and refreshing

Every rule with legal or money effect sits in a dated file in `data/`, with
its source. The command refuses dates outside each file's `covers` window.
All primary sources below were read on 2026-10-15.

## Data files

| File | Holds | Covers | Refresh |
| --- | --- | --- | --- |
| `data/tax.json` | estimated tax dates and rules, self-employment tax rates, wage bases, Form 1099 thresholds | tax years 2025 to 2027 (figures only where published: wage bases 2025 and 2026, Form 1099-NEC threshold 2025 and 2026) | each January: add the new wage base from the new Form 1040-ES, the inflation-adjusted Form 1099-NEC threshold from Publication 1099 or IRS.gov/InflationAdjustment, the IRS's published due dates to `published`, then extend `covers` |
| `data/disclosure.json` | FTC endorsement and review rules, the FTC civil penalty, platform disclosure and AI settings, Google's paid-link rule | posting dates 2025-01-01 to 2027-06-30 | re-read every platform help page and the eCFR before extending; check 16 CFR 1.98 each January for the new penalty |
| `data/scams.json` | sponsorship scam signals and patterns | no date window | add patterns when new campaigns are reported; cite the report |
| `data/contract-checklist.json` | contract clauses, risky wording, questions and counters | no date window | written for this skill |

`checked` in each file is the date the sources were last read.

## Primary sources

US Government works carry no copyright (17 U.S.C. 105) and are quoted or
summarized freely.

- 16 CFR Part 255 (88 FR 48092, 26 July 2023), eCFR text as of 2026-10-01:
  https://www.ecfr.gov/current/title-16/chapter-I/subchapter-B/part-255
- 16 CFR Part 465 (89 FR 68034, 22 August 2024, effective 21 October 2024),
  eCFR text as of 2026-10-01: https://www.ecfr.gov/current/title-16/chapter-I/subchapter-D/part-465
- 16 CFR 1.98(d): https://www.ecfr.gov/current/title-16/chapter-I/subchapter-A/part-1/subpart-L/section-1.98
- FTC, Disclosures 101 for Social Media Influencers (November 2019):
  https://www.ftc.gov/business-guidance/resources/disclosures-101-social-media-influencers
- FTC, FTC's Endorsement Guides: What People Are Asking:
  https://www.ftc.gov/business-guidance/resources/ftcs-endorsement-guides-what-people-are-asking
- FTC Consumer Advice, How To Spot, Avoid, and Report Fake Check Scams
  (June 2025): https://consumer.ftc.gov/articles/how-spot-avoid-and-report-fake-check-scams
- Federal Register API for the effective dates:
  https://www.federalregister.gov/documents/2024/08/22/2024-18519/trade-regulation-rule-on-the-use-of-consumer-reviews-and-testimonials
  and https://www.federalregister.gov/documents/2023/07/26/2023-14795/guides-concerning-the-use-of-endorsements-and-testimonials-in-advertising
- IRS Form 1040-ES (2026): https://www.irs.gov/pub/irs-pdf/f1040es.pdf
- IRS Form 1040-ES (2025): https://www.irs.gov/pub/irs-prior/f1040es--2025.pdf
- IRS, Estimated taxes: https://www.irs.gov/businesses/small-businesses-self-employed/estimated-taxes
- IRS, Self-employment tax: https://www.irs.gov/businesses/small-businesses-self-employed/self-employment-tax-social-security-and-medicare-taxes
- IRS Publication 1099 (2026): https://www.irs.gov/pub/irs-pdf/p1099.pdf
- Instructions for Forms 1099-MISC and 1099-NEC (Rev. December 2026):
  https://www.irs.gov/pub/irs-pdf/i1099mec.pdf
- IRS, Understanding your Form 1099-K: https://www.irs.gov/businesses/understanding-your-form-1099-k
- IRS Fact Sheet FS-2026-07 (March 2026):
  https://www.irs.gov/newsroom/the-working-families-tax-cuts-what-gig-economy-workers-should-know
- 26 U.S.C. 7503: https://www.law.cornell.edu/uscode/text/26/7503
- D.C. Code 1-612.02: https://code.dccouncil.gov/us/dc/council/code/sections/1-612.02

## Platform and industry sources

Facts only, summarized in this skill's words.

- Google Threat Analysis Group, Phishing campaign targets YouTube creators
  with cookie theft malware (20 October 2021):
  https://blog.google/threat-analysis-group/phishing-campaign-targets-youtube-creators-cookie-theft-malware/
- YouTube Help 154235 (branded content disclosure), 14328491 (GenAI
  disclosure), 9528076 (made for kids): https://support.google.com/youtube/
- Meta for Developers, Instagram Platform content publishing:
  https://developers.facebook.com/docs/instagram-platform/content-publishing
- TikTok for Developers, Content Sharing Guidelines and Direct Post
  reference: https://developers.tiktok.com/doc/content-sharing-guidelines
- Google Search Central, Qualify your outbound links and Spam policies:
  https://developers.google.com/search/docs/crawling-indexing/qualify-outbound-links

## Adapted open-source material

- marketingskills (https://github.com/coreyhaines31/marketingskills), commit
  55ff469422c3, MIT: brand-side deal guidance from `influencer-marketing`,
  turned around for creators (`rates.md`, `contracts.md`), and the writing
  habits from `social` (`inbox.md`).
- claude-seo (https://github.com/AgriciDaniel/claude-seo), commit
  4b99de2f7de7, MIT: first-hand experience and third-party content points
  for sponsored blog posts (`disclosure.md`).
- Anthropic knowledge-work-plugins
  (https://github.com/anthropics/knowledge-work-plugins), commit
  e6b505348c39, Apache-2.0, through this repository's `small-business`
  skill: the one-reminder-per-payer rule and the reminder contents
  (`deals.md`, `creator chase`), rewritten for brand deals.

## Left out

- The 2027 social security wage base and 2027 Form 1099-NEC threshold: not
  published by the IRS on 2026-10-15 (the SSA site refused automated reads).
- Market rate benchmarks: no survey-based source exists; the brand-side
  ranges in marketingskills are negotiation anchors, not data.
- EU, UK and other national influencer rules, and the EU AI Act's
  disclosure timing: not verified at a primary source here.
- Instagram's and TikTok's in-app wording for each step: their help pages
  did not render for automated reads; the settings come from their
  developer documentation.

## Data coverage and where the record lives

| File | Read it when |
| --- | --- |
| `references/data/*.json` | the dated rules, scam signals and contract checklist the command reads |

Its rules ship in `references/data/`, checked on 2026-10-15:
US federal tax figures for tax years 2025 and 2026 (payment dates through
tax year 2027) and disclosure rules for posting dates from 2025-01-01 to
2027-06-30. It refuses dates outside those spans. It keeps the record in
`${XDG_STATE_HOME:-$HOME/.local/state}/comis-creator-office/creator-office.db`.

## The command's output

It prints compact TOON with a
`help` footer naming likely next commands; add `--json` for JSON.
