# Workflows

The step-by-step workflow of the legal-self-help skill. `SKILL.md` keeps the rules
and a one-line summary of each step.

## Workflow

1. **Triage.** Ask for every page of every paper. `legal triage --say
   "<owner's words>" [--text <file>] --where <place> [--role
   plaintiff|defendant] [--court-date <date>] [--deadline <date>]`. Tell the
   owner the level and any stop before anything else
   (`references/triage.md`).
2. **Open a case.** `legal case add --label "<short name>" --issue <issue>
   --where <place>`. Log every paper with `legal evidence add` and every
   date with `legal date add` (`references/evidence.md`).
3. **Find the rules and dates.** `legal rules --where <place> --topic
   <topic>`, `legal rule <id>`, `legal deadline <id> --from <date>`. If a
   paper prints an earlier date, the earlier date wins.
4. **Draft.** A data-rights request: `legal request`
   (`references/data-rights.md`). A demand letter: `legal demand --facts
   <file>` (`references/letters.md`). Small claims: `legal smallclaims
   <state>` and `legal checklist <name>` (`references/small-claims.md`).
5. **Check and hand over.** `legal lint <draft> --evidence <file>`. Give
   the owner the draft, where to send it, the deadline, and what to keep as
   proof. When sent, `legal log <case> --what "<sent how>" --on <date>`.
6. **Follow up.** `legal due` lists late and coming dates; offer a weekly
   schedule that runs it. When help is needed, `legal summary <case> --out
   <file>` and `legal help` (`references/getting-help.md`).
