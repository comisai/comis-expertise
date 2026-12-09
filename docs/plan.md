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
- The shared core (`core/`), copied into each new skill and checked for
  drift, and a `LICENSE.md` in every skill folder generated from
  `tools/notices.json`.
- Fifteen more skills from the second and third research rounds:
  `accounting-firm`, `consumer-debt`, `creator-office`, `trades-office`,
  `legal-self-help`, `care`, `digital-safety`, `personal-finance`, `travel`,
  `home-energy`, `freelance-contracts`, `estate`, `claims`, `homeowner` and
  `real-estate`.
- `dating`: a consent-first dating assistant that works only with what a
  match chose to share, with scam checks and date-safety plans. A version
  that profiles strangers from their public posts was rejected: no consent,
  stalking risk, and the platforms' terms forbid the scraping it needs.
- Descriptions under 90 characters, and a skill-list budget in
  `tools/check`: the 23 skills cost 6,383 characters of an 11,500-character
  allowance. A routing evaluation on four models found workers still pick
  the right skill (`docs/evals/2026-11-29-routing.md`).
- A duplicate check in `tools/check`: a skill that shares 40% of its
  eight-word runs with another fails, and 20% warns.
- An evaluation harness in `evals/harness/`: paired base and head runs in
  containers that reach only the model providers, deterministic checks and
  a judge that must quote the record, and a spend ledger that refuses to
  pass a ceiling. Keys stay in a key proxy; every case and judgment is
  searched for the real key values before anything is kept.
- Shorter `SKILL.md` bodies: the 21 skills over 110 lines are at 110 or
  fewer. Each workflow's steps moved word for word to
  `references/workflows.md`, and `SKILL.md` keeps the rules, the opening,
  the command table, the reference index and a summary of each workflow.
  `tools/check --base <ref>` fails when a sentence leaves `SKILL.md` without
  being in a reference, or when a rule sentence leaves `SKILL.md` at all.
  A paired behavior evaluation passed for every one of the 21 (G.1 to G.5
  reports in `docs/evals/`, summed up in
  `docs/evals/2026-11-30-close.md`).
- Parity across model families. The paired rule compared each model with
  itself. Across models, gpt-6-luna passed 11% of runs and Claude 27% to
  44%, mostly because luna did not read the owner's files
  (`docs/evals/2026-12-07-parity-diagnosis.md`). The 21 skills now open
  with one paragraph, the same for every model: read the owner's files and
  what the skill has saved first, ask only for what is missing, and answer
  in full. The harness gained a parity run, absolute rates per model and
  two gates, which replace the G rule for every skill change:
  - **change gate:** a change passes only when neither `chatgpt-plan`
    (gpt-6.2-sol on the ChatGPT plan, the model owners run) nor
    `claude-opus-5-5` passes fewer scenarios with it, less one;
  - **parity gate:** `chatgpt-plan` passes at least Opus's scenario count
    less one, per skill.

  The judge is the two-family panel. `tools/check` warns above 120 lines.
- The parity run (`docs/evals/2026-12-08-gpt-parity.md`). The paragraph
  lifted gpt-6.2-sol on the ChatGPT plan from 17% to 26% of runs. Two more
  sentences followed, each passing the change gate before it shipped:
  - every item the command prints or a reference names, in all 21 skills;
  - the skill's reason when the model declines, and the workflow's offer as
    it words it, in 18.

  On the shipped text sol passes 32% of runs and Opus 47%. The parity gate
  passes on 14 of 21 skills. `evals/harness/rescore.mjs` scores a run
  again from its judges' saved answers.
- The `job-search` skill, adapted from ai-job-search and career-ops after the
  research in [research/job-search-and-expert-agent-repos.md](research/job-search-and-expert-agent-repos.md),
  with 18 unit tests, a live read of all ten board types and seven feeds,
  and seven evaluation scenarios in `evals/job-search.json` (not yet run).

### 2. Prove it on a real stack (next)

0. Close the parity gate on the 7 skills where it still fails
   (consumer-debt, homeowner, legal-self-help, personal-finance,
   small-business, tax-credits, travel). Each revision must pass the change
   gate on both models. The next steps are in the report's Next section.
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
| A vague message opens nothing | When the owner's message points at something it does not name ("they said no", "that letter"), the worker prompt lists and reads the conversation's files before it asks, then opens the matching skill (`docs/evals/2026-12-08-gpt-parity.md`) | gpt-6.2-sol answering such messages from the owner's files |

Each proposal goes to Comis as its own pull request with tests first, as
Comis's rules require. None is needed for the repository to be useful.

### 4. More disciplines

Choose by three tests: the value is mostly knowledge; the data is public or
comes through a connector Comis already has; the skill needs no new
authority.

Built: the five from the first research round, the ten from the second
([research/more-expertise-to-port.md](research/more-expertise-to-port.md))
and the small-business packs from the third (accounting, trades, creators,
real estate), plus `legal-self-help` and `personal-finance`. `dental-office`
on Open Dental is deferred by the owner; it also needs a regulated-data mode
in Comis first.

Next candidates: vehicle checks and recall watch, a study coach (py-fsrs,
MIT), special-education rights, naturalization timing, civic contact and
records requests, early childhood and school finder, nutrition, systematic
literature review, employer-side recruiting and college aid.

Every skill that drafts outward messages uses the shared core's fact check
and lint, and every rule with legal or money effect sits in a dated rule
file that refuses dates outside its window.

### When the skill list nears its allowance

The expertise skills' share of the skill list is 6,383 of 11,500
characters (`tools/check` reports it; it warns past 10,000). Comis's own
filter now allows 200 entries and 30,000 characters (comisai/comis#5120),
which leaves 11,530 characters after its shipped skills. Before a new skill
takes the list past 10,000, choose between shorter descriptions, an
on-demand catalog skill that lists the rarely used skills by name, and
asking Comis to raise the allowance again.

### Data that expires

Skills with dated figures refuse dates outside them. Each skill's
`references/sources.md` names its sources and how to refresh them.

| Skill | Covers | Refresh |
| --- | --- | --- |
| `benefits` | screens dated 2026-10-01 to 2026-12-31 | each January (poverty guidelines) and October (SNAP, SSI) |
| `home-energy` | incentive snapshot of 2026-11-16, to 2027-01-15 | monthly from Rewiring America's data, then the state pages |
| `digital-safety` | phishing snapshot of 2026-11-30 (PhishDestroy Destroylist Primary Live); 2FA, jdm and checklist of 2026-11; rules to 2027-06-30 | phishing list monthly; 2FA and account lists twice a year |
| `tax-credits` | tax years 2024 and 2025 | each year once the IRS publishes the figures and forms |
| `accounting-firm` | tax years 2025 and 2026; 1099 thresholds for 2025 and 2026 payments | each January from Pub 509 and the form instructions |
| `creator-office` | tax figures 2025 and 2026; disclosure rules to 2027-06-30 | each January |
| `personal-finance` | Social Security rules 2026 and 2027 (earnings test 2026); CPI-U to 2026-10 | each autumn (SSA's notice); CPI-U monthly |
| `consumer-debt` | student-loan rules to 2027-06-30; other rules to 2027-12-31 | on each Education Department or court action; yearly |
| `legal-self-help` | rules to 2027-12-31; CCPA threshold for 2026 | each January (CCPA thresholds); small-claims limits yearly |
| `homeowner` | conforming limits 2025 to 2027; HMDA years to 2025 | each November (FHFA); yearly (HMDA) |
| `care` | endpoint list to 2027-10-31 | yearly: terms, limits and one call per endpoint |
| `health-appeals` | notices dated 2026-01-01 to 2027-12-31 | each year (Medicare thresholds, new state laws) |
| `travel`, `claims`, `estate`, `trades-office`, `real-estate`, `freelance-contracts` | to 2027-12-31 | yearly re-reading of the cited texts |
| `dating` | help contacts and scam signs 2026-10-01 to 2027-06-30 | twice a year: reread each help page and the FTC and IC3 sources |

### 5. Releases

- Owners pin commits, never branches; Comis never updates a skill by
  itself. Tag a release when a skill changes, with a changelog line per
  skill.
- A skill's status in the README names the checks that ran.
- A skill that turns out to belong in Comis core moves there by a Comis
  pull request, and is removed here in the same week.

## Decisions for the owner

1. Whether to send the Phase 3 proposals to Comis now or after Phase 2.
2. Whether to allow narrow POST reads for Workday, Grants.gov and TED, and
   whether the Gate should ever inject keys into query strings.
3. Whether to add one header-key service for api.data.gov to the Gate's
   token services.
4. Network reads that make an import need `override`: keep the optional
   lookups in `small-business` (page check), `digital-safety` (Pwned
   Passwords), `trades-office` (CPSC recalls) and `homeowner` (HMDA), or drop
   them for a plain `approve`.
5. Conservative defaults the builders chose, each documented in its skill:
   quiet hours on every outbound text, written consent before any marketing
   text, a literal reading of "a 30-day period beginning on receipt" (one
   day earlier than "within 30 days"), and Juneteenth counted as a fixed-date
   holiday in TRID's precise business-day count.
6. Which candidates from the list above come next.
