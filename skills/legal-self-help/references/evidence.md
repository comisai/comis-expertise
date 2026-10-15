# Evidence log and case tracker

The tracker lives in
`${XDG_STATE_HOME:-$HOME/.local/state}/comis-legal-self-help/legal-self-help.db`.
It keeps short labels, dates and file paths. It never copies a file.

## Commands

```
legal case add --label "<short name>" --issue <issue> [--where <place>] [--role plaintiff|defendant] [--stops <ids>]
legal case list [--all] | show <case> | close <case> --outcome "<note>"
legal date add <case> --on <date> --what "<what is due>" [--basis "<where the date came from>"]
legal date add <case> --rule <rule id> --from <date> [--received <date>] [--other-county]
legal date done <case> <date id>
legal evidence add <case> --what "<item>" --kind <kind> [--on <date>] [--file <path>] [--source "<where from>"]
legal evidence list <case>
legal log <case> --what "<what happened>" [--on <date>]
legal timeline <case>
legal due [--within <days>]
legal summary <case> [--out <file>]
```

Kinds: document, photo, message, receipt, contract, notice, witness,
recording, other.

## How it helps

- `evidence add --file` records the file's path and SHA-256 fingerprint.
  `evidence list` checks each file again and marks it `same`, `changed` or
  `missing`, so an edited copy shows.
- `due` sorts open dates into late, today, tomorrow, within 3, 7 and 14 days,
  and later, the warning steps the legal-clinic plugin's deadline skill uses.
  Offer the owner a weekly schedule that runs it.
- `timeline` merges events, dated evidence and deadlines in date order.
- `summary` writes a one-page brief for a lawyer or legal aid office.

## Privacy

- Labels and notes hold no Social Security, account or card numbers; the
  tracker refuses text that looks like one.
- Keep the papers in the owner's own folders. The log points to them.
- Health, immigration and family details stay in the owner's files, not in
  labels.

## Good evidence habits

`legal checklist evidence` lists them: originals kept safe, dates on
everything, whole message threads, photos before repairs, notes of calls
written the same day, nothing edited, and the state's rules checked before
recording anyone.
