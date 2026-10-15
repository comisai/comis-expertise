# Disclosure

Every sponsored, gifted or affiliate post needs a disclosure the audience
cannot miss. The FTC can hold the creator, the brand and any agency liable
when it is missing. The platforms add their own settings on top: paid
promotion labels, AI labels and, on YouTube, a made-for-kids setting on
every upload. This file summarizes the US rules the `creator disclose`
command checks. FTC guidance is a work of the US Government and free to
quote.

## When a disclosure is needed

A material connection must be disclosed when the audience would not expect
it and it could affect how much they trust the post: payment, free or
discounted products (even unrelated ones, even with no post required, even
if returned later), early access, a chance at a prize, commission on sales,
or a business, family or personal relationship (16 CFR 255.5(a); FTC, What
People Are Asking). Each post needs its own disclosure. US law applies to a
post made abroad when US consumers will foreseeably see it (FTC, Disclosures
101).

## Wording

| Works | Avoid |
| --- | --- |
| "Ad:" or "#ad" at the start | "sp", "spon", "collab" |
| "Sponsored", "Advertisement" | "thanks" or "ambassador" on its own |
| "Paid partnership with Acme" | "#partner", "#comped", "#hosted" |
| "Thanks to Acme for the free product" | "Gifted" alone, with no brand |
| "AcmePartner", "Acme Ambassador" where space is tight | "affiliate link" alone, "commissionable link" |
| "Paid link" right next to an affiliate link | a "buy now" button as the only signal |

Disclose in the same language as the post (FTC, Disclosures 101; What People
Are Asking).

## Placement by format

- **Captions and posts:** at the start, before any "more" cut, not mixed into
  a group of hashtags. A disclosure only on the profile page, or only after
  "more", is not clear and conspicuous (16 CFR 255.0(g)(9)).
- **Video:** in the video itself, not only in the description; spoken and on
  screen, near the beginning, and more than once in a long video
  (16 CFR 255.0(f); What People Are Asking).
- **Short video:** the same as video, spoken and on screen at the start, plus
  the caption.
- **Live streams:** repeat it during the stream or keep it on screen.
- **Stories:** over the image, large enough and long enough to read.
- **Podcasts:** an obviously commercial host read needs no payment
  disclosure, but the host may say "I use it" only if true, and a social post
  about the same product needs its own disclosure (16 CFR 255.5(b)(12)).
- **Blogs and newsletters:** near the top, before the first product link,
  and "paid link" by each affiliate link (16 CFR 255.5(b)(11)).
- **Comments and "Disclosure" buttons** are easy to avoid and do not count.

A platform's own label helps, but do not rely on it alone; responsibility
stays with the creator and the brand (Disclosures 101; What People Are
Asking).

## Honest content

- The owner may only describe experience they actually had, and must have
  been a real user when saying "I use this" (16 CFR 255.1(c); Disclosures
  101). Pass `--used no` when they have not used it; the command then fails
  first-person use claims.
- A paid creator cannot call a product great after finding it terrible.
- Health, money and results claims ("cures", "clinically proven", "lose 10
  pounds", "guaranteed income") need the brand's proof; endorsers can be
  liable for claims beyond their own experience (16 CFR 255.1(e)).
- Advertising aimed at children gets special scrutiny (16 CFR 255.6).

## Fake engagement and fake reviews

Since 21 October 2024 the FTC's rule on consumer reviews and testimonials
makes it unlawful for anyone to buy or sell fake followers, subscribers,
views, likes, shares or comments (from bots, fake or hijacked accounts) to
misrepresent influence for a commercial purpose (16 CFR 465.8), and bans
fake reviews and reviews paid for on condition of a positive or negative
sentiment (16 CFR 465.2 and 465.4). Knowing violations can bring civil
penalties of up to $53,088 per violation (16 CFR 1.98(d), the amount in the
eCFR on 2026-10-01; it is adjusted for inflation). Refuse any request to buy
engagement, run engagement pods sold as a service, or write reviews for
people who do not exist.

## Platform settings

`creator disclose` lists the settings for the platform with a value: `on`,
`off`, `decide` (the owner judges, for example affiliate-only posts), or a
question still to answer. The owner sets them; you never do.

**YouTube**

- *Paid promotion* ("Yes, my video includes branded content", under Show
  more in the upload details) for branded content, sponsorships,
  endorsements and other commercial relationships. It adds a label at the
  start of the video. (YouTube Help 154235.)
- *AI use* (altered or synthetic content, in the upload's attributes) for
  realistic content made or changed with AI: AI music, realistic AI footage
  of real places or people, or making a real person appear to say or do
  something they did not. Not needed for beauty or lighting filters,
  captions, idea generation, cloning the creator's own voice for voice-overs
  or dubs, or AI help with an outline, script or thumbnail. Repeated failure
  to disclose can bring a forced label, removal or a YouTube Partner Program
  suspension. (YouTube Help 14328491.)
- *Audience* ("made for kids" yes or no) on every video, under YouTube's
  agreement with the FTC and COPPA. The subject, child actors and whether it
  is advertised to children all count. YouTube gives no legal advice; when
  unsure, the owner asks a lawyer. (YouTube Help 9528076.)

**Instagram**

- *Paid partnership* label, tagging up to two brand partners.
- *AI* self-disclosure label for AI-made content.
(Meta for Developers, Instagram content publishing.)

**TikTok**

- *Content disclosure*: "Branded content" (labeled "Paid partnership") when
  promoting another brand; "Your brand" (labeled "Promotional content") when
  promoting the creator's own business. Branded content cannot be set to
  private. (TikTok for Developers, Content Sharing Guidelines.)
- *AI-generated content* label ("Creator labeled as AI-generated").

Answer the AI question before upload: does the content show a realistic
person, event or scene made or changed with AI, or use AI music? Pass the
answer with `--ai` (`none`, `minor`, `realistic-person`, `altered-event`,
`synthetic-scene`, `ai-music`).

## Sponsored blog posts

- Mark paid and affiliate links `rel="sponsored"` (or `rel="nofollow"`).
  Google treats links bought or sold for ranking as link spam unless they
  carry one of these. (Google Search Central, Qualify your outbound links;
  Spam policies.) `creator disclose` checks the `<a>` tags of an HTML draft.
- Show first-hand experience: the owner's own photos, tests, results and
  process. It is what makes a review trustworthy to readers and search
  engines alike, and it keeps the post honest under 16 CFR 255.1.
- Third-party content published mainly to borrow a site's search ranking
  breaks Google's site reputation abuse policy; advertorials written for
  readers are fine. A blog that hosts a brand's own articles should keep
  real editorial control over them.

## Outside the United States

The skill checks US rules and the platforms' settings. Other countries have
their own advertising and consumer rules; say the skill has no verified data
for them and suggest the owner check the national regulator.

## Sources

- 16 CFR Part 255, Guides Concerning Use of Endorsements and Testimonials in
  Advertising (88 FR 48092, 26 July 2023),
  https://www.ecfr.gov/current/title-16/chapter-I/subchapter-B/part-255
- FTC, Disclosures 101 for Social Media Influencers (November 2019),
  https://www.ftc.gov/business-guidance/resources/disclosures-101-social-media-influencers
- FTC, FTC's Endorsement Guides: What People Are Asking, read 2026-10-15,
  https://www.ftc.gov/business-guidance/resources/ftcs-endorsement-guides-what-people-are-asking
- 16 CFR Part 465, Rule on the Use of Consumer Reviews and Testimonials
  (89 FR 68034, 22 August 2024, effective 21 October 2024),
  https://www.ecfr.gov/current/title-16/chapter-I/subchapter-D/part-465
- 16 CFR 1.98, https://www.ecfr.gov/current/title-16/chapter-I/subchapter-A/part-1/subpart-L/section-1.98
- YouTube Help answers 154235, 14328491 and 9528076, read 2026-10-15,
  https://support.google.com/youtube/answer/154235
- Meta for Developers, Instagram Platform content publishing, read
  2026-10-15, https://developers.facebook.com/docs/instagram-platform/content-publishing
- TikTok for Developers, Content Sharing Guidelines and Direct Post
  reference, read 2026-10-15, https://developers.tiktok.com/doc/content-sharing-guidelines
- Google Search Central, Qualify your outbound links (updated 2025-12-10)
  and Spam policies (updated 2026-08-28),
  https://developers.google.com/search/docs/crawling-indexing/qualify-outbound-links
- The first-hand experience and third-party content points follow the
  `seo-content` and `seo-plan` skills of claude-seo
  (https://github.com/AgriciDaniel/claude-seo, commit 4b99de2f7de7, MIT),
  rewritten for creators' sponsored posts.
