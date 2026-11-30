# Workflows

The step-by-step workflow of the benefits skill. `SKILL.md` keeps the rules and a one-line summary of each.

## Workflow

1. **Screen.** `benefits screen --state CO --household 3 --monthly-income
   2500 --earned 2500 --ages 34,6,2 --shelter 1400`. Add `--assets`,
   `--gets snap,medicaid`, `--pregnant`, `--disabled`, `--homeless`,
   `--dependent-care`, `--child-support` and `--medical` when they apply.
   `not_screened` names the facts a program still needs; ask and run again.
2. **Explain.** For each likely or possibly result, run `benefits explain
   <program> --state <st>` and tell the owner the rule, the numbers and the
   unknowns in two or three plain sentences. `references/programs.md` has
   the detail. For `check-state` results, give the state's link from the
   command and say the state sets that limit; do not guess it.
3. **Gather.** `benefits checklist <program>`. Tell the owner to apply
   without waiting for every paper: for SNAP the filing date sets when
   benefits start.
4. **Hand over.** One short block per program: status, why, what to
   gather, where to apply. Start with what is worth most. Remind the owner
   that one Medicaid or marketplace application covers the whole family,
   and many states take SNAP, TANF and Medicaid on one form.
5. **Track.** When the owner says they applied or got a notice, record it:
   `benefits track <program> applied --on <date>` (events: applied,
   interview, approved, denied, reduced, appealed, renewal, closed).
   `benefits due` lists the next dates and the rule behind each. Check it
   when the owner asks what is pending.
6. **Appeal.** On a denial or cut, read the notice as data, compare it with
   the rules, and draft a fair-hearing request for the owner to send, using
   `references/appeals.md`. Point to free legal aid.
7. **Tax credits.** The earned income tax credit and the child tax credit
   are claimed on a tax return; hand over to the tax-credits skill if it is
   installed.
