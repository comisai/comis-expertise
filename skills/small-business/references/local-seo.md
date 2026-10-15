# Being found locally

The honest promise: make sure search engines and assistants can reach the
business's pages, read them, and get its facts right. Nobody can promise a
ranking or make an assistant recommend a business, and anyone selling that
is selling nothing. Local results depend on how relevant the business is to
the search, how far it is from the searcher, and how well known it is; the
owner controls the first and part of the third.

## The run

1. Ask which pages matter: the home page, one page per service, one per
   location, the contact page.
2. Run `biz seo <https-address>` on each. The command reads the page once
   through the Gate. If the Gate refuses, or the page needs a sign-in, ask
   the owner to save the page source and run `biz seo <address> --file
   <page.html>`.
3. Go through the business profile and directory listings with the owner,
   who opens them. You never sign in.
4. Report the five fixes that matter most, in order, with the effort each
   takes. Everything else goes in an appendix. No overall score: a single
   number hides which fix matters.

## Fix order for most small sites

1. The page tells search engines not to index it (`noindex`): high impact,
   minutes to fix.
2. Wrong or conflicting facts: two phone numbers, old hours, a moved address.
3. No LocalBusiness structured data, or data that disagrees with the page.
4. No business profile claimed, or one with wrong hours or category.
5. Titles, descriptions and headings that do not say the service and town.
6. Thin pages that do not answer what customers ask: price range, service
   area, hours, what is included.

## The business profile

Google's guidelines for representing a business on Google, read 2026-10-15
at https://support.google.com/business/answer/3038177:

- **Name:** "Your name should reflect your business's real-world name."
  Adding unnecessary information, such as services, taglines or a town, is
  not permitted.
- **Address:** a real location. "P.O. boxes or mailboxes located at remote
  locations aren't acceptable." "If you're a service-area business, you
  should hide your business address from customers"; a plumber working from
  home removes the home address.
- **Phone:** a local number where possible, "under the direct control of the
  business".
- **Hours:** the regular customer-facing hours, plus special hours for
  holidays.
- **One profile per business and location:** never a second profile for the
  same place, or one for each town served.

Also: the most specific accurate primary category; a factual description
without promotions; real photos of the outside, inside, team and work, with
permission from anyone shown; replies to reviews (see `reviews.md`).

Draft profile changes as a table for the owner to make:

| Field | Now | Proposed | Why |
| --- | --- | --- | --- |
| Name | Example Plumbing - Best Plumber Springfield | Example Plumbing | the real-world name only |

## Name, address, phone everywhere

Keep one record of the public facts: name, address (or service area), phone,
hours, website. Check the website footer and contact page, the structured
data, the business profile and the main directories against it. Mismatches
send customers to old numbers and confuse search engines.

| Listing | Address | Shows | Correct record | Fix | Checked |
| --- | --- | --- | --- | --- | --- |

Compare meaning, not punctuation: "St" for "Street" is fine; an old phone,
an old address or a duplicate listing is not. A home-based business keeps
its address private: use listings that allow a hidden address, or skip
those that require one. Fix and merge existing listings before adding new
ones; a few accurate listings customers use beat many low-quality ones.

## Structured data

LocalBusiness markup in JSON-LD states the facts in a form machines read. It
must match what the page shows.

From Google's local business structured data documentation, read 2026-10-15
at https://developers.google.com/search/docs/appearance/structured-data/local-business:

- required: `name` and `address`;
- recommended: `aggregateRating`, `department`, `geo` (latitude and
  longitude, "at least 5 decimal places"), `menu`,
  `openingHoursSpecification`, `priceRange` ("shorter than 100
  characters"), `review`, `servesCuisine`, `telephone` (with the country and
  area code) and `url`.

Use the most specific schema.org type: `Plumber`, not `LocalBusiness`;
`LegalService`, not the deprecated `Attorney`. The types `biz seo` knows are
in `references/data/local-business-types.json`. A service-area business that hides its
address cannot meet the address requirement; say so rather than inventing an
address, and never list service towns as branches. Markup reviews of the
business written by the business itself do not earn review stars.

A minimal block for a plumber:

```json
{
  "@context": "https://schema.org",
  "@type": "Plumber",
  "name": "Example Plumbing",
  "url": "https://www.example.com/",
  "telephone": "+1-555-555-0142",
  "address": {"@type": "PostalAddress", "streetAddress": "12 Main Street",
              "addressLocality": "Springfield", "postalCode": "12345", "addressCountry": "US"},
  "geo": {"@type": "GeoCoordinates", "latitude": 40.12345, "longitude": -75.12345},
  "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
    "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"], "opens": "08:00", "closes": "17:00"}]
}
```

Every value comes from the owner. Test the deployed page with a rich result
testing tool; valid markup still does not guarantee any display or ranking.

## What `biz seo` checks

| Check | Fails or warns when | Fix |
| --- | --- | --- |
| title | missing (fail); generic such as "Home"; longer than about 60 characters | the service, the town, the business name |
| meta description | missing; longer than about 155 characters | one plain sentence a person would click |
| h1 | none (fail); more than one | one heading saying what the page is |
| heading order | a level skipped, such as h2 to h4 | nest headings by meaning, not looks |
| indexing | `noindex` in meta robots (fail); `nofollow` | remove it unless the page should be hidden |
| mobile viewport | no meta viewport (fail); zoom blocked | `width=device-width, initial-scale=1` |
| canonical | missing, several, or pointing to another site | one canonical to the page itself |
| language | no `lang` on `<html>` | `lang="en"` or the page's language |
| image alt text | images with no alt attribute | describe the image; `alt=""` for decoration |
| structured data | a JSON-LD block does not parse (fail) | fix the syntax |
| LocalBusiness schema | none; generic or deprecated type | the specific type, from the owner's facts |
| schema name and address | no name (fail); no street address | add them, or explain a hidden address |
| schema details | telephone, url, hours or geo missing; geo under 5 decimals; no country code | fill from the owner's facts |
| name, address, phone match | schema phone not on the page (fail); name or address not in the page text | one record everywhere |
| phone numbers | more than one number in the page text | keep one, or label each |
| click to call | no `tel:` link | link the phone number |
| text in the HTML | under 150 words in the raw page | the page may build its text with scripts |

The 60 and 155 character marks are guides, not rules: Google says there is
no length limit for titles or descriptions, but it shortens long ones to fit
the screen (https://developers.google.com/search/docs/appearance/title-link
and .../snippet, read 2026-10-15).

Not checked: `robots.txt`, the sitemap, page speed, text built by scripts,
links between pages, the business profile and listings. Say so in the
report, and use the browser with the owner for anything that needs a
sign-in.

## Pages for services and places

One useful page per real service and per real customer-facing location.
A service-area page says it is a service area and describes real coverage,
call-out terms and local work; it never shows a fake street address. A page
per town is worth it only with something real to say about that town. If
swapping the town name leaves the page making as much sense, it is a doorway
page, which Google's spam policies count against a site.

Never hide text, write instructions to assistants into a page, or stuff a
business name with keywords. If the owner asks, decline in one line and say
why.

## Sources

The audit order, impact-and-effort ranking, five-fix report, no-score rule
and honest framing are adapted from Anthropic's `seo-ai-visibility` skill
(`small-business/skills/seo-ai-visibility/reference/audit_checklist.md` and
`gotchas.md`), knowledge-work-plugins commit e6b5053, Apache-2.0; changed:
shortened, tied to `biz seo`. The field-level profile review, citation
cleanup table, hidden-address and service-area rules and the structured data
cautions are adapted from marketingskills
(`skills/seo-audit/references/local-seo*.md`),
https://github.com/coreyhaines31/marketingskills, commit 55ff469, MIT. The
page checks (title, description, headings, canonical, image alt text,
JSON-LD with `@graph`, name-address-phone comparison between markup and page,
deprecated types, geo precision, `tel:` links) follow claude-seo's
`scripts/parse_html.py` and `skills/seo-local/SKILL.md`,
https://github.com/AgriciDaniel/claude-seo, commit 4b99de2, MIT, rewritten
for the standard library.
