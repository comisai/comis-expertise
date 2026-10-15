# Where openings come from

The best source is the employer's own job board. Its postings are current,
complete and allowed to be read, and an application there reaches the
employer directly.

## Employer boards

`jobs watch <careers-url>` recognizes boards hosted by these vendors and
reads their public job lists:

| Board | Careers address looks like |
| --- | --- |
| Greenhouse | `job-boards.greenhouse.io/<name>` or `boards.greenhouse.io/<name>` |
| Lever | `jobs.lever.co/<name>` |
| Ashby | `jobs.ashbyhq.com/<name>` |
| Workable | `apply.workable.com/<name>` |
| SmartRecruiters | `careers.smartrecruiters.com/<name>` |
| BambooHR | `<name>.bamboohr.com/careers` |
| Personio | `<name>.jobs.personio.de` |
| Teamtailor | `<name>.teamtailor.com` |
| Breezy | `<name>.breezy.hr` |
| Rippling | `ats.rippling.com/<name>` |

When a company's careers page sits on its own domain, open it and look for
links or "Apply" buttons pointing at one of these hosts; then add it as
`jobs watch <board>:<name> --company "<name>"`.

Not readable here:

- **Workday** lists jobs only through a form-style request. Ask the owner to
  paste the posting text and run `jobs add <url> --company ... --title ...
  --text <file>`.
- **LinkedIn, Indeed, Glassdoor, ZipRecruiter** forbid automated access in
  their terms. When the owner shares a link from one, search for the
  company's own careers page and add the posting from there.

## Feeds

`jobs feed <name> --search <words>` reads keyless feeds, at most once an
hour each. Credit the source and link to the original posting whenever you
show its jobs; Remotive and Himalayas forbid republishing their jobs
elsewhere.

| Feed | Covers |
| --- | --- |
| `remotive` | remote jobs, mostly tech and marketing |
| `remoteok` | remote jobs, mostly tech |
| `himalayas` | remote jobs with salary and time-zone limits |
| `jobicy` | remote jobs by industry and region |
| `arbeitnow` | Europe, especially Germany |
| `weworkremotely` | remote jobs |
| `hn` | the monthly Hacker News "Who is hiring?" thread |

## Finding target employers

Watching thirty employers that fit beats reading a thousand postings.

1. Ask the owner for companies they admire, competitors of their past
   employers and local employers in their field.
2. Use `comis search` for lists: "<industry> companies in <city>",
   "<industry> startups hiring", industry association member lists.
3. For each, find the careers page and its board, then `jobs watch` it.

## Regular checks

Offer the owner a weekly schedule with `jobs scan --check` as its check. It
prints one line per new matching posting and nothing when nothing changed,
so a quiet week costs no model call. A board that fails prints a `failed`
line instead of looking empty.

## Postings that are not what they seem

- **Scams.** Never continue with a "job" that asks the owner to pay, to buy
  equipment and be reimbursed, to cash a check and send money back, to
  reship parcels, or that starts with an unsolicited text or chat message
  offering easy money for simple tasks. Tell the owner why.
- **Stale or ghost postings.** See the legitimacy signals in
  `evaluation.md`. `jobs show` reports the posting's age and how often the
  same title was reposted.
- **Recruiter and agency postings.** "Our client" means the employer is
  hidden. Ask the owner before preparing anything, so the same job is not
  sent twice through two channels.
