# Workflows

The step-by-step workflows of the homeowner skill. `SKILL.md` keeps the rules
and a one-line summary of each.

## Workflows

**Before closing: check the papers** (`references/mortgage-papers.md`).
1. `home dates --closing <date>` and, when known, `--cd-received` or
   `--cd-sent`, `--le-sent`, `--application`. Report any `too_early` check.
2. `home le-cd --template`, fill it from the two forms (page 2, the
   borrower-paid amounts; seller-paid and lender-paid are not the owner's
   charges), then `home le-cd <file> --closing <date>`.
3. Turn the result into a short list for the lender: charges over their
   tolerance, lines needing a category, term changes, and the questions.
   Ask about any revised Loan Estimate and its reason. Draft the request
   from `references/letters.md`; the owner sends it.

**PMI** (`references/pmi.md`). `home pmi --amount <n> --rate <r> --years
<n> --price <p> --appraisal <a> --closing <date> --first-payment <date>`
(add `--extra`, `--balance`, `--refinance`, `--insurance lender|fha|va|usda`
as they apply; `--track` adds the dates to the tracker). Draft the written
cancellation request when the owner qualifies.

**Loan offers** (`references/loan-offers.md`). Ask how long the owner
expects to keep the loan. `home compare --amount <n> --years 30 --hold
<years> --offer "name=A,rate=6.25,points=1,fees=2500" --offer "..."`, then
`home limits --county <name> --state <ST> --amount <n>` for the conforming
limit.

**Closing costs** (`references/closing-costs.md`). `home bench --county
<name> --state <ST> --year <last full year> --costs <section D>`. Present
it as a benchmark with its caveats, never as proof of a fair or unfair fee.

**Property-tax appeal** (`references/property-tax.md`).
1. Get the notice: assessed value, the market value or assessment level,
   the valuation date, the appeal deadline and where to file. Run `home
   deadline --from <notice date> --days <n> --label "<year> appeal"`.
2. Help the owner gather 5 to 8 recent open-market sales near the home
   into the CSV shape in the reference. Never invent a sale.
3. `home comps <file> --assessed <n> --ratio <level> --sqft <n>
   --valuation-date <date>` with any adjustment rates the owner can
   support. Report the verdict, the reason, the sales left out and why.
4. On `go`, draft the statement of value from `references/letters.md`
   (market evidence only) and run `home lint --kind appeal`. On `no-go`,
   say so plainly and stop. The owner files with the county.


**Follow up.** `home due` lists tracked dates; offer the owner a weekly
schedule that runs it. `home track done <id>` closes an item.
