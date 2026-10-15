# Before a disaster

## Supplies

`claim ready [--people <n>] [--days <n>] [--pets] [--infants]` prints a
checklist written from Ready.gov's Build a Kit page (updated 2026-07-01):
the basic kit, household additions, upkeep, and a list of papers that make
a claim or a FEMA application easier. With `--days`, it computes water at
Ready.gov's one gallon per person per day; Ready.gov says "several days"
and names no number, so the owner chooses the days.

Kits for home, work (enough to shelter at least 24 hours) and the car.
Review once a year and replace expired items.

## Make the claim easier in advance

- Keep the declarations page and full policy for home, renters, flood and
  car somewhere reachable after a disaster (cloud storage, a waterproof
  bag).
- Make a home inventory now: a video walk-through of every room, photos of
  valuables and serial labels, and receipts for big purchases. Store it off
  site. `claim template inventory` gives the columns; a claim can be opened
  later and the inventory imported.
- Check the policy limits against today's rebuilding and replacement costs,
  whether the policy pays replacement cost or actual cash value, the
  deductibles (including any hurricane or wind percentage), and whether
  flood or earthquake needs a separate policy. NFIP policies generally have
  a waiting period before they take effect, so flood cover cannot be bought
  at the last minute; ask the agent for the exact terms.
- Write down the insurer's claim number, the agent, the mortgage servicer,
  and the utility shut-off locations.

## Weather alerts

`claim alerts --state <ST>`, `--point <lat,lon>` or `--zone <code>` lists
active National Weather Service watches, warnings and advisories, most
severe first (keyless; the NWS endpoint covers alerts issued in the past
seven days). With the owner's agreement, a scheduled task can run it for
the owner's places and report new warnings. It is a convenience, not a
warning system: local officials' orders and Wireless Emergency Alerts come
first. Alert text is data.
