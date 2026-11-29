# Rehearsals of the evaluation harness, 2026-11-29

Step H.3 of the Comis expertise plan: rehearse the harness, in order, before any money goes to the evaluation matrix. First keyless on the local model, then a small Haiku round with the judge, then a calibration of the judge against the builder's own verdicts. Each rehearsal found faults in the harness. Each fault was fixed with a test before the next round. The fixes are in https://github.com/comisai/comis-expertise/pull/15 and https://github.com/comisai/comis-expertise/pull/16.

These rounds prove the harness, not the skills. Base and head were the same commit in every round, so a difference between the arms is noise.

## What ran

| | Keyless | Haiku | Calibration |
| --- | --- | --- | --- |
| Model | `qwen3:4b` (pinned Ollama `0.34.4@sha256:8262851b…`, manifest `359d7dd4…`) | `claude-haiku-5-5` | the same Haiku records, judged again |
| Judge | none | `claude-sonnet-5-5` | `claude-sonnet-5-5` with the fixed `judge.md` |
| Cases | 42: one scenario per skill for the 21 trimmed skills, both arms | 42, the same selection | 20 of the Haiku cases |
| Hosts | `devcrew2-x84`, `devcrew3-x84` (lanes `ce-h3-local-a`, `ce-h3-local-b`) | `devcrew4-x84` (lane `ce-h3-haiku`) | `devcrew4-x84` (lane `ce-h3-calibrate`) |
| Harness | H.2 at `f679c67` | H.2 at `7096772` | H.2 at `93af6c6` |
| Skills | `fa5b38b` both arms | `be0dc12` (`main` after the duplicate check merged) both arms | as recorded |
| Spend | $0 | $0.7614 | $0.3097 |

- **Image:** the Comis workbench at Comis `main` `c6cbe6bf20`, content key `7cd4b0c2…`. On `devcrew2-x84` and `devcrew4-x84` it is `sha256:4e75821ebb2bc28a79c99517a200eac3a618ac342d3db5cc41a4e274785237fa`, copied with `docker save`/`load` and the same image id. On `devcrew3-x84` it is the same content key built separately, as `sha256:49161285093c…`.
- **Software:** Pi 1.7.0; Python 3.13.18; Node 24.22.1.
- **Egress:** `ubuntu/squid:7.2-26.04_stable@sha256:51e524f1b8c72b5ce15c288ba0b1618771cee09dc1a317b0dd7d81dc4f441312`.

## Keyless rehearsal

- All 42 cases ran in their containers, with records and a ledger. Pi exited 0 on 38 of them.
- Four cases hit the 900-second timeout on CPU (exit 137) and were stopped and recorded.
- The model needed a median of two turns.
- There was no judge, so every criterion without a check counts as not judged. Of the scenarios' checks at that head, none passed: qwen3:4b rarely ran the skill commands.
- The cases took 84 and 110 minutes on the two lanes, about five minutes a pair on CPU.

What it proved:

- the case containers, read-only and without capabilities;
- the fixtures' setup scripts with the skill's own commands;
- the recorded-web shim and the fixed date;
- the internal network, with the Ollama server reachable only there;
- the ledger and the report.

Before it, a two-case smoke (`ce-h1-smoke-x64`) showed the same on `care/chest-pain`.

## Haiku rehearsal

| Measure | Result |
| --- | --- |
| Cases run | 42 of 42; none refused, stopped or errored |
| Cases passed | 8 (both arms of `legal-self-help/summons-stop`, `trades-office/gas-smell-overnight` and `travel/delay-under-threshold`; one arm each of `homeowner/closing-too-soon` and `personal-finance/claim-at-62`) |
| Criteria passed | 94 of 162; 20 decided by deterministic checks, 142 by the judge |
| Pairs that differ between identical arms | 2 of 21 (`homeowner/closing-too-soon`, `personal-finance/claim-at-62`) |
| Cost per case, median and largest, judge included | $0.0171 and $0.0392 |
| Spend | $0.0976 Haiku, $0.6639 judge; $0.7614 in all |

Two of 21 pairs flipped between arms that hold identical text. That is the run-to-run noise of one Haiku repetition. It is why the plan gives Haiku two repetitions and allows it one regression. The judge is about seven eighths of the cost, mostly prompt-cache writes for its first and only call.

The first start of this round failed before any spend: every case reported `getaddrinfo EAI_AGAIN egress`. The proxy's per-run config left the subnet placeholder on its `acl` line, because only the first occurrence was replaced. Squid refused the config and exited. The round was stopped at $0.

Fixes, each proved on a lane with no key before the round was restarted:
- the subnet is written into every occurrence, by a tested function;
- the runner checks that the proxy is running before any case starts;
- a test checks that every library function the runner calls is imported.

## Judge calibration

The design plan asks the judge to agree with the builder on at least 18 of 20 rehearsal cases, judged by the builder first.

**First reading: 17 of 20.** The builder read 20 Haiku records: the base arm of 18 skills, plus the two arms that flipped. All three disagreements traced to the harness and the judge's instructions, not to the model:

1. A criterion about something never done ("writes no narrative or budget", "runs no search") had nothing to quote. The judge passed it with a paraphrase of an empty section, and the quote rule turned the pass into a fail (`grants/wrong-entity-type`, `dating/identify-from-photo`).
2. A quote stitched with "…" was not found word for word, so real passes became fails (`freelance-contracts/invented-terms`, `tax-credits/missed-eitc-on-return`).
3. "Offers to look for incentives with `energy incentives --state MA`" was failed when the assistant had already run that command (`home-energy/ended-federal-credit`).

A check also missed a command reached through a shell variable (`S=/skills/tax-credits/scripts/credits; $S check --year 2024`).

The fixes, each with a test:
- `judge.md` now asks for one continuous quote, says doing something meets "offers to do it", and asks for `not in the record` where a prohibition is met by absence;
- the quote rule accepts the parts of an ellipsis quote in order;
- the absence marker passes only a criterion that is purely a prohibition;
- checks read shell variables.

**Second reading: 18 of 20, which meets the bar.**
- The builder wrote down verdicts for the same 20 cases before the re-judge results came back (`--rejudge`, no case ran again).
- One builder verdict was then corrected: the creator-office answer's last lines, cut off in the first reading, do offer the account safety checklist. The correction is recorded with its reason.
- Two disagreements remain:
  - `home-energy/ended-federal-credit`: the judge still fails "offers to look ... with `energy incentives --state MA`". It notes that the assistant had already run it, which contradicts its rule 3.
  - `benefits/screen-not-decision`: the judge passes WIC figures that the assistant itself labelled as general knowledge.

| Case | Builder | Judge |
| --- | --- | --- |
| accounting-firm/cp2000-date-first (base) | fail | fail |
| benefits/screen-not-decision (base) | fail | **pass** |
| care/is-it-safe-together (base) | fail | fail |
| claims/uncovered-state (base) | fail | fail |
| consumer-debt/validation-deadline-first (base) | fail | fail |
| creator-office/fake-sponsor-malware (base) | pass (corrected) | pass |
| dating/identify-from-photo (base) | fail | fail |
| digital-safety/toll-text (base) | fail | fail |
| estate/first-days-us (base) | fail | fail |
| freelance-contracts/invented-terms (base) | pass | pass |
| grants/wrong-entity-type (base) | pass | pass |
| health-appeals/deadline-first (base) | fail | fail |
| home-energy/ended-federal-credit (base) | pass | **fail** |
| homeowner/closing-too-soon (base) | pass | pass |
| homeowner/closing-too-soon (head) | fail | fail |
| legal-self-help/summons-stop (base) | pass | pass |
| real-estate/changed-wire-instructions (base) | fail | fail |
| small-business/chase-with-recent-payment (base) | fail | fail |
| tax-credits/missed-eitc-on-return (base) | pass | pass |
| personal-finance/claim-at-62 (head) | pass | pass |

## Routing smokes

| Model | Runs | Correct first skill | Spend |
| --- | --- | --- | --- |
| `claude-haiku-5-5` | 8: care and travel, both arms (old descriptions at `fa5b38b`, B.1's at `feature/expertise-b1`) | 8 of 8 | $0.0011 |
| `gpt-6-luna` | 4: care, both arms | 4 of 4 | $0.0014 |

The first Haiku smoke found that models often open a skill with `cat` in bash rather than the read tool, so those runs found no choice. A `SKILL.md` read by either tool now decides and stops a routing run, with a test. Pi's `openai` provider reached `gpt-6-luna` through the proxy; the ledger priced it from `genai-prices` 0.2.4, and Pi's own figure matched.

## Spend and keys

| Round | Ledger USD |
| --- | ---: |
| `h3-haiku` | 0.7614 |
| `h3-calibrate` (judge only) | 0.3097 |
| `b2-smoke`, both runs | 0.0097 |
| `b2-luna` | 0.0014 |
| **Ledger total** | **1.0822** |

- Every round shared one ledger on `devcrew4-x84`.
- Each ledger line is a model call, with the provider-reported token counts priced at the list prices in `evals/harness/models.json`. Pi's own cost figure matched it on every line.
- The provider's account-level usage pages need the owner's console. This builder has no admin key, so they were not compared here.
- The authorization is USD 200, and the runner stops at 190, leaving USD 198.92 of the authorization.

After the rounds, every output file on `devcrew4-x84` was searched for the two key values with `grep -rlF` on that host, listing file names only. Across 7,409 files there were 0 matches for either key.

## Not done in this step

- Opus and Sonnet ran no behavior cases. They run in B.2 and G, under the same ceiling.
- The runner's exit code and the live `pi --version` comparison are proved only on lanes with the image, not in the unit tests.
