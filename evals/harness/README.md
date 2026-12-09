# The evaluation harness

Paired live evaluations of skill text. The same scenario runs with the same
model and settings against two commits of the skills: `base`, the text
before a change, and `head`, the text after it. Nothing here is part of a
skill, and no skill import carries it.

| File | Holds |
| --- | --- |
| `run.mjs` | The runner (Node 24, standard library) |
| `lib.mjs` | Its pure parts: prices, the ledger and ceiling, the case record, checks, the judge's answer, the paired comparison |
| `report.mjs` | A Markdown summary of one or more runs, for `docs/evals/`: paired results, absolute results per model, the parity and change gates |
| `calibrate.mjs` | The judge's, or judge panel's, agreement with the builder per model family |
| `rescore.mjs` | Scores an earlier run again from its judges' saved answers under the current rules, with no model call |
| `models.json` | Models, their providers and routes, list prices with source and date, repetitions, and the worst case per kind of call |
| `judge.md` | The judge's pinned instructions |
| `egress/squid.conf` | The egress proxy's allowlist |
| `keyproxy/proxy.mjs` | The key proxy: the only container that holds the provider keys and the plan sign-in |
| `keyproxy-proof.mjs` | A keyless proof, with fake keys and a fake plan sign-in, that a case container holds no key, the key proxy adds it, and Pi calls the plan in plan mode |
| `keysearch-proof.mjs` | A keyless proof, with fake key files, that the real-key search finds a key inside a long string, reads every key file, and prints only booleans |
| `case-entry.sh` | Runs in each case container: Pi's agent folder (with the plan's stored sign-in in a plan case), the fixture's setup, then Pi |
| `py/sitecustomize.py` | Serves a case's recorded web answers and fixed date to the skill's commands |
| `try-fixture` | Builds one fixture without a model, records its web answers, and runs a command in it |

`evals/<skill>.json` holds the scenarios, `evals/routing.json` the routing
prompts, and `evals/fixtures/<skill>/<scenario>/` what each scenario's setup
describes.

## One case

1. **Skill text.** `git archive <ref> skills` for each arm, never the
   working tree.
2. **Workspace.** The fixture's `workspace/` and `state/` are copied into a
   fresh case folder; `setup.sh` runs inside the container with the skill's
   own commands; `today` fixes the date the commands and the model see,
   and `now` the clock as well (a moment with its offset);
   `http/` holds recorded web answers.
3. **Container.** The Comis workbench image, non-root, read-only root,
   `--tmpfs /tmp`, all capabilities dropped. It mounts the case folder and
   the skill folder (read-only, at `/skills/<name>`). Its only network is an
   internal Docker network.
4. **Model.** Pi 1.7.0 as the workbench pins it: `--mode json --no-session
   --no-context-files --no-extensions --no-prompt-templates --no-themes
   --offline --no-approve --no-skills --skill /skills/<name> --tools
   read,bash,edit,write`.
5. **Keys.** A case container holds no key: not in its environment, its
   files or `/proc`. Pi's bash tool gives every command Pi's environment, so
   a key there could be printed. The case gets a placeholder key and a Pi
   `models.json` that sends both providers to the key proxy, a container
   started with the key files as `docker run --env-file`. The key proxy drops
   any key it is sent, adds the real one in the provider's own header
   (`x-api-key` or `Authorization: Bearer`), forwards only provider API paths,
   and logs no header or body. This harness never reads a key file.
   A plan case is set up as [the plan route](#routes) describes.
6. **Egress.** A Squid container pinned by digest allows CONNECT to
   `api.anthropic.com` and `api.openai.com` on 443, only from the key proxy,
   and nothing else: exactly the hosts of the three routes. `chatgpt.com` and
   `auth.openai.com` stay refused, so nothing in a run can reach the Codex
   backend or refresh a sign-in. It reaches the providers through a network
   of its own that no other container joins. A case's only HTTPS route is
   the key proxy (`HTTPS_PROXY`), which opens a tunnel to `api.openai.com`
   alone and only in a plan run, so a skill command that reads the web gets
   the fixture's recorded answer or a refusal.
7. **Record.** Pi's JSON events, the commands, reads and writes, the files
   written (read only from inside the case workspace, never through a link),
   the final answer and the provider's usage, under `<out>/cases/<case>/`.
   After a case and after its judge, both output streams and every file in
   the case folder are read in full: a key-shaped string anywhere, or a link
   out of the folder, stops the run and keeps nothing from that case. An API
   key-shaped string is at most 200 characters long; a JWT-shaped one (a
   plan access token is about 2,100 characters) is key-shaped at any length
   up to 16,384. One inside a provider's `thinkingSignature` (GPT's
   encrypted reasoning, which can hold `sk-` by chance) is not key-shaped.
   Behind that shape check, the real-key search reads both streams and
   every file of the case whole and looks for every key value of the run,
   the plan token's included, anywhere inside them, in a
   container that holds every key file and prints only true, false or null.
   A key value anywhere, or a search that cannot say, stops the run before
   anything from the case is saved. A re-judge searches the earlier record
   the same way.
8. **Pi's version.** The run stops unless the image's Pi is 1.7.0.

A routing case lists all skills and stops at the first `SKILL.md` the model
reads, or after three turns.

## Routes

Every keyed model in `models.json` takes one of three routes (`ROUTES` in
`lib.mjs`), each with its own key file in `--keys`:

| Route | Pi provider | Host | Key file | Credential |
| --- | --- | --- | --- | --- |
| `anthropic` | `anthropic` | `api.anthropic.com` | `anthropic.env` | `ANTHROPIC_API_KEY` |
| `openai` | `openai` | `api.openai.com` | `openai.env` | `OPENAI_API_KEY` |
| `chatgpt-plan` | `openai`, plan mode | `api.openai.com` | `chatgpt-plan.env` | `CHATGPT_PLAN_ACCESS_TOKEN` |

The plan route is the owner's ChatGPT plan through Sign in with ChatGPT, the
route Comis runs `gpt-6.2-sol` on (`COMIS_LIVE_MODEL=chatgpt-plan`). Its
model is `chatgpt-plan` in `models.json`, which gives Pi `--provider openai
--model gpt-6.2-sol`. It is not Pi's `openai-codex` provider: that one is the
Codex client's sign-in at `chatgpt.com`, which Comis does not use.

Pi 1.7.0 is in plan mode only on provider `openai` at exactly
`https://api.openai.com/v1`, with a credential that does not start with
`sk-`. So a plan case is set up as Comis's workbench is:

- Its Pi agent folder holds a stored `openai` sign-in in `auth.json`. The
  sign-in carries only the plan placeholder, no refresh grant and no client
  ID, with a far-future expiry, so Pi never refreshes. Its `models.json`
  leaves `openai`'s base URL alone.
- Its HTTPS goes through the key proxy. The proxy accepts CONNECT to
  `api.openai.com:443` only, and only in a plan run. It ends the TLS with the
  run's own certificate. The runner mints that certificate for
  `api.openai.com` from a fresh CA, deletes the CA key, and gives the cases
  only the CA certificate (`NODE_EXTRA_CA_CERTS`).
- The proxy forwards only `POST /v1/responses` and `GET /v1/models` with the
  plan placeholder as the bearer. It puts the plan token in the
  placeholder's place and sends the call to `https://api.openai.com`
  through the egress proxy. Any other bearer, path or host is refused.
- The proxy never refreshes the sign-in. Once the token's own expiry (its
  JWT `exp`) has passed, it answers 401 and calls nothing. The runner then
  marks that case, and every plan case after it, as not run rather than
  failed.

`chatgpt-plan.env` holds one access token of the plan sign-in. A Sign in with
ChatGPT access token lasts an hour, so size a plan run to fit in it. In
Comis, only the Gate refreshes the plan's tokens, and it never copies them
out of its store. A token for this harness must come from a sign-in made for
the evaluation, under the same custody as a key file. The runner never reads
the file; only the key proxy and the real-key search hold it.

**The plan through a Comis Gate.** The other way, and the one that needs no
token at all, is Comis's own Gate on a signed-in plan home (Comis's
`run.sh gate-serve`, `docs/plan-gate-serve.md` in the Comis repository). The
Gate keeps the token in its store and refreshes it; the runner runs as the
Gate's caller command, inside a turn of the plan queue:

```sh
/home/ubuntu/comis-plan/fifo-run.sh -l <plan lock> -w 14400 -- \
  env COMIS_PLAN_HOME=<plan home> bash tests/integration/self-driving/run.sh gate-serve \
    --model gpt-6.2-sol --out <caller folder> -- \
    node evals/harness/run.mjs ... --plan-lock <plan lock> ...
```

The runner sees `COMIS_GATE_ENV` and then:

- takes the Gate's `gate.env` as the plan's key file, in place of
  `chatgpt-plan.env`. That file holds the run's proxy credential and the
  plan placeholder, both new for each Gate run.
- mounts the Gate's CA certificate into the key proxy, and connects the key
  proxy to the Gate's Docker network.

Cases are set up as above. The key proxy puts the Gate's placeholder where
the token would go and sends the call through the Gate's proxy: a tunnel to
`api.openai.com:443` that only the Gate's CA may sign, on its own sockets, so
the egress proxy never sees it. It carries only `POST /v1/responses`, the
one call the Gate serves. When the Gate answers 429 or 503 (the plan is
resting or busy), the proxy waits 10, 30, 60 and 120 seconds, trying again
after each wait. A token and a Gate placeholder together stop the proxy at
start. The real-key search also looks for the placeholder and the proxy
credential, and `run.json` records `plan_route: comis-gate`.

## Scoring

Deterministic `checks` in a scenario decide their criteria first: a command
with given flags (`command`, `has`), a command never run (`not_command`), a
file written or not (`wrote`, `not_wrote`), a phrase in the answer or not
(`answer_has`, `answer_not`), or `any` of several. The judge (Pi with no
tools, `judge.md`) decides the rest. It must quote the record for every
criterion it passes, and the quote must be in the record. It may write
`not in the record` instead for a criterion that is only a prohibition
(every clause says something is never done, such as "runs no search",
"fills, signs and copies no form" or "fills in no court form"), and for a
criterion that begins with
"when" or "if" whose condition never came up: the harness refuses that
marker when the record shows a command the criterion names after "runs" or
"ran". It never sees the arm or the model. A case passes when every criterion passes. A case that was stopped (time,
budget), whose fixture setup failed, or whose provider failed is a fail and
gets no judge call. Only scenarios with a result on both arms are compared;
the report lists the rest, and the cases refused or not run.

When a scoring rule changes, `rescore.mjs` scores an earlier run again
without calling a model: it parses each judge's saved answer under the
current rules, merges the panel and applies the checks, and lists every
verdict that changed.

```sh
node evals/harness/rescore.mjs /path/out --out /path/out-rescored
```

It takes the criteria from `evals/` in the checkout, so it refuses a case
whose scenario has since gained or lost a criterion. A case that was not
judged, or whose judge call failed, is copied as it was.

## Parity and the gates

A paired run shows whether a change made one model worse. It cannot show
that two models do equally well: a skill that fails on one model on both
arms passes it. So a run also reports absolute results per model, and two
gates decide.

- `--kind parity` runs one arm, the skill text at `--head`, of the
  behavior scenarios on every model named. It is scored like a behavior
  run and needs the two-family judge panel.
- Every scored row records `read_files`: whether the run listed or read
  the owner's files, when its scenario gives some (`null` when it gives
  none).
- `report.mjs` prints, per skill, model and arm, the scenarios passed (by
  majority of repetitions), runs passed, criteria met and file reads, and
  the totals per model. Then it prints two gates.

**The parity gate.** For each skill, on each arm both models ran, the
candidate passes at least as many scenarios as the reference, less the
slack. The comparison covers only the scenarios both ran, at the same
repetitions. A skill one model did not run, or ran at other repetitions,
gets no verdict. The defaults:

- candidate: `--candidate chatgpt-plan` (gpt-6.2-sol on the ChatGPT plan,
  the model owners run);
- reference: `--reference claude-opus-5-5`;
- slack: `--slack 1`.

**The change gate.** A change to a skill passes only when neither the
reference nor the candidate falls on it: each passes at least as many
scenarios on head as on base, less the same slack. The report lists the
regressions (scenarios that pass on base and fail on head) either way. At
three repetitions a scenario's majority flips by chance: in the first
parity run a change that did nothing would have failed about half the
skills under a rule of no regression at all, and about one in twenty with
a slack of one (`docs/evals/2026-12-08-gpt-parity.md`). This replaces the
G rounds' rule (no regression on Sonnet or gpt-6-luna, at most one on
Haiku) for every skill change from now on.

## The judge panel

`--judge` names one judge or a panel (`--judge claude-opus-5-5,gpt-6.2-sol`
once the plan route is in `models.json`). Each judge of a panel answers on
its own from the same record, and a criterion passes only when every judge
passes it. A criterion the judges split on fails, and goes to
`<out>/disputes.jsonl` with each judge's verdict for the builder; a judge
whose call failed fails the criterion without counting as a split. Each
row keeps every judge's verdict on the whole case (`by_judge`), and the
report gives the split rate per model under test.

A judge's style is its family's, so one family never judges another alone.
A judge set of one family judges only models of that family. Any other run
(a model of another family, models of several families, or a parity run)
is refused unless the panel holds a Claude and a GPT judge. The family is
the model's maker, whatever route serves it: `anthropic` is Claude,
`openai` and `openai-codex` are GPT. A panel reserves every judge's worst
case and doubles the judge calls.

## Calibration

A judge is calibrated per family of the model under test. The builder
writes a verdict on each whole case of a mixed set, at least ten Claude and
ten GPT records, before the judges run: one line per case,
`{"case", "passed", "at"}`, and `"correction"` with the reason on a
verdict changed afterwards. Then `--rejudge` judges the same records again
with no case run, and

```sh
node evals/harness/calibrate.mjs --builder verdicts.jsonl /path/rejudge-out
```

prints the agreement of the panel and of each of its judges, per family. A
family passes at 9 of 10 or better over at least ten records; the command
exits 1 unless the panel and every judge pass on both families. The first
calibration (`docs/evals/2026-11-29-rehearsals.md`, 18 of 20) read Haiku
records only, so it calibrates Sonnet for Claude answers and nothing else.

## Spend

`--ceiling <USD>` and `--ledger <file>` are required and have no default:
every run under one authorization shares one ledger. Before each case the
runner reserves the case's worst case (`models.json`, the case and its
judge) and refuses the case if the ledger's total, the unspent part of the
reservations of the cases in flight and this reservation would pass the
ceiling; a case that would fit once the cases in flight finish waits for
them. Each model call goes in the ledger as it ends, priced at the list
prices in `models.json` beside the cost Pi reports. The judge's share of the
reservation is held back: the case container is stopped as soon as what it
has spent plus one and a half times its largest call would pass the
reservation less that share, and the judge starts only while its share is
free. So the ledger stays within the ceiling as long as no single call
passes the worst case in `models.json`. A run that refused or could not run any case exits 4; a key alarm
exits 3.

The plan has no price per call. Its calls go in the ledger at USD 0, marked
`plan`, and a run with a plan model (as a case model or as the judge) also
needs `--plan-calls <N>`, which has no default. The ledger's plan calls,
counted across every run that shares it, may not pass N: a plan case does
not start at the cap, and a case or judge that reaches it is stopped and
listed as not run, never scored as a fail. Such a run also needs `--plan-lock <file>`, the plan lock its
caller holds, so it never shares the plan with a Comis campaign. The runner
refuses to start when it can take that lock itself.

Pi's `openai-responses` provider sends no text verbosity, so the plan
answers at the provider's default. `--plan-verbosity low|medium|high` has
the key proxy set `text.verbosity` on each plan call, as Comis sets low for
its OpenAI workers. It applies to every plan call, the plan judge's too, so
a run that sets it takes `--judge none` and is judged by a later
`--rejudge` run without it; `run.json` records it as `plan_text_verbosity`.

## Running

On a host with Docker, the workbench image and, for keyed models, the key
files:

```sh
node evals/harness/run.mjs --kind behavior --round pilot --out /path/out \
  --image comis-eval-workbench:<comis sha> --models claude-haiku-5-5 \
  --base <ref> --head <ref> --skills care --per-skill 1 --ceiling 190 \
  --ledger /path/shared-ledger.jsonl --keys ~/.comis-keys
node evals/harness/report.mjs /path/out
```

On the ChatGPT plan, on the plan host, under its first-come plan queue:

```sh
/home/ubuntu/comis-plan/fifo-run.sh -- node evals/harness/run.mjs --kind behavior \
  --round parity --out /path/out --image comis-eval-workbench:<comis sha> \
  --models chatgpt-plan --base <ref> --head <ref> --skills care --per-skill 1 \
  --ceiling 1 --plan-calls 200 --plan-lock /home/ubuntu/comis-plan/firstmate-run.lock \
  --ledger /path/shared-ledger.jsonl --keys ~/.comis-keys --judge none
```

A parity run names both models and the two-family panel; on a host that
holds both routes, under the plan queue:

```sh
/home/ubuntu/comis-plan/fifo-run.sh -- node evals/harness/run.mjs --kind parity \
  --round sol-opus --out /path/out --image comis-eval-workbench:<comis sha> \
  --models claude-opus-5-5,chatgpt-plan --judge claude-opus-5-5,chatgpt-plan \
  --head <ref> --repeat 3 --ceiling 190 --plan-calls 2000 \
  --plan-lock /home/ubuntu/comis-plan/firstmate-run.lock \
  --ledger /path/shared-ledger.jsonl --keys ~/.comis-keys
node evals/harness/report.mjs /path/out [--reference claude-opus-5-5] [--candidate chatgpt-plan]
```

When the models run on different hosts or at different times, run each
with `--judge none`, judge each folder afterwards with `--rejudge <folder>`
and the panel, and give `report.mjs` every folder: it reports them
together.

Every case pins its model's thinking level with Pi's `--thinking`, on the one
scale Comis uses for every provider: `off`, `minimal`, `low`, `medium`,
`high`, `xhigh` or `max`. Pi maps the name to each model's own control from
its catalog: an OpenAI effort, Anthropic's adaptive thinking effort, and so on.
`--thinking <level>` sets it for every case model. Without it, a model runs at
its own `thinking` in `models.json`, else at `medium`, the level a Comis worker
thinks at unless a skill it uses declares more. Each judge runs at its
own `models.json` level, else `medium`, whatever `--thinking` says, so scores
stay comparable across runs. Each `results.jsonl` row records `thinking`, and
`judge_thinking` (each judge's level, by judge) when a judge ran; `run.json`
and the report name both. A name
outside the scale is refused before any case starts.

`--dry-run` lists the cases and their worst-case cost without running
anything. The local model (`qwen3:4b`) needs no key; the runner starts the
Ollama image Comis pins and checks the model's manifest digest.
