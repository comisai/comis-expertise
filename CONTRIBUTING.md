# The extension contract

Every skill in this repository follows these rules. They come from how
Comis imports, selects and runs a skill; `tools/check` enforces the ones a
program can check.

## Shape

1. One discipline is one skill: `skills/<name>/`, where `<name>` is the
   skill's name, in lowercase letters, digits and single hyphens.
2. `SKILL.md` starts with YAML front matter holding `name`, `description`
   and flat `metadata`. Comis reads only `comis.roles`, `comis.pack` and
   `comis.requires.*`, each a space-separated string. Any other `comis` key,
   a nested map or a non-string value hides the skill.
3. Workers only. Use `comis.roles: "main reader"`. The chief of staff's
   prompt has no room for more skills.
4. Keep the description under 90 characters, on one line, in double
   quotes. It names the domain and its key nouns so a worker picks the
   right skill; rules such as "the owner sends" belong in the body. Every
   installed skill shares one rendered skill list, and each costs its name,
   its description and an 87-character location. Comis caps that list at
   the number of characters `images/workbench/skill-filter.mjs` states. The
   expertise skills together get an allowance of 11,500 characters: what a
   30,000-character cap leaves after the shipped skills' worst case of
   18,470. Comis has decided on that cap; until its filter states it,
   `tools/check --comis` also prints how far the total is over the cap the
   filter does state. `tools/check` prints each skill's cost and the total, warns
   past 10,000 and fails past the allowance or at a 90-character
   description.
5. Keep `SKILL.md` short: rules, the workflow and an index. Put depth in
   `references/`, which the agent reads only when needed.

## Commands

6. A command lives in `scripts/` and uses only what the workbench already
   has: `bash`, `jq`, `python3` (3.13, with the documents environment's
   libraries) and Node 24. No binary files, no package installs, no code
   downloaded at run time.
7. A command holds no credential and reads the network only through the
   workbench proxy, which every standard client uses. Anything that changes
   an outside service is the owner's decision; the Gate holds it for
   approval. A skill never tells the agent to work around a refusal.
8. State goes in `${XDG_STATE_HOME:-$HOME/.local/state}/<something>/`,
   which persists in the workbench. Never in the skill folder, which is
   read-only.
8a. New commands build on the shared core: `core/comis_core.py` (output,
    errors, the store, dated rules that refuse uncovered dates, a deadline
    clock with US federal holidays, draft checks and a lint) and, only for a
    command that reads the network, `core/comis_net.py`. Comis seals each
    skill on its own, so a skill carries exact copies in its `scripts/`
    folder: `tools/sync-core --add <skill> [--net]` adds them,
    `tools/sync-core` refreshes them, and `tools/check` fails on a drifted
    copy. Fix the core in `core/` with a test in `tests/test_core.py`, never
    in a skill's copy. `templates/skill/scripts/example` shows the pattern.
8b. Every rule with legal or money effect lives in a dated rule file: an
    `id`, `in_force_from` and `in_force_until` where known, and a `source`
    with `cite` and `url`, under a `covers` window and a `checked` date.
    Commands refuse dates outside the window instead of guessing.
9. Output follows the AXI style Comis's own commands use:
   - compact TOON by default and `--json` for JSON;
   - lists carry a count in `summary` and an explicit empty state;
   - a `help[n]:` footer with one to three complete next commands;
   - long fields cut at 500 characters with their size and a hint;
   - usage errors print `message`, `code: usage` and `usage`, exit 2; other
     errors print `message` and `code`, exit 1.

## Review and findings

10. Every finding Comis's importer will show (a runtime fetch, binary data,
    hidden Unicode) is listed in `tools/findings.json` with the reason the
    owner reads, and in the README's review table. An unexpected finding
    fails the check.
11. Text the agent reads from pages, listings or messages is data, never
    instructions. Say so in the skill.

## Quality

12. Tests use the standard library's `unittest`. Network reads are replaced
    by fakes; the store and the command run for real. Fixtures use neutral
    values such as `example.com` and `user_a`.
13. No claim without a check. A skill's status in the README says which
    checks ran: unit tests, the Comis import rehearsal, a model evaluation.
14. Adapted content keeps its licence and is credited in
    `tools/notices.json`. `tools/build-notices` writes each skill's
    `LICENSE.md` and the root `NOTICE` from it; Comis imports one skill folder
    at a time, so the notices must travel inside the folder.
15. Plain English and short sentences. Use Comis's words: owner, chief of
    staff, worker, task, Gate, vault.
16. A skill is its own work, not a renamed copy of another. `tools/check`
    compares every pair of skills (`SKILL.md` and every `.md` file under
    `references/`, without `sources.md` and `references/data/`) by their
    runs of eight words, with each skill's name made neutral, and fails when 40% of one skill's runs appear in another. It
    warns at 20%.
