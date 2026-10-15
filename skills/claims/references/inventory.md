# Documenting the loss

A claim is only as good as its proof. The goal is a list an adjuster can
check line by line, backed by photos and records, with totals that add up.

## Photo and video log

1. Before moving anything, film a slow walk-through of every room, saying
   the room's name aloud. Then photograph each room from the doorway, each
   wall, the ceiling and the floor.
2. Close-ups: the damage itself, water lines on walls, model and serial
   labels on appliances and electronics, brand labels on furniture and
   clothing.
3. Outside: the roof, siding, windows, fences, sheds, vehicles and trees.
4. Keep original files with their dates. Do not edit them; make copies for
   any markup.
5. Log each file: `claim photo add <n> --room <room> --file <name> --taken
   <date>`. `claim photos <n>` lists rooms with inventory lines but no
   photos.

## Room-by-room inventory

Walk the home room by room, then closets, drawers, cabinets, the garage,
the attic, the basement, sheds and the yard. People forget ordinary things:
food, cleaning supplies, linens, light bulbs, tools, holiday decorations.

For each line record:

| Column | What to write |
| --- | --- |
| room | where it was |
| description | brand, model, size, material, color |
| qty | how many identical items |
| unit_cost | today's price to replace one with like kind and quality |
| acv | only if the insurer gave an actual cash value for the line |
| purchased | purchase date, or the year if that is all you know |
| proof | receipt, photo, statement (bank or card statement), appraisal or none |
| photos | file names that show it |

`claim template inventory` prints the columns and a room list; `claim item
import <n> <file.csv>` loads a spreadsheet saved as CSV (common header
names such as item, quantity and cost are understood); `claim item add`
adds one line. `claim items <n>` gives totals by room, the share of value
with proof, and the lines that still have no value.

California: after a total loss of a primary home tied to a state of
emergency, the insurer must accept a reasonable inventory form of the
owner's own and groupings by category (for example "clothing, 40 items")
where listing each item is impractical, and must offer an advance on
contents without an itemized list (`claim clock --state CA --emergency`).

## Proof of value

Good proof, from strongest: receipts and invoices; bank and card statements;
online order histories (most stores keep years of them); photos or video
showing the item; manuals, boxes and warranty cards; appraisals for jewelry,
art and collectibles; and the owner's sworn statement when nothing else
exists. Replacement prices come from current listings for the same or a
comparable item; save a link or screenshot for each.

## Additional living expenses

Log every cost of living away from home with what the same need cost before
the loss: `claim ale add <n> --on <date> --category lodging --amount <n>
--normal <n> --receipt`. Categories: lodging, meals, mileage, laundry,
storage, utilities, pets, moving, furniture-rental, other. Coverage pays the
increase over normal costs, so "normal" matters: restaurant meals against
usual groceries, a longer commute against the usual one. `claim ale list
<n>` gives totals by category and month and, with `--ale-limit` set on the
claim, what is left under the policy limit. Keep every receipt.

California: for a state-of-emergency loss, living-expense coverage runs at
least 24 months with extensions for delays beyond the owner's control, and
after a total loss the insurer must advance at least four months on request
(rules ca-ale-emergency and ca-ale-advance).

## Totals

Every total the command prints is exact to the cent: line totals are unit
cost times quantity, room and claim totals are their sums, and the expense
total is spent minus normal costs. `claim export <n> --out <file>` writes
the inventory as CSV with a total row for the owner to review and send.
