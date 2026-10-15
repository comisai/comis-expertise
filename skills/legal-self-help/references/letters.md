# Letters

Every letter is the owner's: their facts, their name, their decision to
send. The worker assembles and checks; the owner edits, signs and sends.

## A demand letter

`legal demand --facts <file> [--where <state>] --out <file>` builds the
letter from a JSON facts file, so every fact comes from the owner:

```json
{
 "date": "2026-10-15",
 "from": {"name": "User A", "address": "1 Example Street\nAustin, TX 78701"},
 "to": {"name": "Example Property LLC", "address": "2 Example Road\nAustin, TX 78702"},
 "subject": "Return of my security deposit for 1 Example Street",
 "facts": ["I moved out on 2026-08-31 and gave you my forwarding address in writing that day.",
           "I have not received the deposit or a list of deductions."],
 "items": [{"what": "Security deposit", "amount": 1500}],
 "ask": "Please return the deposit of $1,500",
 "respond_by": "2026-10-29",
 "rules": ["tx-deposit-return"],
 "enclosures": ["Lease", "Move-out photos dated 2026-08-31"],
 "next_step": "If we cannot resolve this, I may file a claim in small claims court."
}
```

- `facts`: one dated fact per line, in order. No adjectives, no guesses.
- `items`: each part of the amount; the total is computed.
- `rules`: rule ids from `legal rules`; the letter quotes the citation and
  the rule's first sentence, nothing more. With `--where`, a rule from
  another state is refused, and a total above that state's small-claims
  limit is flagged.
- `respond_by`: the owner's choice, not a legal period; under seven days
  draws a warning.
- `next_step`: optional, and only a lawful civil step the owner is ready to
  take.

## Tone

- Short, dated, factual. Ask for one clear thing.
- No threats of criminal action, arrest or jail, ever. No claims of
  certainty. `legal lint` refuses these.
- No legal conclusions such as "fraud", "bad faith" or "illegal": state
  what happened and quote the rule. `legal lint` warns on them.
- No Social Security, account or card numbers. `legal lint` refuses them.

## Checking a draft

`legal lint <draft> --evidence <file> [--evidence <file>]` reports:

- errors: unfilled placeholders (text in square brackets starting with
  "your", "company", "address" and the like), identifiers, banned phrases,
  open `[VERIFY]` markers, and numbers none of the evidence files show;
- warnings: legal conclusions, em dashes, exclamation marks, stock phrases;
- names to check against the papers.

A rule the draft cites backs its own citation and figures. A demand facts
file backs the total of its items.

## Sending

The owner sends. Certified mail with a return receipt, or email with the
company's acknowledgment, gives proof of the date. Record it:
`legal log <case> --what "demand letter sent by certified mail" --on <date>`,
and add the reply date: `legal date add <case> --what "Reply to demand"
--on <date> --basis "set in the demand letter"`.

## Data-rights letters

See `data-rights.md`. `legal request` fills the templates in
`data/templates.json`.
