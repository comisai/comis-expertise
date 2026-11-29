# Workflows

The daily run and the step-by-step workflows of the real-estate skill.
`SKILL.md` keeps the rules and a one-line summary of each.

## Who answers what

The broker answers brokerage and form
questions, a real estate attorney legal ones; the lender owns the loan and
its disclosures, the title or escrow company the funds.

## Daily

Run `realty today`. It lists who to contact and why (waiting replies, new
inquiries, the next follow-up), tours that lack a buyer agreement, and
deadlines in the next three days. Draft each message, run `realty lint`
(with `--kind text --lead <lead>` for texts), and hand the batch to the
owner. When the owner says one went, run `realty log <lead> contacted
--channel <channel>`. Offer the owner a morning schedule that runs it.

## Workflows

1. **New lead.** `realty leads import <export.csv or inquiry.eml>`, or
   `realty lead add`. Record consent if the lead gave a number for texts.
   Draft a first reply that answers the lead's actual question and offers a
   next step (`references/leads.md`). If it offers a tour, raise the buyer
   agreement (`references/buyer-agreements.md`).
2. **Contract to close.** From the signed contract: `realty deal add
   --label <address> --acceptance <final acceptance date> --closing <date>
   [--financed]`, then one `realty deal term` per deadline exactly as the
   contract counts it (`references/deadlines.md`). Add known contacts with
   `realty deal party`. Check `realty due` daily; draft notices and
   extension requests for the owner and broker to decide.
3. **Listing copy and ads.** Draft from the owner's facts. Run `realty
   fair-housing <file> [--targeting "<audience settings>"]` and fix every
   flag (`references/fair-housing.md`). Then `realty lint <file> --kind
   listing --max-chars <MLS limit>`.
4. **Wire safety.** Right after acceptance, draft the warning with `realty
   wire notice <deal> --out <file>`; repeat before closing. Scan any message
   about funds with `realty wire scan <message> --deal <deal>`
   (`references/wire-fraud.md`).
5. **Buyer agreements.** `realty agreement <lead> --file <agreement>`
   checks the settlement terms' wording; record the signed date with
   `realty log <lead> agreement --on <date> --expires <date>`.
6. **Market note.** `realty market <MLS export> --from <date> --to <date>
   [--area <area>] --out facts.txt`, write the note from those facts, then
   `realty lint <note> --kind market-note --sources facts.txt`
   (`references/market-notes.md`).
