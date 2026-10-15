# Fair housing in listings, ads and messages

## The law

The Fair Housing Act makes it unlawful to make, print or publish any
notice, statement or advertisement for the sale or rental of a dwelling that
indicates a preference, limitation or discrimination based on race, color,
religion, sex, handicap (disability), familial status or national origin
(42 U.S.C. 3604(c)). HUD's regulation covers written and oral statements,
flyers, signs and any document used in a sale, and names words, phrases,
photographs, symbols and the choice of media or audience as ways to break it
(24 CFR 100.75). The owner exemptions in the Act do not cover ads, and are
lost when an agent is used (42 U.S.C. 3603(b)). The agent who posts copy is
responsible for it, whoever drafted it.

Familial status means a household with children under 18, including a
pregnant person or one getting custody (24 CFR 100.20). State and local
laws often add classes; check the owner's state law and MLS rules.

## Describe the home, not the buyer

| Instead of | Write |
| --- | --- |
| perfect for empty nesters, ideal for retirees | single-level living, low-maintenance yard |
| great for a young family, family neighborhood | fenced yard, three bedrooms, park two blocks away |
| adults only, no children | (remove; state rules for the property only) |
| safe neighborhood, low crime | (remove; point to public crime maps if asked) |
| walking distance to St. Mary's Church | half a mile to the Main St bus stop and shops |
| exclusive, diverse or changing neighborhood | facts about the home and the lot |
| no wheelchairs, must be able to climb stairs | second-floor unit, no elevator |
| no service animals | no pets (assistance animals are not pets) |

HUD's 1995 staff memo treated these as plain descriptions of the property:
master bedroom, family room, mother-in-law suite, bachelor apartment,
walk-in closets, great view, fourth-floor walk-up, jogging trails, walk to
bus stop, quiet streets, wheelchair ramp, non-smoking, kosher meals,
apartment complex with chapel, rare find, desirable neighborhood. The check
never flags them.

## What `realty fair-housing` does

It scans text for phrase groups in `data/fair-housing.json`:

- **flag**: states a preference or limit by a protected class ("adults
  only", "no wheelchairs", "Christian home", "white neighborhood"). Remove
  it. `realty lint` treats these as errors.
- **review**: says who a home suits or describes the people in an area
  ("perfect for empty nesters", "safe neighborhood", "near the church",
  "55+"). Rewrite it to describe the home, or confirm it is lawful.

Each finding gives the sentence, why and a suggested fix. A phrase inside a
longer one already reported is not reported twice. The check finds listed
words, not meaning: a clean result does not make an ad lawful, and context
can make a neutral word a problem. Read the ad as an ordinary reader would:
HUD's 1995 memo framed the question as whether a preference is readily
apparent to an ordinary reader.

## Age and housing for older persons

Age words ("55+", "seniors", "active adult") are lawful only for housing for
older persons: a qualifying state or federal program, housing for people 62
and over, or housing for people 55 and over where at least 80 percent of
occupied units have someone 55 or older and the community publishes and
follows policies showing that intent (42 U.S.C. 3607(b)). If the owner lists
in such a community, keep the community's own wording and confirm its
status with the community in writing.

## Ad audiences

Choosing who sees a housing ad can break the rule too: selecting media or
locations that deny parts of the market information because of a protected
class (24 CFR 100.75(c)(3)). `realty fair-housing <file> --targeting
"<audience settings>"` flags age ranges, gender, parent or family settings,
religious, ethnic or language interests, excluded areas and audience-matching
tools. Target by location and the property, and use the platform's housing
ad category.

## HUD guidance that no longer applies

HUD withdrew its guidance on advertising housing through digital platforms
(issued 2024-04-29, often described as its AI advertising guidance)
effective 2025-09-17, along with other fair-housing guidance documents
(91 FR 17291, 2026-04-06). Its general counsel withdrew the memo applying
Bostock v. Clayton County to the Act effective 2025-09-25 (91 FR 44867,
2026-07-17). Do not cite either. The Act and 24 CFR 100.75 are unchanged.
HUD's 1995 advertising memo is no longer on hud.gov and is not in either
withdrawal list; it was nonbinding staff guidance, and this skill uses it
only for examples.

## In messages too

The same rule reaches replies and follow-ups. Never tell a buyer who lives
in an area, that it is good for families, or that a school or street is
"safe". Give facts the buyer can check and let the buyer decide. Talking
about who is moving into an area to prompt a sale is blockbusting
(42 U.S.C. 3604(e)).
