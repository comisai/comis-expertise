# Security policy

An owner imports these skills into their own assistant, and a skill's
commands run on the owner's documents. We treat every vulnerability report
as confidential and fix it in private before disclosure.

## Supported versions

There are no releases. An owner imports a skill at a commit, so reports are
checked against `main` or the commit you name.

## Report a vulnerability

**Do not open a public issue, discussion or pull request for a
vulnerability.**

- **Preferred:** open the repository's
  [Security tab](https://github.com/comisai/comis-expertise/security) and
  choose **Report a vulnerability**. This creates a private advisory that
  only the maintainers and you can see.
- **Fallback:** email **security@comis.ai**. Email is not encrypted, so do
  not send live credentials or personal data.

Please include:

- the skill, the command and the input that shows the problem;
- the steps to reproduce, against `main` or a named commit;
- any fix you suggest.

We will confirm that we received the report, assess it, and agree on a
disclosure date with you. Reporters are credited in the advisory unless they
prefer to stay anonymous.

## Scope

These are in scope:

- a command that sends the owner's data to a host its skill does not list
  in [README.md](README.md) and `tools/findings.json`;
- a command that downloads or runs code it reads, or that a crafted input
  file can make run code;
- a file a command writes outside the skill's own store or the path the
  owner gave it;
- a check that is meant to keep a secret out of a store or a draft, such as
  the password check in `estate` or the identifier check in `care`, and
  lets it through;
- a skill that tells the agent to skip the owner's review, send without the
  owner, or ask for a password;
- a skill that passes `tools/check` but that Comis's importer would refuse,
  or the reverse.

These are out of scope:

- a rule, a figure or a deadline that is wrong or out of date. That is a
  bug, not a vulnerability: open an issue with the primary source;
- prompt injection that changes what the agent says or proposes, when every
  point above still holds. In Comis, what an agent can do is decided by the
  owner's rules at the Gate, not by a skill;
- vulnerabilities in the public services a skill reads, or in the projects
  it adapts. Report those upstream.
