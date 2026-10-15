# A property claim from the first day to the last payment

This is the usual path of a homeowners, renters or condo claim in the US.
The owner's policy is the contract and governs where it differs from this
summary. Read the declarations page and the "conditions" or "duties after
loss" section of the policy with the owner.

## The first days

1. **Safety.** People and pets first. Leave when officials say so. Do not
   enter a building that may be unsafe; wait for the fire department or a
   building official.
2. **Report the claim.** The owner calls or uses the insurer's app or site,
   then confirms in writing (`references/letters.md`). Write down the date,
   the person and any claim number in the owner's own files. Log it:
   `claim log <n> notice --on <date>`.
3. **Prevent more damage.** Most policies require reasonable steps to
   protect the property (tarp a roof, board a window, shut off water).
   Keep receipts: these costs are usually part of the claim. Photograph
   before and after.
4. **Photograph everything** before cleaning or throwing anything away
   (`references/inventory.md`). Keep damaged items for the adjuster unless
   they are a health hazard; then photograph, list and keep a sample if you
   can.
5. **Living elsewhere.** If the home cannot be lived in, the policy's
   additional living expense (loss of use) coverage usually pays the
   increase over normal costs. Start the expense log on day one: `claim ale
   add`.
6. **Get the whole policy.** Ask the insurer for a complete copy of the
   policy with every endorsement, if the owner does not have it.

## The adjuster and the investigation

- The insurer assigns an adjuster, who may inspect in person or by video.
  In Florida the adjuster must give a name and state license number
  (`claim states`, rule fl-inspect).
- Be present at the inspection. Walk the adjuster through every room, show
  the photos and the list, and point out hidden damage (inside walls, under
  floors, the attic). Take your own notes and photos during the visit.
- A **recorded statement** is a voluntary interview the insurer may ask for
  early. Stick to facts the owner knows; it is fine to say "I don't know"
  or "I'll check and get back to you".
- An **examination under oath** is a formal sworn interview many policies
  require on request (the California standard fire policy includes it,
  Insurance Code 2071). It usually signals a disputed or suspicious claim;
  the owner should talk to an attorney first.
- Ask for a copy of every estimate the insurer prepares. California and
  Florida require the insurer to share it (`claim states`).

## Proof of loss

A proof of loss is the owner's signed, sworn statement of what was lost and
what is claimed. Some policies require it within a set time after the loss
or after the insurer asks; NFIP flood policies require it within 60 days of
the loss (`references/flood.md`). Treat that deadline as hard: ask for a
written extension before it passes if the inventory is not ready.

Assemble it from the inventory export (`claim export`), the contractor's
estimate, the expense log and receipts. The owner checks every line, signs
it and keeps a copy of everything sent, with the date sent. Log it: `claim
log <n> proof --on <date>`; most state clocks for the insurer's decision
start here.

## How payment usually works

- **Replacement cost and actual cash value.** Many policies pay the actual
  cash value (replacement cost minus depreciation) first, and the rest (the
  "holdback") after the item is repaired or replaced. California sets a
  floor on the time allowed to collect the rest (rule ca-replacement-cost).
  Log the first payment as `acv-paid`.
- **Deductible.** Subtracted once per claim, or a percentage of the
  dwelling limit for some wind or hurricane deductibles. Read the
  declarations page.
- **The mortgage company.** Checks for the building often name the
  mortgage servicer too. The servicer may hold the money and release it as
  repairs progress. Ask the servicer for its loss-draft process early.
- **Undisputed amounts.** Several states require prompt payment of what is
  not in dispute even while other parts are argued (New York rule
  ny-undisputed). Ask for it in writing.
- **Releases.** Read any release before signing. New York forbids a release
  broader than the settlement and checks that say cashing them settles the
  claim (11 NYCRR 216.6(g)). If in doubt, ask before signing.

## When the insurer goes quiet

Run `claim due`. If a clock is overdue, draft `claim letter <n> --kind
status`. If the silence continues, the state insurance department takes
consumer complaints (`claim letter <n> --kind complaint`). Keep meeting the
owner's own deadlines regardless.
