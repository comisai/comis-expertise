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

## Install a skill

On the Comis host, with the commit you reviewed:

```sh
comis skills add 'https://github.com/comisai/comis-expertise.git#<commit>:skills/sales'
comis skills list
comis skills remove sales
```

The skill appears to workers (not the chief of staff) once its requirements
are met. Both skills need only `python3`, which the workbench has, and an
agent whose Gate profile reads the open web.

### What the review shows

Comis prints every file and lists findings. A skill with findings needs
`override` instead of `approve`. These are the findings to expect, and why
they are there:

| Skill | Finding | Why |
| --- | --- | --- |
| `sales` | `scripts/sales: runtime fetch or curl \| bash prerequisite` | The command reads public pages with Python's `urlopen`, through the workbench proxy and the Gate. It downloads no code and runs nothing it reads. Hosts: `nominatim.openstreetmap.org`, the Overpass mirrors, `dns.google`, and the company sites the agent names. |
| `job-search` | `scripts/jobs: runtime fetch or curl \| bash prerequisite` | The command reads public job data with Python's `urlopen`, through the workbench proxy and the Gate. It downloads no code and runs nothing it reads. Hosts: the job-board vendors' public APIs (Greenhouse, Lever, Ashby, Workable, SmartRecruiters, BambooHR, Personio, Teamtailor, Breezy, Rippling), six remote-job feeds and `hn.algolia.com`. It never reads LinkedIn, Indeed, Glassdoor or ZipRecruiter. |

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
| `tools/check`, `tools/findings.json` | The rule check and the findings each skill is expected to show |
| `tools/comis-import.mjs` | A rehearsal of the real Comis import |
| `tests/` | Unit tests, with network reads replaced by fakes |
| `templates/skill/` | A starting point for a new skill |
| `evals/` | Scenarios a model run with each skill must pass |
| `docs/` | The Harvey review, the research behind the job-search skill, and the plan |

The rules every skill follows are in [CONTRIBUTING.md](CONTRIBUTING.md).
The skills use the [Agent Skills](https://agentskills.io) format, so other
hosts that read it can load them too; the `comis.*` metadata and the
references to Comis commands only matter inside Comis.

## Licence

MIT. Parts of the `sales` skill are adapted from Harvey, and parts of the
`job-search` skill from ai-job-search and career-ops, all MIT; see
[NOTICE](NOTICE).
