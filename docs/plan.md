# Plan: a Comis expertise repository

## Goal

A separate repository of skills, one per discipline, that any Comis owner
can add with one reviewed command and remove with another. Each skill gives
a worker a discipline's knowledge and, where it helps, a small command that
does the deterministic part well. Comis core stays small; expertise moves at
its own pace.

## Why this shape

Comis already defines the plug-in point. A capability is commands plus a
`SKILL.md`, domain knowledge belongs in a skill, and `comis skills add`
imports a skill from any HTTPS Git repository at a full commit, shows the
owner every file, pins a sealed copy and re-checks it at every session
start. Nothing new is needed in Comis to start.

The alternatives are worse:

- **Packs** are images built and signed by Comis's own release; a separate
  repository cannot publish one.
- **MCP servers** add a process, a protocol and tool descriptions to pin,
  for work a short command does.
- **A port of each upstream app** (like Harvey whole) duplicates the Hub,
  the Gate and Pi, and holds credentials Comis keeps on the wire.

Commands follow the AXI output style but do not use `axi-sdk-js`: an
imported skill can carry no `node_modules`, and Comis installs AXIs only in
its image. Standard-library Python or plain Node with TOON output gives the
same agent experience with nothing to install.

## The extension contract

[CONTRIBUTING.md](../CONTRIBUTING.md) holds it. In short: one folder per
discipline; workers only; flat `comis.*` metadata; knowledge in
`references/`; commands that use only the workbench's runtimes, hold no
credential and only read; state in the workbench's state directory; AXI
output; every import finding listed and explained.

## Phases

### 1. Built so far

- Repository layout, contract, template and licence.
- `tools/check`, which mirrors Comis's importer and skill filter, and
  `tools/findings.json`.
- `tools/comis-import.mjs`, which runs Comis's real importer on a commit.
- The `sales` skill, converted from Harvey, with 18 unit tests.
- The Harvey review.
- The `health-appeals`, `small-business`, `tax-credits`, `benefits` and
  `grants` skills, the five the research ranked next.
- The `job-search` skill, adapted from ai-job-search and career-ops after the
  research in [research/job-search-and-expert-agent-repos.md](research/job-search-and-expert-agent-repos.md),
  with 18 unit tests, a live read of all ten board types and seven feeds,
  and seven evaluation scenarios in `evals/job-search.json` (not yet run).

### 2. Prove it on a real stack (next)

1. Publish the repository. The owner chooses its name, organization and
   visibility; it must be HTTPS-reachable for `comis skills add`.
2. Import every skill on a running Comis stack (the web-reading ones on an
   agent with an open-web profile) and run each command once through the
   real Gate. Record the Gate's ledger lines for the reads.
3. Add `evals/sales.json` beside `evals/job-search.json`: ten briefs (find
   ten dentists in a city, draft a first email from a profile, classify six
   replies including an opt-out and a legal threat) with pass criteria. Run
   both only when the owner authorizes a spend ceiling, and record the
   results.
4. Run `tools/check` and the unit tests in CI on the owner's self-hosted
   runners, the same way Comis's own checks run.

### 3. Close the gaps in Comis (each a Comis change with its own decision)

| Gap | Proposal | Unblocks |
| --- | --- | --- |
| Data reads count as "runtime fetch" | Let a skill declare its hosts in `comis.requires.hosts`; the review shows them, and the finding stays for fetch-and-run patterns only | Clean `approve` for read-only skills |
| Token services are a fixed list | Add Hunter, Serper and DataForSEO to `token-services.json`, each with read rules; later, let the owner register a header-token service from a catalog file | Paid discovery and address verification |
| Keys in query strings | Decline Reoon and ZeroBounce unless the Gate gains query-parameter custody; Hunter's header key covers verification first | A second verifier |
| No mail write path | A Gmail draft-create rule that always asks the owner, so a worker can place drafts in the mailbox; sending stays the owner's | One-click hand-over of drafts |
| One skill per import command | `comis skills add <repo>#<commit>:skills/a,skills/b` with one review | Installing a discipline bundle |
| Some public listings need POST | Narrow read rules for Workday's job list (`*.myworkdayjobs.com/wday/cxs/*`), Grants.gov `search2` and TED search | Workday employers, grants and tenders |
| One worker cannot both browse and read mail | Document the split for each skill: an open-web worker discovers and drafts; a connected worker reads replies and proposes tracker changes | Reading application replies from mail |
| A CV carries personal data on the open web | Put phone number, national ID, date of birth and home address on the owner's never-send list | Safer open-web drafting |

Each proposal goes to Comis as its own pull request with tests first, as
Comis's rules require. None is needed for the repository to be useful.

### 4. More disciplines

Choose by three tests: the value is mostly knowledge; the data is public or
comes through a connector Comis already has; the skill needs no new
authority.

Built, in the order the research ranked them: `health-appeals`,
`small-business`, `tax-credits`, `benefits` and `grants`. Each has unit
tests, a Comis import rehearsal and evaluation scenarios in `evals/` that
have not been run yet.

Next, the planned four stay first where other skills depend on them:
personal finance and Social Security (Actual, Open Social Security), and
legal self-help and data rights (docassemble, claude-for-legal,
datenanfragen), which the debt, estate, claims and homeowner skills hand
escalations to.

The second research round
([research/more-expertise-to-port.md](research/more-expertise-to-port.md))
found that most remaining expertise is public rules and data rather than
code. It ranks ten skills to build next, in this order:

| Order | Skill | Core sources | Import |
| --- | --- | --- | --- |
| 1 | `consumer-debt`: collection letters, credit-report disputes, payoff plans; student loans as a dated module | Regulation F, FCRA, CFPB letter templates (public domain) | `approve` for the offline core |
| 2 | `care`: care brief, medication desk with quoted labels, finding care | RxNav, DailyMed, openFDA, NPPES, CMS, ClinicalTrials.gov (keyless); an MIT care-brief skill | `override` |
| 3 | `digital-safety`: scam checks, breach checks, account and subscription cleanup | jdm, Phishing.Database, 2FA Directory (MIT); NIST SP 800-63B-4 | `approve` with bundled lists |
| 4 | `travel`: entry rules, advisories, flight-delay rights | State Department data, 14 CFR 260 (public domain); FCDO (OGL) | `override` |
| 5 | `home-energy`: incentives and heat-pump sizing | Rewiring America data (Apache-2.0); HEAT (MIT); ENERGY STAR | `override` |
| 6 | `freelance-contracts`: contract and statement-of-work kit | Common Paper (CC BY 4.0) | `approve` |
| 7 | `estate`: after a death, and one's own digital estate | digital-estate-inventory (MIT, CC BY 4.0); GOV.UK steps (OGL) | `approve` |
| 8 | `claims`: home insurance claims and disaster recovery | NAIC model rule clocks (cite only); OpenFEMA, NWS (public domain) | `override` |
| 9 | `homeowner`: mortgage papers and property-tax appeals | TRID, HMDA (public domain); CFPB amortization (CC0); MIT comps tools | `override` |
| 10 | `college-aid`: the federal aid formula, net price | 2027-28 SAI guide (public domain, with a test vector) | `approve` for the formula |

Folded into existing or planned skills instead of standing alone:
retirement and investing basics into personal finance, accessibility and
cookie checks into `small-business`, preventive care into `care`, pet travel
into `travel`, and plain-language rules as data for every skill's letter
lint. Later: vehicle checks, a study coach (py-fsrs, MIT), special-education
rights, naturalization timing, civic contact, early childhood and nutrition.
Systematic literature review and employer-side recruiting serve fewer owners
than the first three above.

Three helpers recur: a fact check against the owner's own sources (`jobs
facts`, `grants check`, `appeal lint`), an outbound lint (`sales lint`, `biz
lint`), and a deadline clock over a dated rule file (`appeal deadline`,
`benefits due`). Each skill keeps its own copy, as the contract asks. Four of
the next ten compute statutory clocks and all ten draft outward, so that is
the point to promote one tested clock, one dated rule store with refusal,
and one lint, reviewed once and pinned with the rest.

### Data that expires

Three skills carry dated figures and refuse dates outside them:

| Skill | Covers | Refresh |
| --- | --- | --- |
| `benefits` | screens dated 2026-10-01 to 2026-12-31 | each January (poverty guidelines) and October (SNAP, SSI) |
| `tax-credits` | tax years 2024 and 2025 | each year once the IRS publishes the year's figures and forms |
| `health-appeals` | notices dated 2026-01-01 to 2027-12-31 | each year (Medicare thresholds, new state laws) |

Each skill's `references/sources.md` or data file names its sources; a
refresh repeats the same checks against the official documents.

### 5. Releases

- Owners pin commits, never branches; Comis never updates a skill by
  itself. Tag a release when a skill changes, with a changelog line per
  skill.
- A skill's status in the README names the checks that ran.
- A skill that turns out to belong in Comis core moves there by a Comis
  pull request, and is removed here in the same week.

## Decisions for the owner

1. Whether to send the Phase 3 proposals to Comis now or after Phase 2.
2. Whether to allow the narrow POST reads above for Workday, Grants.gov and
   TED, and whether the Gate should ever inject keys into query strings
   (SAM.gov, Adzuna and two email verifiers need it).
3. Whether to add tax year 2023 (still open for amended returns) to
   `tax-credits`, and when to add 2026.
4. Whether to add one header-key service for api.data.gov to the Gate's
   token services: one key would open College Scorecard, FoodData Central,
   the national laboratory's solar and utility-rate APIs, EIA, Congress.gov
   and FOIA.gov.
5. Which of the ten above to build first.
