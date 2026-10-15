# Client onboarding and engagement

## The firm, first

In the first session, ask the owner, one question at a time, and keep the
answers in `firm.md` next to the store
(`${XDG_STATE_HOME:-$HOME/.local/state}/comis-accounting-firm/`):

- the firm's name, the professionals who sign returns and their
  designations (CPA, EA, attorney, or an annual filing season participant);
- the client portal or other secure channel documents must come through;
- who approves client messages, and the hours the firm sends them;
- the services the firm offers and the states it files in;
- whether a WISP exists and when it was last reviewed (`firm wisp review`);
- where the assistant's model runs (on the firm's own hardware, or which
  provider), because it decides the section 7216 question (consent-and-ai.md).

Never ask for, store or repeat client SSNs, bank numbers or passwords.

## Adding a client

```
firm client add user_a --name "Alex Example" --entity individual --contact user_a@example.com
firm client add user_b --name "Example Partners LP" --entity partnership --year-end-month 12 --first Sam
```

| Entity | Files | Notes |
| --- | --- | --- |
| individual | Form 1040 | Also a sole proprietor or a single-member LLC treated as disregarded |
| s-corp | Form 1120-S | A corporation or LLC with an S election |
| partnership | Form 1065 | A multi-member LLC taxed as a partnership |
| c-corp | Form 1120 | |
| nonprofit | Form 990 series | |

How an LLC is taxed is a fact to confirm from its returns or elections,
never a guess. Use a neutral id; the name stays in the store, not in task
titles or notes.

## Engagements

One engagement is one client, one kind and one tax year (the year the tax
year begins): `firm engage user_a 1040 --year 2026 --tags wages,brokerage`.
Payroll and Forms 1099 the firm files for a business client are separate
engagements (`payroll`, `1099`). Record an extension or a filing only after
the preparer has done it: `firm extend`, `firm filed`.

## The engagement letter

`firm engagement --list` shows the services; `firm engagement <service>
[--client <id>]` writes an outline from `data/engagement.json`. The outline
lists the sections a letter covers: scope and exclusions, what the client
provides and by when, the client's responsibility for accurate
information, prompt notice of errors (31 CFR 10.21), deadlines and
extensions, fees, return of records (31 CFR 10.28), confidentiality and data
security, AI use, and signatures. The service part adds, for example, the
Form 8879 e-file authorization and the client's copy of the return
(26 CFR 1.6107-1).

The outline is not a letter. The owner writes or adapts the final text, and
a lawyer reviews it if the owner wants. No AICPA or other copyrighted
template is reproduced.

Two things never go inside the letter's body:

- a **section 7216 consent**: it is a separate signed document, which may
  be attached to the letter (`firm consent draft`, consent-and-ai.md);
- a **power of attorney**: Form 2848 (representation) or Form 8821
  (information only) is its own IRS form.

## AI use in the letter

Tell the client plainly what software and AI assistants do, that a
professional reviews every output, where client data is processed and
stored, and whether any provider is outside the United States. If tax
return information goes to a provider the regulations do not allow without
consent, the client signs a consent first.
