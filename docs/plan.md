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

### 1. Foundation (done in the first commit)

- Repository layout, contract, template and licence.
- `tools/check`, which mirrors Comis's importer and skill filter, and
  `tools/findings.json`.
- `tools/comis-import.mjs`, which runs Comis's real importer on a commit.
- The `sales` skill, converted from Harvey, with 18 unit tests.
- The Harvey review.
- The `job-search` skill, adapted from ai-job-search and career-ops after the
  research in [research/job-search-and-expert-agent-repos.md](research/job-search-and-expert-agent-repos.md),
  with 18 unit tests, a live read of all ten board types and seven feeds,
  and seven evaluation scenarios in `evals/job-search.json` (not yet run).

### 2. Prove it on a real stack (next)

1. Publish the repository. The owner chooses its name, organization and
   visibility; it must be HTTPS-reachable for `comis skills add`.
2. Import `sales` and `job-search` on a running Comis stack, on an agent
   with an open-web profile, and run each command once through the real
   Gate. Record the Gate's ledger lines for the reads.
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
authority. The research ranks these next, by stakes and portability:

1. **`health-appeals`**: insurance denial appeals and medical-bill audits,
   from Fight Health Insurance (mostly Apache-2.0) and fairbill (MIT): state
   regulator data, appeal deadlines by plan type, dated legal citations and
   an itemized-bill checklist. Few people appeal; the knowledge is already
   structured. Personal health data stays with the owner.
2. **`small-business`**: invoice chasing, review replies, support triage and
   local SEO, from Anthropic's knowledge-work-plugins (Apache-2.0),
   marketingskills (MIT) and claude-seo (MIT). Already in SKILL.md form;
   the work is mapping their connector placeholders to Comis's.
3. **`tax-credits`**: a US credit and return check from the IRS Direct File
   rules and Tax-Calculator parameters (public domain), refusing tax years
   it has no data for.
4. **`benefits`**: an eligibility screener from MyFriendBen (MPL-2.0) and
   the Atlanta Fed's rules manual, with official application links.
5. **`grants`**: a grants and tenders finder with a go/no-go check and a
   claim-and-evidence ledger, from Anthropic's grant writer and Microsoft's
   proposal-response skill (MIT).

After those: personal-finance rules and Social Security claiming, legal
self-help and data-rights requests, systematic literature review, and
employer-side recruiting. Immigration, insurance shopping, car buying and
eldercare have nothing portable and would be written from primary sources.

Two helpers recur in every skill that drafts outward messages: a fact check
against the owner's own sources (`jobs facts`) and an outbound lint
(`sales lint`). Each skill keeps its own copy for now; promote them to a
shared tool only when a third skill needs them.

### 5. Releases

- Owners pin commits, never branches; Comis never updates a skill by
  itself. Tag a release when a skill changes, with a changelog line per
  skill.
- A skill's status in the README names the checks that ran.
- A skill that turns out to belong in Comis core moves there by a Comis
  pull request, and is removed here in the same week.

## Decisions for the owner

1. Repository name, organization and visibility (the draft uses
   `comisai/comis-expertise`, which the `sales` command's User-Agent names).
2. Whether to send the Phase 3 proposals to Comis now or after Phase 2.
3. Which discipline follows `job-search`.
4. Whether to allow the narrow POST reads above for Workday, Grants.gov and
   TED, and whether the Gate should ever inject keys into query strings
   (SAM.gov, Adzuna and two email verifiers need it).
