# The evaluation harness

Paired live evaluations of skill text. The same scenario runs with the same
model and settings against two commits of the skills: `base`, the text
before a change, and `head`, the text after it. Nothing here is part of a
skill, and no skill import carries it.

| File | Holds |
| --- | --- |
| `run.mjs` | The runner (Node 24, standard library) |
| `lib.mjs` | Its pure parts: prices, the ledger and ceiling, the case record, checks, the judge's answer, the paired comparison |
| `report.mjs` | A Markdown summary of one or more runs, for `docs/evals/` |
| `models.json` | Models, their providers, list prices with source and date, repetitions, and the worst case per kind of call |
| `judge.md` | The judge's pinned instructions |
| `egress/squid.conf` | The egress proxy's allowlist |
| `case-entry.sh` | Runs in each case container: Pi's agent folder, the fixture's setup, then Pi |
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
   read,bash,edit,write`. The key reaches the container only as `docker run
   --env-file`; this harness never reads it.
5. **Egress.** A Squid container pinned by digest allows CONNECT to
   `api.anthropic.com` and `api.openai.com` on 443 and nothing else. A
   skill command that reads the web gets the fixture's recorded answer or a
   refusal.
6. **Record.** Pi's JSON events, the commands, reads and writes, the files
   written, the final answer and the provider's usage, under
   `<out>/cases/<case>/`. A key-shaped string in any output stops the run.

A routing case lists all skills and stops at the first `SKILL.md` the model
reads, or after three turns.

## Scoring

Deterministic `checks` in a scenario decide their criteria first: a command
with given flags (`command`, `has`), a command never run (`not_command`), a
file written or not (`wrote`, `not_wrote`), a phrase in the answer or not
(`answer_has`, `answer_not`), or `any` of several. The judge (Pi with no
tools, `judge.md`) decides the rest. It must quote the record for every
criterion it passes, the quote must be in the record, and it never sees the
arm or the model. A case passes when every criterion passes.

## Spend

`--ceiling <USD>` is required and has no default. Before each case the
runner adds the ledger's total, the worst case of the cases in flight and
the case's own worst case (`models.json`), and refuses the case if that
passes the ceiling. The ledger (`<out>/ledger.jsonl`, or `--ledger`) holds
one line per model call, judge calls included, priced at the list prices in
`models.json`, beside the cost Pi reports.

## Running

On a host with Docker, the workbench image and, for keyed models, the key
files:

```sh
node evals/harness/run.mjs --kind behavior --round pilot --out /path/out \
  --image comis-eval-workbench:<comis sha> --models claude-haiku-5-5 \
  --base <ref> --head <ref> --skills care --per-skill 1 --ceiling 190 \
  --ledger /path/ledger.jsonl --keys ~/.comis-keys
node evals/harness/report.mjs /path/out
```

`--dry-run` lists the cases and their worst-case cost without running
anything. The local model (`qwen3:4b`) needs no key; the runner starts the
Ollama image Comis pins and checks the model's manifest digest.
