# Property-tax appeal: is it worth filing?

An assessment appeal argues that the county's value for the home is higher
than its market value (or out of line with similar homes). Rules, forms,
evidence and deadlines belong to each county and state; this skill carries
none of them. What it carries is a method for the owner's own decision: is
there a case on the sales the owner can show, and roughly what is it worth?
The method is in `data/appeal.json`, adapted from three MIT-licensed tools
built for King County, Washington and Cook County, Illinois (see
`references/sources.md`).

## 1. The notice and the deadline

From the assessment notice, take:

- the assessed value, and the market value if the notice prints one;
- the assessment level (ratio) if the county assesses at a share of market
  value; otherwise 1;
- the valuation date (often January 1 of the assessment year);
- the appeal deadline or the rule ("within 60 days of the notice date"),
  and where and how to file.

Run `home deadline --from <notice date> --days <n> --label "<year>
appeal"` (`--business` or `--months` if the notice counts that way,
`--roll` if the county moves a weekend deadline). If the notice and the
county's website disagree, the earlier date is the safe one. A missed
deadline usually ends the appeal for that year; say so plainly.

## 2. Gathering sales

The owner gathers 5 to 8 recent open-market sales of similar homes nearby,
from the county's sales records, the assessor's site or listings they can
see. Never invent a sale or fill a missing field with a guess. Put them in
a CSV:

```
label,sale_date,price,sqft,year_built,beds,baths,lot_sqft,distance_mi,sale_type,buyer,seller,prior_sale_date,assessed
12 Example St,2026-03-10,410000,1850,1995,3,2,6000,0.3,,,,,405000
```

- `sale_type`: blank or `arms-length` for an open-market sale; otherwise
  what it was (`foreclosure`, `estate`, `family`, `short sale`, `auction`,
  `quitclaim`...). Those are left out.
- `buyer` and `seller` when known: a shared family name leaves the sale
  out; a company, bank or trust raises a flag.
- `prior_sale_date` when known: a resale within a year raises a flag.
- `assessed`: the sale home's own assessed value, when the owner has it,
  for the uniformity check.

## 3. Screening (`home comps`)

| Test | Rule | Effect |
| --- | --- | --- |
| Open market | not a family, estate, bank, short, auction, court, government, quitclaim, partial, trade, gift or multi-parcel sale; price at least $10,000; buyer and seller not sharing a family name | left out |
| Time | within 18 months of the valuation date | left out beyond; flagged beyond 12 months |
| Size | living area within 20% | left out beyond; flagged beyond 10% |
| Age | year built within 15 years | flagged |
| Distance | within half a mile (`--radius`) | flagged |
| Parties | company, bank or trust; resale within a year | flagged |
| Outlier | price per square foot far from the other sales (five or more sales) | left out |

Fewer than three usable sales is no case.

## 4. Adjusting and valuing

Each sale is adjusted toward the home: a bigger, newer or better sale
comes down, a smaller or older one goes up. The owner supplies the rates
they can support (`--time-pct` monthly market change, `--per-sqft`,
`--per-year`, `--per-bed`, `--per-bath`, `--per-lot-sqft`). An adjustment
without a rate is not made, and the output lists it under `not_adjusted`:
unknown never counts as zero. Rates should come from the local market
(paired sales, a local appraiser, the assessor's own published rates), not
from another county.

The command reports:

- the median adjusted sale and a weighted average (sales needing smaller
  adjustments count more);
- a price-per-square-foot value (median time-adjusted price per square
  foot times the home's size), used as the central value when no
  `--per-sqft` rate is given;
- a low-end opinion: the average of the lower half of the adjusted prices,
  rounded to $1,000. This is the figure an owner might ask for; argue only
  as low as the sales support.

## 5. The decision

- **go**: the central value is below the market value the assessment
  implies (assessed value divided by the ratio, or the notice's market
  value) by at least 5% (`--threshold`), on at least three usable sales.
- **borderline**: below, but by less than the threshold. Effort, a hearing
  and the chance of a review that finds a higher value may not be worth it.
- **no-go**: the sales support the assessment, or there are too few of
  them. Say so plainly and stop; never build a case the sales do not
  support.

With `--tax-rate` (percent of assessed value) or `--mill-rate` (per
$1,000), the command estimates the yearly tax change before exemptions,
caps and levy changes. Say it is an estimate.

**Uniformity.** When the sales carry their own assessed values, the output
compares the home's assessed value per square foot with theirs, and names
sales assessed above their own sale price. Some jurisdictions hear a
uniformity argument; check the county's rules before relying on it.

## 6. The appeal

- Evidence boards weigh: comparable sales, a professional appraisal,
  photos and contractor bids for defects, and corrections to the property
  record (wrong square footage, bedroom or bathroom count, lot size,
  condition). A record error is often the simplest win; ask the owner to
  check the county's record of the home first.
- Not evidence of value: the size of the tax bill or its increase, the
  owner's hardship, or a neighbor's assessment on its own.
- Include every sale that is genuinely comparable, including one that sold
  high; explain the differences instead of hiding it.
- The owner keeps paying the tax bill on time while the appeal is pending.

Draft the statement from `references/letters.md`, run `home lint <file>
--kind appeal --sources <comps file>`, and give the owner the statement,
the sales table and the deadline. The owner files it.

## When to bring in a professional

A licensed appraiser for a high-value home or a contested hearing; a
property-tax attorney or a reputable firm for a commercial property or an
appeal beyond the county board. Some firms charge a share of the savings;
the owner can weigh that against doing it themselves.
