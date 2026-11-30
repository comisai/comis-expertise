# Workflows

The step-by-step workflows of the accounting-firm skill. `SKILL.md` keeps the rules
and a one-line summary of each.

## Workflows

**Season setup.** `firm client add <id> --name "<name>" --entity <entity>`;
`firm engage <id> <kind> --year <year> --tags <tags>` from last year's
return; `firm doc add` for each specific payer. Kinds: 1040, 1120-S, 1065,
1120, 990, payroll, 1099.

**Chasing documents.** `firm missing` lists what is missing. `firm remind
<id> <kind> --year <y> --firm "<firm>" --portal "<portal>" [--channel
message]` drafts the next stage of a four-step ladder. After the owner
sends: `firm sent <reminder-id>`. When a document arrives: `firm doc
received`. Offer the owner a weekly schedule that runs `firm due` and
`firm missing`.

**Deadlines.** `firm deadlines --client <id>` or `--kind <k> --year <y>`.
`firm due --within 30` across all clients, with notices, close tasks and the
WISP review. Record extensions and filings only after the preparer acts:
`firm extend`, `firm filed`. Enter an IRS disaster postponement with
`firm postpone add`. `firm thresholds --year <y>` gives Form 1099
thresholds; `firm boi` the federal BOI status (references/deadlines.md).

**IRS notices.** `firm notice scan <file>` or `firm notice show <number>
--date <notice date> [--due <printed date>]`; `firm notice log`; `firm
notice draft <number> --client <id> --date <d> [--to client]`. The preparer
completes every `<<marker>>` and signs (references/notices.md).

**WISP.** `firm wisp init`, fill the answers with the owner, `firm wisp
build <answers>`, then `firm wisp review` each year and `firm wisp
reviewed` (references/wisp-and-safeguards.md).

**Consents and engagement letters.** `firm consent draft` and `firm consent
check` for section 7216; `firm engagement <service>` for an outline
(references/consent-and-ai.md, references/onboarding.md).

**Month-end close.** `firm close start <id> --month <YYYY-MM>`, `firm close
rec --bank <csv> --ledger <csv>`, `firm close done`
(references/month-end-close.md).
