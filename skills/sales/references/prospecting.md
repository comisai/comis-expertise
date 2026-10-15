# Finding prospects

No paid data tool is needed to build a good small list. Small, sharp lists
of fifty or fewer reply far better than large blasts.

## Sources, in order

1. **Map listings.** For local trades and practices, `sales discover <trade>
   --near <place> [--radius <km>]`. OpenStreetMap maps premises, so
   service-area trades (roofers, plumbers) are thin; treat it as a start.
   It records `NO_WEBSITE` for listings without a site.
2. **Search.** `comis search` with the queries below finds companies, team
   pages and published addresses. Add each company with
   `sales add <name> --website <url> --source <url>`.
3. **The company's own site.** Team, about, leadership and careers pages
   name people, titles and open roles. Read them with the `read` skill.
4. **Job boards.** A posting for a role the owner's product supports is the
   strongest sign of a need. Record it with `sales note <company>
   HIRING_ROLE "<title>" --source <url>`.
5. **Replies.** "I'm not the right person" is a lead. Ask who is, and
   whether they would make an introduction.

## Search queries

Replace the angle-bracket parts.

```text
"<industry>" company "<city>"
"<industry>" "<city>" "our team" OR "meet the team"
site:<domain> team OR about OR leadership
site:<domain> careers OR jobs
"@<domain>" email
"<first name> <last name>" "<company>"
"<industry>" "hiring" "<role>" "<city>"
```

Search results that show a public profile snippet are fine to read. Never
sign in to a site to see more; the Gate holds the owner's sessions, and
signing in is the owner's step.

## Trigger events

Signs that a company may be ready to buy now:

1. a new hire or open role in the area the owner sells into;
2. a new location, a new service line or a launch;
3. a leadership change in the buying department;
4. a visible tool change on the site;
5. a public funding announcement or a large new contract.

Record each with `sales note` and the page that shows it. A trigger without
a source is a guess.

## Email patterns

Most companies use one pattern for everyone. In order of how common they
are: `{f}.{l}`, `{f}`, `{f}{l}`, `{fi}{l}`, `{fi}.{l}`, `{f}_{l}`,
`{f}-{l}`, `{l}.{f}`. One published address teaches the pattern for the
whole company: run `sales email learn <address> <first> <last>`.

Google Workspace and Microsoft 365 host most business mail and accept every
address when mail arrives, so probing a mail server proves nothing. A built
address stays a `guess` until the site publishes it or a verification
service confirms it. `sales mx <domain>` shows the host and what that
means for a guess.
