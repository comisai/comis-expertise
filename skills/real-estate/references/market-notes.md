# Market notes from the owner's MLS export

## The data

Use only an export the owner downloads from their MLS or CRM, as CSV or
XLSX. Never scrape an MLS, a portal or a listing site. The owner's MLS rules
govern how MLS data may be shared with clients and the public; ask the owner
to check them before a note goes out.

`realty market <export> [--from <date>] [--to <date>] [--area <text>]
[--out facts.txt]` reads these columns, matched by name: status, list price,
original list price, close or sold price, close date, days on market (DOM or
CDOM), square feet, and an area column (city, subdivision, zip or MLS area).
Name others with `--map sold_price="Selling Price"`.

Statuses are grouped: closed or sold; pending, under contract or contingent;
active; everything else is off market. Sold listings count only when their
close date falls in the window (`--to` defaults to today). `--area` keeps
rows whose area column contains the text.

## The numbers

| Fact | How |
| --- | --- |
| Sold listings | closed in the window |
| Median, lowest and highest sold price | of those sales |
| Median list price of sold listings | their list price |
| Median sale-to-list ratio | the median of sold price / list price, per sale |
| Median days on market (sold, active) | the export's DOM column |
| Median sold price per square foot | sold price / square feet, per sale |
| Active, pending listings | as of the export |
| Months of supply | active listings / sales per month in the window (needs `--from` and a window of a month or more) |

Medians, not averages: one large sale moves an average a lot. Small counts
swing widely; say how many sales a number rests on.

## Writing the note

- Write from the facts file only. Round only the way the facts show them.
- Say the area, the window and the source: "Example City, closed sales
  August 1 to September 30, from the MLS."
- No forecasts presented as facts, no promises about prices, and no talk
  about who lives in an area, its schools as "good" or its safety
  (`fair-housing.md`).
- Run `realty lint <note> --kind market-note --sources facts.txt`. Any
  number not in the facts is an error; any name not in them is a warning.
- Marketing texts need written consent; send market notes by email unless
  it is on file.
