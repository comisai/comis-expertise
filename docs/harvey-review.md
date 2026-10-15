# Harvey as a Comis extension: review

Reviewed 2026-10-15: Harvey 0.3.0 (MIT,
[ethanplusai/harvey](https://github.com/ethanplusai/harvey)) against Comis
`main` at `d9fb255c31`.

## Verdict

**Feasible, and worth doing, as a skill rather than a port.** Harvey's
lasting value is its sales knowledge and a few careful, deterministic
tools. Those fit Comis's model exactly: a capability is commands plus a
`SKILL.md`, and domain knowledge belongs in a skill. Most of Harvey's code
rebuilds what Comis already provides, often with weaker authority rules,
and should not come across.

The `sales` skill in this repository is that conversion. Its command is
974 lines, about 6% of Harvey's Python, and every outward action stays with
the owner.

## What Harvey is

An autonomous sales agent: 16,816 lines of Python, plus 1,272 lines of
knowledge in nine Markdown files and 152 lines of prompts. A 15-minute heartbeat loop calls
`claude -p --dangerously-skip-permissions` (or an isolated Codex), keeps a
SQLite pipeline, finds businesses and people, verifies addresses, writes
three-email sequences, queues them in an approval outbox, sends through
Gmail, SMTP or Instantly, reads replies, and serves a local dashboard. It
holds every credential itself: Gmail OAuth tokens, SMTP passwords, API keys
for verifiers and data providers, and a LinkedIn password for browser
automation.

## Part by part

| Harvey part | Lines | In Comis | Verdict |
| --- | --- | --- | --- |
| Knowledge files and prompts | 1,424 | A skill's references | **Ported**, rewritten into ten reference files |
| Pre-send checks (`gate.py`) | 107 | A skill command | **Ported** as `sales lint`, with the writer prompt's style rules as warnings |
| Signals as observations, cohort query | ~600 of `signals.py`, `state.py` | A skill command with its own SQLite file | **Ported**, smaller: 19 signals, no migrations |
| OpenStreetMap discovery, geocoding, junk filter | ~400 of `discover.py` | A skill command; keyless reads through the Gate | **Ported** as `sales discover` |
| Tech, booking, chat and ads detection | ~300 of `tech_detect.py`, `profile.py` | A skill command | **Ported** as `sales profile` |
| Email patterns, MX classification | ~250 of `email_finder.py` | A skill command; MX over DNS-over-HTTPS | **Ported** as `sales email` and `sales mx` |
| CSV export | 123 | A skill command | **Ported**, verified addresses only by default |
| Paid discovery (DataForSEO, Serper), verifiers (Hunter, Reoon, ZeroBounce) | ~900 | Gate token services | **Not yet.** See below |
| Sending (Gmail, SMTP, Instantly), outbox, pacing, bounce kill switch | 1,455 | Gate approvals and the owner | **Dropped.** The owner sends |
| LinkedIn browser automation | 433 | Hand-off browser, owner only | **Dropped.** Against LinkedIn's terms and Comis's rule that an agent never signs in |
| Heartbeat loop, priorities, quiet hours | 426 | Hub schedules and owner attention | **Dropped** |
| Claude and Codex wrappers, quota tracking | 2,426 | Pi, the Gate's spend ledger | **Dropped** |
| Dashboard and web UI | 3,720 | Owner chat and Hub cards | **Dropped** |
| Setup wizard, trainer | 1,532 | The skill's first questions; the `read` skill | **Dropped**; the questions are in `SKILL.md` |
| Scraping search engines | ~800 of `scout.py` | `comis search` | **Dropped** |

## What cannot come across yet, and why

Each of these is a gap in Comis's extension surface, not in Harvey. The
plan proposes a fix for each.

1. **Keyed services.** A token service is added by `comis connect`, whose
   list is built into the Comis CLI
   (`packages/cli/src/host/token-services.json`). An extension cannot add
   Hunter, Serper or DataForSEO itself.
2. **Keys in the URL.** Reoon and ZeroBounce take the key as a query
   parameter. The Gate swaps credentials in headers only, so they cannot fit
   without a Gate change.
3. **Sending.** Comis's `gmail` skill reads only, and no shipped service
   writes mail. Even a draft in the owner's mailbox needs a Gate write rule.
4. **Network reads in imported skills.** The importer flags any network
   client word (`urlopen`, `curl`, `fetch(`) as a "runtime fetch", the
   pattern behind malware that downloads code. A skill that only reads data
   still makes the owner type `override`.
5. **Tools that need binaries.** Playwright, for example, would need a pack,
   and packs come only from Comis's release catalog.

## Evidence

- `tools/check --comis ../comis`: the skill passes the import and selection
  rules; one finding, the expected runtime fetch.
- Comis's own skill filter (`images/workbench/skill-filter.mjs`) selects
  `sales` for the main and reader roles, hides it from the chief of staff,
  and hides it when `python3` is missing.
- `tools/comis-import.mjs` ran Comis's own importer on the committed skill:
  12 files reviewed, the one expected finding, pinned with `override`, and
  the launcher's session check verified the sealed copy.
- The command's TOON output decodes with `@toon-format/toon` 4.1.1, the
  version Comis pins, including values with commas, colons and quotes.
- 25 unit tests, network faked.
- One live run on 2026-10-15 from a laptop, not a workbench:
  `sales mx`, `sales discover plumber --near "Boulder, Colorado"` and
  `sales profile` returned correct results; the MX answers matched `dig`.

Not yet done: an import on a running Comis stack through the real Gate, and
a model evaluation of drafting quality.

## Risks

- **Outreach is outward-facing.** Drafts go out under the owner's name.
  The skill keeps sending with the owner, refuses to mark guesses verified,
  makes opt-outs permanent, and carries a compliance reference; the owner
  is still responsible.
- **Knowledge drifts.** Harvey's numbers on reply rates are industry
  claims, not measurements. The references keep the advice and drop most
  of the numbers.
- **Free services have limits.** Overpass and Nominatim are volunteer or
  donated services. The command caches places and fails rather than
  hammering mirrors.
- **The review burden grows with every skill.** The owner reads each file
  once per commit. Small skills and few files keep that honest.
