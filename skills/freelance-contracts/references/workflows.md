# Workflows

The step-by-step workflows of the freelance-contracts skill. `SKILL.md` keeps the rules
and a one-line summary of each.

## Workflow: a new client

1. **Pick.** `contract agreements`; match the work to `psa` (first
   project), `sow` (later project), `mnda` (talks first) or `dpa` (EU or UK
   personal data). See `references/agreements.md`.
2. **Ask.** `contract fields <agreement>` lists every field;
   `contract fields <agreement> --skeleton > answers.json` gives a file to
   fill. Ask the decisions in plain words: Governing Law, the General Cap
   Amount, Time of Assignment, payment days, publicity.
3. **Shape the SOW.** Every deliverable gets an acceptance criterion the
   client can check and a date; list what is not included and the rounds
   of revisions (`references/sow.md`).
4. **Check.** `contract check answers.json --place <NYC|NY|IL|UK> --home
   "<where the owner works>"`. Fix every error; tell the owner each
   warning and let them decide.
5. **Write.** `contract new <agreement> --answers answers.json --out
   <file>.md [--docx]`. Show the owner the cover page and the warnings. Run
   `contract lint <file>.md --kind document`.
6. **Hand over** the file and a short cover email the owner can send.

## Workflow: the client sends its own contract

1. Get the whole contract and every exhibit it mentions.
2. `contract review <file> --home "<state or country>"`.
3. Explain the "read closely" clauses first, then the rest, then what was
   not found. Use `references/client-paper.md` for the plain-language
   meaning and the questions.
4. Draft the owner's reply as a short list of requested changes with
   reasons. Recommend a lawyer when the stakes call for it.

## Workflow: rates and getting paid

- **Rate.** `contract rate --take-home <n> --tax-rate <owner's estimate>
  --expenses <n> --billable-share <share>` (or `--billable-hours`). Ask for
  every input; the defaults for hours and weeks off are shown as
  assumptions. `--check <rate>` tests a rate (`references/rates.md`).
- **Invoices.** `contract invoice add --number <n> --contract <id>
  --amount <n> --issued <date>`; `contract invoice list` shows what is due
  a reminder. `contract chase <n> --name "<owner>" --pay-link <link>`
  drafts the next reminder; show it to the owner; after they send it,
  `contract invoice log <n> reminder`. Log promises, disputes and payments
  (`references/getting-paid.md`).
- **Laws.** `contract laws --place <NYC|NY|IL|UK>` lists freelance-payment
  laws with sources.
