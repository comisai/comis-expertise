# Rate card and media kit

A rate card stops underpricing and makes every reply faster: brands ask for
one first, and a creator who has one answers with numbers instead of a
guess. The card is built from the owner's own audience numbers and a price
per thousand views (CPM) that the owner chooses. The skill holds no market
rates, and you never present a number as "the going rate".

## Building it

```text
creator rates --file <analytics export> --last 10 --cpm 20-35
creator rates --views 12000,9500,30000,15000,11000 --cpm 20-35
creator rates --from-log --cpm 20-35
```

- **Views.** From an analytics export (CSV, TSV or `.xlsx`; the command finds
  a column named views, plays, downloads, streams, opens, impressions or
  reach, or takes `--column`), from a list, or from the stats logged on past
  deliverables. With `--last N` and a date column, it uses the N most recent
  items. It skips a "Total" row. Use one comparable format at a time: long
  videos, or Shorts, or newsletter issues, not a mix.
- **Median, not mean.** One viral video should not set the price, so the
  base uses the median; the mean, lowest and highest are shown for context.
- **Base.** median views / 1,000 x CPM, as a low and a high from the CPM
  range.
- **Add-ons,** each a percentage of the base the owner chooses:
  - `--usage-pct P --usage-months M`: content use beyond the post itself,
    per month;
  - `--whitelist-pct P --whitelist-months M`: the brand running the content
    as paid ads, per month;
  - `--exclusivity-pct P --exclusivity-months M`: staying away from
    competitors, per month;
  - `--rush-pct P`: a short turnaround, once.
- **Quote.** The total, rounded to whole currency units. `--save --label
  "<deliverable>"` stores it; `creator rates` shows the saved card; the
  lowest saved quote (or `creator setup --floor`) is the floor `creator
  screen` uses to spot low offers.

## Choosing the CPM

The CPM is the owner's decision, from the owner's evidence:

- past deals: fee / views at a comparable point x 1,000;
- offers the owner turned down as too low, and ones accepted happily;
- what the owner needs a deliverable to earn for the work it takes.

If the owner has no history, compute two or three CPMs side by side and let
the owner pick. Never fill in a CPM yourself.

For a newsletter, use opens or sends per issue; for a podcast, the downloads
per episode the host reports over a fixed window. Say which number the card
uses, since brands compare like with like.

## What brands value (turned around for the creator)

A brand-side playbook (marketingskills `influencer-marketing`) tells brands
to ask for the creator's rate card first, to treat the right to run creator
content as paid ads (commonly for 3 to 6 months) as one of their most
valuable clauses, to expect exclusivity to cost more, to allow one review
round, to prefer a flat fee plus commission, and to judge results by cost
per qualified outcome. So:

- have a card ready before the next inquiry;
- price paid usage and exclusivity per month, never free;
- include one or two revision rounds and price extra ones;
- when a brand offers commission, keep a cash floor and treat commission as
  upside;
- share results after a campaign (`stats` on the deliverable); it sells the
  next deal.

## The media kit

A one- or two-page document the owner sends with the card. It holds:

- who the creator is and what the channel covers, in two sentences;
- audience numbers from the owner's exports, each with its date and
  platform (followers, median views per item, newsletter opens, podcast
  downloads);
- audience facts from the platform's analytics (top countries, age range),
  only as the platform reports them;
- past partners and results, with the brands' permission where the
  contract requires it;
- formats offered and either the rates or "rates on request";
- contact details.

Every number in the kit comes from an export or a log, dated. Never round
up, project growth, or count followers the owner cannot show. Buying
followers or views to inflate a kit is unlawful (16 CFR 465.8).

## Sources

The brand-side points above are adapted from the `influencer-marketing`
skill in marketingskills (https://github.com/coreyhaines31/marketingskills,
commit 55ff469422c3, MIT), turned around for the creator; its rate ranges
are not used. The calculation, add-ons and media kit list are this skill's
own. Fake indicators of influence: 16 CFR 465.8,
https://www.ecfr.gov/current/title-16/chapter-I/subchapter-D/part-465.
