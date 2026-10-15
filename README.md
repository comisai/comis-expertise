# Comis expertise

Skills that give a [Comis](https://github.com/comisai/comis) worker the
knowledge and the commands of a discipline. Each skill is a folder with a
`SKILL.md`, reference files the agent reads when it needs them, and an
optional command in `scripts/` that follows the AXI output style. The
owner imports a skill at a pinned commit, reviews every file once, and can
remove it at any time.

| Skill | What it does | Status |
| --- | --- | --- |
| [`sales`](skills/sales/SKILL.md) | Finds and researches business prospects, builds contact lists, drafts cold emails and replies for the owner to send. Adapted from [Harvey](https://github.com/ethanplusai/harvey). | Unit-tested; Comis import and selection rehearsed locally; no model evaluation yet |
| [`job-search`](skills/job-search/SKILL.md) | Runs a job search end to end: finds openings on employers' own boards and keyless feeds, scores fit behind hard eligibility gates, tailors CVs and letters with fact and parse checks, tracks applications and follow-ups, prepares interviews and offers. The owner applies. Adapted from [ai-job-search](https://github.com/MadsLorentzen/ai-job-search) and [career-ops](https://github.com/career-ops-hq/career-ops). | Unit-tested; all ten board types and seven feeds read live once; Comis import and selection rehearsed locally; no model evaluation yet |
| [`health-appeals`](skills/health-appeals/SKILL.md) | Helps the owner appeal a US health-insurance denial and check a medical bill: appeal deadlines by plan type from a dated rule file, the state regulator, denial-letter checks, laws in force on a date, letter checks, a bill audit and a case tracker. The owner signs and sends everything. Adapted from [Fight Health Insurance](https://github.com/fighthealthinsurance/fighthealthinsurance) and [fairbill](https://github.com/nathan8823/fairbill). | Unit-tested; rules checked at primary sources on 2026-10-15; covers notices dated 2026 and 2027; Comis import rehearsed locally; no model evaluation yet |
| [`small-business`](skills/small-business/SKILL.md) | Back office for a small business owner: ages unpaid invoices and drafts tone-matched reminders, triages customer messages, reports and answers reviews, checks a page's local search basics. The owner sends. Adapted from Anthropic's [knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins), [marketingskills](https://github.com/coreyhaines31/marketingskills) and [claude-seo](https://github.com/AgriciDaniel/claude-seo). | Unit-tested; Comis import rehearsed locally; `biz seo` not yet read live through the Gate; no model evaluation yet |
| [`tax-credits`](skills/tax-credits/SKILL.md) | Finds the US federal credits a household likely qualifies for (earned income, child, child and dependent care, saver's; premium tax credit explained) for tax years 2024 and 2025, and checks a prepared return for missed credits. Figures from IRS publications, cross-checked with Tax-Calculator; eligibility facts from IRS Direct File. Never files; not tax advice. | Unit-tested against published IRS figures; the earned income credit matched every row of the 2024 and 2025 EIC Tables once; Comis import rehearsed locally; no model evaluation yet |
| [`benefits`](skills/benefits/SKILL.md) | Screens a US household for SNAP, Medicaid and CHIP, the premium tax credit, WIC, school meals, SSI, LIHEAP, Lifeline, Head Start and TANF from shipped, cited tables; explains each rule, lists papers to gather and where to apply, and tracks application and appeal deadlines. The owner applies. Programs mapped from [MyFriendBen](https://github.com/MyFriendBen/benefits-api) (ideas only); rules from official sources. | Unit-tested; data covers screens dated 2026-10-01 to 2026-12-31 and needs a refresh each January and October; Comis import rehearsed locally; no model evaluation yet |
| [`grants`](skills/grants/SKILL.md) | Finds grants and public funding (Grants.gov's daily extract, NSF feeds, foundation 990s), runs a deterministic go/no-go that names the failed item, tracks deadlines and milestones, and checks every number and name in a draft against the owner's evidence. The owner registers, signs and submits. Adapted from Anthropic's [knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins) and Microsoft's [hve-core](https://github.com/microsoft/hve-core). | Unit-tested; all five data sources read live once; Comis import rehearsed locally; no model evaluation yet |

## Install a skill

On the Comis host, with the commit you reviewed:

```sh
comis skills add 'https://github.com/comisai/comis-expertise.git#<commit>:skills/sales'
comis skills list
comis skills remove sales
```

The skill appears to workers (not the chief of staff) once its requirements
are met. Every skill needs only `python3`, which the workbench has. The
skills that read the web (`sales`, `job-search`, `grants`, and
`small-business`'s page check) need an agent whose Gate profile reads the
open web; `health-appeals`, `tax-credits` and `benefits` read nothing from
the network and import with a plain `approve`.

### What the review shows

Comis prints every file and lists findings. A skill with findings needs
`override` instead of `approve`. These are the findings to expect, and why
they are there:

| Skill | Finding | Why |
| --- | --- | --- |
| `sales` | `scripts/sales: runtime fetch or curl \| bash prerequisite` | The command reads public pages with Python's `urlopen`, through the workbench proxy and the Gate. It downloads no code and runs nothing it reads. Hosts: `nominatim.openstreetmap.org`, the Overpass mirrors, `dns.google`, and the company sites the agent names. |
| `job-search` | `scripts/jobs: runtime fetch or curl \| bash prerequisite` | The command reads public job data with Python's `urlopen`, through the workbench proxy and the Gate. It downloads no code and runs nothing it reads. Hosts: the job-board vendors' public APIs (Greenhouse, Lever, Ashby, Workable, SmartRecruiters, BambooHR, Personio, Teamtailor, Breezy, Rippling), six remote-job feeds and `hn.algolia.com`. It never reads LinkedIn, Indeed, Glassdoor or ZipRecruiter. |
| `small-business` | `scripts/biz: runtime fetch or curl \| bash prerequisite` | `biz seo` reads one public page the agent names with Python's `urlopen`, through the workbench proxy and the Gate, to check its local search basics. It downloads no code and runs nothing it reads. Every other command reads only the owner's own files. |
| `grants` | `scripts/grants: runtime fetch or curl \| bash prerequisite` | The command reads public funding data with Python's `urlopen`, through the workbench proxy and the Gate. It downloads no code and runs nothing it reads. Hosts: `www.grants.gov` and `prod-grants-gov-chatbot.s3.amazonaws.com` (the daily database extract, about 78 MB, read at most once every 20 hours), `www.nsf.gov`, `api.nsf.gov`, `projects.propublica.org`. It never reads SAM.gov. |

`tools/check` fails when a skill's findings differ from this list, so the
review never surprises the owner.

## Check a change

```sh
tools/check --comis ../comis        # Comis's import and selection rules
python3 -m unittest discover -s tests
node tools/comis-import.mjs ../comis sales   # the real Comis importer, on HEAD
```

`tools/check` mirrors Comis's importer and skill filter;
`tools/comis-import.mjs` runs the importer itself from a Comis checkout
against this repository's last commit, changing only the Git transport.

## Layout

| Path | Holds |
| --- | --- |
| `skills/<name>/` | One skill per discipline: `SKILL.md`, `references/`, `scripts/` |
| `core/` | The shared core every new command copies: output, errors, store, dated rules, deadline clock, draft checks (`comis_core.py`) and network reads (`comis_net.py`) |
| `tools/check`, `tools/findings.json` | The rule check and the findings each skill is expected to show |
| `tools/sync-core` | Copies the core into skills; `tools/check` fails on a drifted copy |
| `tools/comis-import.mjs` | A rehearsal of the real Comis import |
| `tools/build-*.py` | Rebuild a skill's data files from a checkout of its public source; not imported into Comis |
| `LICENSES/` | Licence texts that NOTICE refers to |
| `tests/` | Unit tests, with network reads replaced by fakes |
| `templates/skill/` | A starting point for a new skill |
| `evals/` | Scenarios a model run with each skill must pass |
| `docs/` | The Harvey review, the research behind the job-search skill, and the plan |

The rules every skill follows are in [CONTRIBUTING.md](CONTRIBUTING.md).
The skills use the [Agent Skills](https://agentskills.io) format, so other
hosts that read it can load them too; the `comis.*` metadata and the
references to Comis commands only matter inside Comis.

## Licence

This repository is MIT. Some skills adapt other projects, each MIT unless
marked: `sales` from Harvey; `job-search` from ai-job-search and career-ops;
`health-appeals` from Fight Health Insurance (Apache-2.0) and fairbill;
`small-business` from Anthropic's knowledge-work-plugins (Apache-2.0),
marketingskills and claude-seo; `grants` from knowledge-work-plugins
(Apache-2.0) and Microsoft's hve-core. `tax-credits` and `benefits` use
public-domain government sources. See [NOTICE](NOTICE).
