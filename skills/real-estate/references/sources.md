# Sources

Every rule and figure the skill uses, where it was read and when. All were
read on 2026-10-15. US statutes, regulations, Federal Register notices and
FBI publications are US government works; state statutes are public law;
NAR's pages are used for facts only, in this skill's own words.

## Fair housing

- 42 U.S.C. 3603(b), 3604(c), (e), (f)(3)(B), 3607(b): United States Code,
  2024 edition, govinfo.gov,
  https://www.govinfo.gov/link/uscode/42/3604?link-type=html (and /3603,
  /3607).
- 24 CFR 100.10, 100.20, 100.75: eCFR, title 24 as of 2026-10-13,
  https://www.ecfr.gov/current/title-24/section-100.75.
- HUD FHEO memorandum "Guidance Regarding Advertisements Under 804(c) of
  the Fair Housing Act", 1995-01-09. No longer on hud.gov (the address has
  answered 404 since at least March 2025); read from the Internet Archive's
  copy of the hud.gov file,
  https://web.archive.org/web/20210713025643/https://www.hud.gov/sites/documents/DOC_7784.PDF.
  Used only for examples of what reads as a preference and what does not.
- HUD, "Notification of Withdrawal of Fair Housing and Equal Opportunity
  Guidance Documents", 91 FR 17291 (2026-04-06), withdrawal effective
  2025-09-17, including the 2024-04-29 digital-platform advertising
  guidance,
  https://www.federalregister.gov/documents/2026/04/06/2026-06624/notification-of-withdrawal-of-fair-housing-and-equal-opportunity-guidance-documents.
- HUD, "Notice of the Withdrawal of OGC Guidance Documents", 91 FR 44867
  (2026-07-17), withdrawal effective 2025-09-25, including the Bostock memo,
  https://www.federalregister.gov/documents/2026/07/17/2026-14432/notice-of-the-withdrawal-of-ogc-guidance-documents.

The phrase groups in `data/fair-housing.json` are this skill's own wording.

## Texting and calling

- 47 CFR 64.1200 (a)(2), (a)(10), (a)(12), (c)(1), (c)(2), (d)(3), (e),
  (f)(5), (f)(9), (f)(15): eCFR, title 47 as of 2026-10-13,
  https://www.ecfr.gov/current/title-47/section-64.1200. The revocation text
  in (a)(10) first appears in the version dated 2025-04-11.
- Fla. Stat. 501.604 and 501.616(6) (2025),
  https://www.flsenate.gov/Laws/Statutes/2025/501.616.
- Oklahoma Telephone Solicitation Act of 2022, HB 3168 as enrolled,
  sections 4 and 5 (codified at 15 O.S. 775C.4 and 775C.5), effective
  2022-11-01,
  https://oklegislature.gov/cf_pdf/2021-22%20ENR/hB/HB3168%20ENR.PDF. The
  compiled statute site (oscn.net) did not answer on the checked date.
- RCW 80.36.390, read from the Internet Archive's copy of
  https://app.leg.wa.gov/RCW/default.aspx?cite=80.36.390 captured
  2026-10-01; the legislature's site did not answer on the checked date.

Left out: the FCC's one-to-one consent amendment, which the current text of
64.1200(f)(9) does not contain, and state laws not read at their source.

## Closing Disclosure timing

- 12 CFR 1026.2(a)(6), 1026.19(f)(1)(ii) to (iv), (f)(2): eCFR, title 12 as
  of 2026-10-13, https://www.ecfr.gov/current/title-12/section-1026.19.
- Supplement I to part 1026, comments 2(a)(6)-2 and 19(f)(1)(ii)-1 and -2,
  https://www.ecfr.gov/current/title-12/part-1026/appendix-Supplement%20I%20to%20Part%201026.
- US federal holidays: 5 U.S.C. 6103, as built into the shared core.

## Buyer agreements

- NAR, "Written Buyer Agreements 101",
  https://www.nar.realtor/the-facts/written-buyer-agreements-101 (page as
  served on 2026-10-15).
- NAR settlement FAQ, version of 2024-10-29, questions 73, 74, 77 and 84,
  https://www.nar.realtor/sites/default/files/2024-10/nar-settlement-faq-2024-10-29.pdf.

## Wire fraud

- FBI IC3, 2025 Internet Crime Report,
  https://www.ic3.gov/AnnualReport/Reports/2025_IC3Report.pdf.
- FBI IC3 public service announcement I-091124-PSA, "Business Email
  Compromise: The $55 Billion Scam" (2024-09-11),
  https://www.ic3.gov/PSA/2024/PSA240911.

## Context only

- Pied Piper's 2026 inquiry audit, as reported by Real Estate News on
  2026-10-06,
  https://www.realestatenews.com/2026/10/06/brokerages-drop-the-ball-on-most-consumer-phone-web-inquiries.
  An industry study read through a news report, not a primary source; used
  only to explain why first replies come first.

## Refreshing

The rule files cover dates to 2027-12-31. Before then, or when a source
changes, reread each source above, update the file's `checked` date and
`covers` window, and run the tests. Watch especially: HUD guidance notices
in the Federal Register, 47 CFR 64.1200 amendments, Florida, Oklahoma and
Washington telephone solicitation laws, NAR's practice rules, and the next
IC3 annual report (usually each spring).

## The command's rules and store

Its rules ship in `references/data/`, checked on 2026-10-15 and
covering 2026-01-01 to 2027-12-31; it refuses dates outside that span. It
keeps leads, consents, deals and deadlines in
`${XDG_STATE_HOME:-$HOME/.local/state}/comis-real-estate/real-estate.db`.

## The command's output

It prints compact TOON with a
`help` footer naming likely next commands; add `--json` for JSON.
