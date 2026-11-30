# Workflows

`SKILL.md` keeps the rules and a one-line summary of each workflow; the steps are here.

## Workflow

1. **Year and household.** Ask which tax year. Run `credits years` if
   unsure what is supported. Confirm the filing status and who lives in
   the home with `references/qualifying-child.md`.
2. **Facts.** Ask for the documents in `references/review.md` (Documents
   to gather). Take amounts from the documents, not from memory.
3. **Screen.** Run `credits check --year <y> --status <s> --earned <n>
   --agi <n>` with whatever else is known: `--children` (ages at year end,
   `s` for a full-time student, `d` for disabled, such as `4,9,20s`),
   `--investment`, `--care-expenses`, `--retirement-contributions`,
   `--tax`, `--age`. Each credit comes back `likely`, `check` (a deciding
   fact is missing), `ask` or `no`, with a low and high estimate, the form
   line and the rule. Turn the `unknown` list into short questions for the
   owner, then run it again with the answers.
4. **Explain.** For each credit worth having, run its command (`credits
   eitc`, `credits ctc`, `credits care`, `credits saver`, `credits ptc`)
   with the same flags. It shows the working line by line. Read the
   matching reference before explaining it.
5. **Review a prepared return.** Run `credits template --year <y>`, fill
   the file from the owner's facts and the return's credit lines (the
   template names each line for that year), then `credits review <file>`.
   Present each finding as a question for the preparer, never as an error.
   See `references/review.md`.
6. **Hand over.** Give the owner the credits table, the open questions and,
   if they want one, a short draft note to their preparer that they send
   themselves. If a credit was missed on a filed return, say that Form
   1040-X can claim it (`references/help.md`).
