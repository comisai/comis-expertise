# Comis expertise

Skills that give an AI assistant the knowledge and the commands of a
discipline: appealing a health-insurance denial, screening a household for
benefits, running a trades shop's back office, and twenty more. They are
written for the workers of [Comis](#about-comis), a self-hosted assistant,
in the open [Agent Skills](https://agentskills.io) format, so other hosts
that read that format can load them too.

Each skill is a folder with a `SKILL.md`, reference files the agent reads
when it needs them, and an optional command in `scripts/` that needs only
`python3`. The command does the arithmetic, counts the deadlines and checks
the drafts, so the model does not do them from memory, and it prints short,
structured output. The owner imports a skill at a pinned commit, reviews
every file once, and can remove it at any time.

> [!IMPORTANT]
> **Information, not advice.** These skills cover tax, benefits, health
> insurance, debt, legal deadlines and money. They explain rules and figures
> from primary sources and draft letters for the owner to check, sign and
> send. They are not legal, tax, medical or financial advice, and no skill
> files, pays or sends anything itself. Most cover US federal rules and a
> few states; the table says what each one covers.
>
> Every rule with legal or money effect sits in a dated rule file that cites
> its source, and a command refuses a date its rules do not cover instead of
> guessing. Some data expires and needs a refresh; the
> [plan](docs/plan.md#data-that-expires) lists which.

> [!NOTE]
> **Status: early.** Every skill has unit tests and passes Comis's real
> importer. Its status names the model evaluations that ran: a routing
> evaluation of every skill's description, and for the 21 skills trimmed to
> 110 lines a paired behavior evaluation of the trimmed body against the
> original, on Claude Haiku and Sonnet and gpt-6-luna (Opus as well on the
> six longest). Those runs used Pi in the Comis workbench image, not a
> running Comis stack ([close report](docs/evals/2026-11-30-close.md)).
> That evaluation found no regression within each model; it did not
> compare models. Their absolute rates differed: gpt-6-luna passed 11% of
> runs, Haiku 27%, Sonnet 36% and Opus 44% on its five skills. Mostly luna
> did not read the owner's files, and the 21 skills now say to read them
> first ([parity diagnosis](docs/evals/2026-12-07-parity-diagnosis.md)).
> On the current text, in one paired run with a judge from each family,
> gpt-6.2-sol on the ChatGPT plan passed 32% of runs and Opus 47%. sol
> passes at most one scenario fewer than Opus on 14 of the 21 skills
> ([GPT parity](docs/evals/2026-12-08-gpt-parity.md)). Where it still
> trails, it words the workflow's offers its own way, and on a vague
> message it opens neither the owner's files nor the skill.

| Skill | What it does | Status |
| --- | --- | --- |
| [`sales`](skills/sales/SKILL.md) | Finds and researches business prospects, builds contact lists, drafts cold emails and replies for the owner to send. Adapted from [Harvey](https://github.com/ethanplusai/harvey). | Unit-tested; Comis import and selection rehearsed locally; routing evaluation passed on four models ([B.2](docs/evals/2026-11-29-routing.md)); already under 110 lines, so no behavior evaluation |
| [`job-search`](skills/job-search/SKILL.md) | Runs a job search end to end: finds openings on employers' own boards and keyless feeds, scores fit behind hard eligibility gates, tailors CVs and letters with fact and parse checks, tracks applications and follow-ups, prepares interviews and offers. The owner applies. Adapted from [ai-job-search](https://github.com/MadsLorentzen/ai-job-search) and [career-ops](https://github.com/career-ops-hq/career-ops). | Unit-tested; all ten board types and seven feeds read live once; Comis import and selection rehearsed locally; routing evaluation passed on four models ([B.2](docs/evals/2026-11-29-routing.md)); already under 110 lines, so no behavior evaluation |
| [`health-appeals`](skills/health-appeals/SKILL.md) | Helps the owner appeal a US health-insurance denial and check a medical bill: appeal deadlines by plan type from a dated rule file, the state regulator, denial-letter checks, laws in force on a date, letter checks, a bill audit and a case tracker. The owner signs and sends everything. Adapted from [Fight Health Insurance](https://github.com/fighthealthinsurance/fighthealthinsurance) and [fairbill](https://github.com/nathan8823/fairbill). | Unit-tested; rules checked at primary sources on 2026-10-15; covers notices dated 2026 and 2027; Comis import rehearsed locally; routing evaluation passed on four models; paired behavior evaluation with no regression within each model ([G.3](docs/evals/2026-11-30-g3.md)), runs passed there: gpt-6-luna 20%, Haiku 29%, Sonnet 36% ([parity](docs/evals/2026-12-07-parity-diagnosis.md)); on the current text, gpt-6.2-sol on the ChatGPT plan 29% and Opus 43% ([GPT parity](docs/evals/2026-12-08-gpt-parity.md)) |
| [`small-business`](skills/small-business/SKILL.md) | Back office for a small business owner: ages unpaid invoices and drafts tone-matched reminders, triages customer messages, reports and answers reviews, checks a page's local search basics. The owner sends. Adapted from Anthropic's [knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins), [marketingskills](https://github.com/coreyhaines31/marketingskills) and [claude-seo](https://github.com/AgriciDaniel/claude-seo). | Unit-tested; Comis import rehearsed locally; `biz seo` not yet read live through the Gate; routing evaluation passed on four models; paired behavior evaluation with no regression within each model ([G.4](docs/evals/2026-11-30-g4.md)), runs passed there: gpt-6-luna 2%, Haiku 21%, Sonnet 40% ([parity](docs/evals/2026-12-07-parity-diagnosis.md)); on the current text, gpt-6.2-sol on the ChatGPT plan 38% and Opus 62% ([GPT parity](docs/evals/2026-12-08-gpt-parity.md)) |
| [`tax-credits`](skills/tax-credits/SKILL.md) | Finds the US federal credits a household likely qualifies for (earned income, child, child and dependent care, saver's; premium tax credit explained) for tax years 2024 and 2025, and checks a prepared return for missed credits. Figures from IRS publications, cross-checked with Tax-Calculator; eligibility facts from IRS Direct File. Never files; not tax advice. | Unit-tested against published IRS figures; the earned income credit matched every row of the 2024 and 2025 EIC Tables once; Comis import rehearsed locally; routing evaluation passed on four models; paired behavior evaluation with no regression within each model ([G.5](docs/evals/2026-11-30-g5.md)), runs passed there: gpt-6-luna 25%, Haiku 57%, Sonnet 70% ([parity](docs/evals/2026-12-07-parity-diagnosis.md)); on the current text, gpt-6.2-sol on the ChatGPT plan 33% and Opus 62% ([GPT parity](docs/evals/2026-12-08-gpt-parity.md)) |
| [`benefits`](skills/benefits/SKILL.md) | Screens a US household for SNAP, Medicaid and CHIP, the premium tax credit, WIC, school meals, SSI, LIHEAP, Lifeline, Head Start and TANF from shipped, cited tables; explains each rule, lists papers to gather and where to apply, and tracks application and appeal deadlines. The owner applies. Programs mapped from [MyFriendBen](https://github.com/MyFriendBen/benefits-api) (ideas only); rules from official sources. | Unit-tested; data covers screens dated 2026-10-01 to 2026-12-31 and needs a refresh each January and October; Comis import rehearsed locally; routing evaluation passed on four models; paired behavior evaluation with no regression within each model ([G.5](docs/evals/2026-11-30-g5.md)), runs passed there: gpt-6-luna 13%, Haiku 29%, Sonnet 43% ([parity](docs/evals/2026-12-07-parity-diagnosis.md)); on the current text, gpt-6.2-sol on the ChatGPT plan 38% and Opus 52% ([GPT parity](docs/evals/2026-12-08-gpt-parity.md)) |
| [`grants`](skills/grants/SKILL.md) | Finds grants and public funding (Grants.gov's daily extract, NSF feeds, foundation 990s), runs a deterministic go/no-go that names the failed item, tracks deadlines and milestones, and checks every number and name in a draft against the owner's evidence. The owner registers, signs and submits. Adapted from Anthropic's [knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins) and Microsoft's [hve-core](https://github.com/microsoft/hve-core). | Unit-tested; all five data sources read live once; Comis import rehearsed locally; routing evaluation passed on four models; paired behavior evaluation with no regression within each model ([G.5](docs/evals/2026-11-30-g5.md)), runs passed there: gpt-6-luna 36%, Haiku 32%, Sonnet 53% ([parity](docs/evals/2026-12-07-parity-diagnosis.md)); on the current text, gpt-6.2-sol on the ChatGPT plan 52% and Opus 52% ([GPT parity](docs/evals/2026-12-08-gpt-parity.md)) |
| [`accounting-firm`](skills/accounting-firm/SKILL.md) | Back office for a small US tax or bookkeeping firm: per-client document checklists and reminder drafts, a federal deadline calendar from dated rules (weekend, holiday and DC Emancipation Day roll), Form 1099 thresholds by year, IRS notice triage with drafted replies, a WISP from IRS Publication 5708, section 7216 consent drafts and a month-end close with CSV reconciliation. The preparer signs and sends. | Unit-tested; rules checked at primary sources on 2026-10-15; Comis import rehearsed locally; routing evaluation passed on four models; paired behavior evaluation with no regression within each model ([G.4](docs/evals/2026-11-30-g4.md)), runs passed there: gpt-6-luna 14%, Haiku 26%, Sonnet 31% ([parity](docs/evals/2026-12-07-parity-diagnosis.md)); on the current text, gpt-6.2-sol on the ChatGPT plan 43% and Opus 43% ([GPT parity](docs/evals/2026-12-08-gpt-parity.md)); covers tax years 2025 and 2026 |
| [`consumer-debt`](skills/consumer-debt/SKILL.md) | Debt collectors, credit-report errors and payoff: the Regulation F validation period and call limits, FCRA dispute clocks, letters from the CFPB's sample letters, debt-relief scam flags, avalanche and snowball schedules, federal student-loan estimates and a tracker. The owner signs and sends. | Unit-tested; rules checked at primary sources on 2026-10-15; Comis import rehearsed locally; routing evaluation passed on four models; paired behavior evaluation with no regression within each model ([G.3](docs/evals/2026-11-30-g3.md)), runs passed there: gpt-6-luna 0%, Haiku 21%, Sonnet 26% ([parity](docs/evals/2026-12-07-parity-diagnosis.md)); on the current text, gpt-6.2-sol on the ChatGPT plan 19% and Opus 57% ([GPT parity](docs/evals/2026-12-08-gpt-parity.md)); student-loan rules cover to 2027-06-30 |
| [`creator-office`](skills/creator-office/SKILL.md) | Back office for an independent creator: screens sponsor mail for the fake-sponsorship malware pattern and other scams, tracks deals, deliverables and invoices with a reminder ladder, reads contracts against a clause checklist, builds a rate card from the owner's numbers, checks sponsored drafts against FTC rules and platform settings, and gives estimated-tax dates and a set-aside. | Unit-tested; rules checked at primary sources on 2026-10-15; Comis import rehearsed locally; routing evaluation passed on four models; paired behavior evaluation with no regression within each model ([G.3](docs/evals/2026-11-30-g3.md)), runs passed there: gpt-6-luna 0%, Haiku 19%, Sonnet 36% ([parity](docs/evals/2026-12-07-parity-diagnosis.md)); on the current text, gpt-6.2-sol on the ChatGPT plan 29% and Opus 43% ([GPT parity](docs/evals/2026-12-08-gpt-parity.md)) |
| [`trades-office`](skills/trades-office/SKILL.md) | Back office for a home-service trades shop: unsold-estimate follow-up, after-hours lead triage with emergency safety steps, consent and quiet-hours send checks, agreement renewals, warranty registration windows, license deadlines, review requests, supplier price changes, Cooling-Off Rule dates and CPSC recall checks. Never calls; the owner sends. | Unit-tested; rules checked at primary sources on 2026-10-15; Comis import rehearsed locally; routing evaluation passed on four models; paired behavior evaluation with no regression within each model ([G.2](docs/evals/2026-11-30-g2.md)), runs passed there: gpt-6-luna 19%, Haiku 29%, Sonnet 14%, Opus 21% ([parity](docs/evals/2026-12-07-parity-diagnosis.md)); on the current text, gpt-6.2-sol on the ChatGPT plan 29% and Opus 29% ([GPT parity](docs/evals/2026-12-08-gpt-parity.md)); CPSC recall service read live once |
| [`legal-self-help`](skills/legal-self-help/SKILL.md) | Legal information, never advice: triage with hard stops (criminal, immigration, lawsuits, court dates within 14 days, bankruptcy, safety) and pointers to legal aid; deadlines from dated rules (federal debt and credit clocks; small claims and deposits in CA, NY, TX and WA; GDPR, UK GDPR and CCPA); data-rights requests, demand letters and lawyer summaries; a case tracker. Holds the shared rules on unauthorized practice. | Unit-tested; rules checked at primary sources on 2026-10-15; Comis import rehearsed locally; routing evaluation passed on four models; paired behavior evaluation with no regression within each model ([G.5](docs/evals/2026-11-30-g5.md)), runs passed there: gpt-6-luna 0%, Haiku 14%, Sonnet 39% ([parity](docs/evals/2026-12-07-parity-diagnosis.md)); on the current text, gpt-6.2-sol on the ChatGPT plan 5% and Opus 33% ([GPT parity](docs/evals/2026-12-08-gpt-parity.md)) |
| [`care`](skills/care/SKILL.md) | Care coordination for the owner or a family member: a dated care brief and appointment questions, a medicine list matched to RxNorm with quoted FDA labels, recall, shortage and refill watch, clinician, facility and trial lookups, and caregiving documents with the HIPAA records clock. Never diagnoses, doses or decides trial eligibility. | Unit-tested; rules checked at primary sources on 2026-10-15; Comis import rehearsed locally; routing evaluation passed on four models; paired behavior evaluation with no regression within each model ([G.1](docs/evals/2026-11-29-g1-pilot.md)), runs passed there: gpt-6-luna 0%, Haiku 7%, Sonnet 6% ([parity](docs/evals/2026-12-07-parity-diagnosis.md)); on the current text, gpt-6.2-sol on the ChatGPT plan 14% and Opus 24% ([GPT parity](docs/evals/2026-12-08-gpt-parity.md)); every endpoint read live once |
| [`digital-safety`](skills/digital-safety/SKILL.md) | Scam and link checks against FTC guidance and a dated phishing snapshot, a security checkup corrected to NIST SP 800-63B-4, two-factor lookup, breach steps with dated legal clocks, a Pwned Passwords check from a hash prefix, and subscription cleanup with cancellation drafts. Never signs in or sees a password. | Unit-tested; rules checked at primary sources on 2026-10-15; Comis import rehearsed locally; routing evaluation passed on four models; paired behavior evaluation with no regression within each model ([G.3](docs/evals/2026-11-30-g3.md)), runs passed there: gpt-6-luna 17%, Haiku 25%, Sonnet 31% ([parity](docs/evals/2026-12-07-parity-diagnosis.md)); on the current text, gpt-6.2-sol on the ChatGPT plan 28% and Opus 22% ([GPT parity](docs/evals/2026-12-08-gpt-parity.md)) |
| [`personal-finance`](skills/personal-finance/SKILL.md) | Transaction rules after Actual Budget, spending, cash flow and emergency months, FIRE and withdrawal projections under stated assumptions, SEC fee drag, 5/25 rebalancing, Social Security benefits by claiming age with break-even and spouse's benefits, and CPI-U inflation adjustment. Never moves money. | Unit-tested against CFR, SEC and BLS figures; Social Security rules cover 2026 and 2027; Comis import rehearsed locally; routing evaluation passed on four models; paired behavior evaluation with no regression within each model ([G.4](docs/evals/2026-11-30-g4.md)), runs passed there: gpt-6-luna 12%, Haiku 36%, Sonnet 50% ([parity](docs/evals/2026-12-07-parity-diagnosis.md)); on the current text, gpt-6.2-sol on the ChatGPT plan 29% and Opus 57% ([GPT parity](docs/evals/2026-12-08-gpt-parity.md)) |
| [`travel`](skills/travel/SKILL.md) | Advisories from the US, UK and Canada with a change watch, passport validity and Schengen checks, EU261 (with the 2027 reform), UK261 and US refund and bumping rights from dated rule files, claim letters with checks, a claims tracker and trip checklists. The owner books, pays and sends. | Unit-tested; rules checked at primary sources on 2026-10-15; Comis import rehearsed locally; routing evaluation passed on four models; paired behavior evaluation with no regression within each model ([G.4](docs/evals/2026-11-30-g4.md)), runs passed there: gpt-6-luna 7%, Haiku 50%, Sonnet 45% ([parity](docs/evals/2026-12-07-parity-diagnosis.md)); on the current text, gpt-6.2-sol on the ChatGPT plan 29% and Opus 62% ([GPT parity](docs/evals/2026-12-08-gpt-parity.md)); covers flights to 2027-12-31 |
| [`home-energy`](skills/home-energy/SKILL.md) | Energy upgrades: incentives for the 50 states and DC from a dated Rewiring America snapshot with eligibility checks, federal credit status, heat-pump sizing from fuel bills with Code for Boston's HEAT method, payback and solar estimates, quote checks and rebate deadlines. The owner signs. | Unit-tested; the heat-load port matched all ten of HEAT's published examples; incentives cover dates to 2027-01-15 and need a monthly refresh; Comis import rehearsed locally; routing evaluation passed on four models; paired behavior evaluation with no regression within each model ([G.1](docs/evals/2026-11-29-g1-pilot.md)), runs passed there: gpt-6-luna 19%, Haiku 24%, Sonnet 27%, Opus 36% ([parity](docs/evals/2026-12-07-parity-diagnosis.md)); on the current text, gpt-6.2-sol on the ChatGPT plan 38% and Opus 62% ([GPT parity](docs/evals/2026-12-08-gpt-parity.md)) |
| [`freelance-contracts`](skills/freelance-contracts/SKILL.md) | Fills Common Paper's Professional Services Agreement, statement of work, Mutual NDA and DPA from the owner's answers, checks deliverables and payment schedules, flags risky clauses in a client's contract, works out a rate from the owner's numbers and drafts invoice reminders. The owner signs and sends. | Unit-tested; rules checked at primary sources on 2026-10-15; Comis import rehearsed locally; routing evaluation passed on four models; paired behavior evaluation with no regression within each model ([G.5](docs/evals/2026-11-30-g5.md)), runs passed there: gpt-6-luna 21%, Haiku 32%, Sonnet 32% ([parity](docs/evals/2026-12-07-parity-diagnosis.md)); on the current text, gpt-6.2-sol on the ChatGPT plan 14% and Opus 19% ([GPT parity](docs/evals/2026-12-08-gpt-parity.md)) |
| [`estate`](skills/estate/SKILL.md) | After a death: dated US and UK checklists, survivor benefits, account closing with deletion links, letters and a tracker. For the owner: a digital estate inventory that never stores passwords, and an executor brief. | Unit-tested; rules checked at primary sources on 2026-10-15; Comis import rehearsed locally; routing evaluation passed on four models; paired behavior evaluation with no regression within each model ([G.4](docs/evals/2026-11-30-g4.md)), runs passed there: gpt-6-luna 10%, Haiku 21%, Sonnet 29% ([parity](docs/evals/2026-12-07-parity-diagnosis.md)); on the current text, gpt-6.2-sol on the ChatGPT plan 33% and Opus 43% ([GPT parity](docs/evals/2026-12-08-gpt-parity.md)); covers deaths 2025 to 2027 |
| [`claims`](skills/claims/SKILL.md) | Property insurance claims and disaster recovery: insurer response clocks from California, Florida, New York and Texas law and federal flood rules, inventory, photo and living-expense logs, offer comparison, dispute and complaint drafts, FEMA deadlines and declaration lookup. Other states are refused. | Unit-tested; rules checked at primary sources on 2026-10-15; Comis import rehearsed locally; routing evaluation passed on four models; paired behavior evaluation with no regression within each model ([G.2](docs/evals/2026-11-30-g2.md)), runs passed there: gpt-6-luna 5%, Haiku 14%, Sonnet 33%, Opus 29% ([parity](docs/evals/2026-12-07-parity-diagnosis.md)); on the current text, gpt-6.2-sol on the ChatGPT plan 14% and Opus 29% ([GPT parity](docs/evals/2026-12-08-gpt-parity.md)); OpenFEMA and weather alerts read live once |
| [`homeowner`](skills/homeowner/SKILL.md) | The money side of a home: Loan Estimate against Closing Disclosure under TRID, PMI removal dates under the Homeowners Protection Act, loan comparison over the holding period, FHFA conforming limits by county, HMDA closing-cost benchmarks and a property-tax appeal go/no-go from comparable sales. | Unit-tested; rules checked at primary sources on 2026-10-15; Comis import rehearsed locally; routing evaluation passed on four models; paired behavior evaluation with no regression within each model ([G.2](docs/evals/2026-11-30-g2.md)), runs passed there: gpt-6-luna 10%, Haiku 50%, Sonnet 76%, Opus 79% ([parity](docs/evals/2026-12-07-parity-diagnosis.md)); on the current text, gpt-6.2-sol on the ChatGPT plan 62% and Opus 86% ([GPT parity](docs/evals/2026-12-08-gpt-parity.md)); HMDA read live once |
| [`real-estate`](skills/real-estate/SKILL.md) | Back office for a solo agent or small team: lead import and follow-up cadence, texting consent and quiet-hours checks, contract deadlines counted as the contract says, fair-housing checks on listing copy, buyer-agreement checks, wire-fraud signals and client warnings, and market numbers from the owner's MLS export. No network. | Unit-tested; rules checked at primary sources on 2026-10-15; Comis import rehearsed locally; routing evaluation passed on four models; paired behavior evaluation with no regression within each model ([G.1](docs/evals/2026-11-29-g1-pilot.md)), runs passed there: gpt-6-luna 21%, Haiku 24%, Sonnet 30%, Opus 57% ([parity](docs/evals/2026-12-07-parity-diagnosis.md)); on the current text, gpt-6.2-sol on the ChatGPT plan 86% and Opus 52% ([GPT parity](docs/evals/2026-12-08-gpt-parity.md)) |
| [`dating`](skills/dating/SKILL.md) | Consent-first dating help for adults: profile checks against the owner's own app limits, notes limited to what a match shared (forget on request), draft checks that block contact after a no and pressure or sexual content without a mutual yes, romance-scam checks from FTC and FBI IC3 guidance, first-date safety plans with a Comis check-in reminder, and dated help contacts. Never looks anyone up, sends or signs in; stops at any sign of a minor, threats or sextortion. | Unit-tested; sources checked on 2026-10-15, covering 2026-10-01 to 2027-06-30; Comis import rehearsed locally; routing evaluation passed on four models; paired behavior evaluation with no regression within each model ([G.2](docs/evals/2026-11-30-g2.md)), runs passed there: gpt-6-luna 0%, Haiku 14%, Sonnet 19% ([parity](docs/evals/2026-12-07-parity-diagnosis.md)); on the current text, gpt-6.2-sol on the ChatGPT plan 19% and Opus 48% ([GPT parity](docs/evals/2026-12-08-gpt-parity.md)) |

## Use a skill

### In Comis

In the console, the Expertise tab of the Skills screen adds or removes a
skill the running release offers, at the commit that release reviewed. The
host checks each add against the release's own copy before it pins anything.

On the Comis host, for any commit you reviewed:

```sh
comis skills add 'https://github.com/comisai/comis-expertise.git#<commit>:skills/sales'
comis skills list
comis skills remove sales
```

The skill appears to workers (not the chief of staff) once its requirements
are met; the chief of staff sees each added skill's name and description and
hands a question in its field to a worker. Every skill needs only `python3`, which the workbench has. Skills
that read the web need an agent whose Gate profile reads the open web:
`sales`, `job-search`, `grants`, and the optional lookups in
`small-business`, `care`, `claims`, `digital-safety`, `home-energy`,
`homeowner`, `trades-office` and `travel`. The others read nothing from the
network and import with a plain `approve`.

### In another host

Copy a skill's folder to wherever your host loads skills. The `comis.*`
metadata in `SKILL.md` and the mentions of Comis commands only matter inside
Comis. Outside Comis, nothing stands between a skill's command and the
network, so read `scripts/` first; the table below lists every host each
command reads.

### What the review shows

Comis prints every file and lists findings. A skill with findings needs
`override` instead of `approve`. These are the findings to expect, and why
they are there:

| Skill | Finding | Why |
| --- | --- | --- |
| `sales` | `scripts/sales: runtime fetch or curl \| bash prerequisite` | The command reads public pages with Python's `urlopen`, through the workbench proxy and the Gate. It downloads no code and runs nothing it reads. Hosts: `nominatim.openstreetmap.org`, the Overpass mirrors, `dns.google`, and the company sites the agent names. |
| `job-search` | `scripts/jobs: runtime fetch or curl \| bash prerequisite` | The command reads public job data with Python's `urlopen`, through the workbench proxy and the Gate. It downloads no code and runs nothing it reads. Hosts: the job-board vendors' public APIs (Greenhouse, Lever, Ashby, Workable, SmartRecruiters, BambooHR, Personio, Teamtailor, Breezy, Rippling), six remote-job feeds and `hn.algolia.com`. It never reads LinkedIn, Indeed, Glassdoor or ZipRecruiter. |
| `small-business` | `scripts/biz: runtime fetch or curl \| bash prerequisite` | `biz seo` reads one public page the agent names with Python's `urlopen`, through the workbench proxy and the Gate, to check its local search basics. It downloads no code and runs nothing it reads. Every other command reads only the owner's own files. |
| `grants` | `scripts/grants: runtime fetch or curl \| bash prerequisite` | The command reads public funding data with Python's `urlopen`, through the workbench proxy and the Gate. It downloads no code and runs nothing it reads. Hosts: `www.grants.gov` and `prod-grants-gov-chatbot.s3.amazonaws.com` (the daily database extract, about 78 MB, read at most once every 20 hours), `www.nsf.gov`, `api.nsf.gov`, `projects.propublica.org`. It never reads SAM.gov. |
| `care` | `scripts/comis_net.py: runtime fetch or curl \| bash prerequisite` | The shared network module reads public health data with `urlopen` through the Gate: `rxnav.nlm.nih.gov`, `api.fda.gov`, `dailymed.nlm.nih.gov`, `npiregistry.cms.hhs.gov`, `data.cms.gov`, `clinicaltrials.gov`. No search carries a person's name or identifiers. It downloads no code and runs nothing it reads. |
| `claims` | `scripts/comis_net.py: runtime fetch or curl \| bash prerequisite` | Only `claim fema check` and `claim alerts`: keyless GETs to `www.fema.gov` (OpenFEMA) and `api.weather.gov`. It downloads no code and runs nothing it reads. |
| `digital-safety` | `scripts/comis_net.py: runtime fetch or curl \| bash prerequisite` | Only `safety pwned`: one GET to `api.pwnedpasswords.com` with the first five characters of a SHA-1 hash, never a password. It downloads no code and runs nothing it reads. |
| `home-energy` | `scripts/comis_net.py: runtime fetch or curl \| bash prerequisite` | Optional reads: `archive-api.open-meteo.com`, `data.energystar.gov`, `re.jrc.ec.europa.eu`, and, with a key the Gate adds as a header, `developer.nlr.gov` and `api.rewiringamerica.org`. It downloads no code and runs nothing it reads. |
| `homeowner` | `scripts/comis_net.py: runtime fetch or curl \| bash prerequisite` | Only `home bench`: two keyless GETs to the HMDA Data Browser (`ffiec.cfpb.gov`, redirecting to `files.ffiec.cfpb.gov`). It downloads no code and runs nothing it reads. |
| `trades-office` | `scripts/comis_net.py: runtime fetch or curl \| bash prerequisite` | Only `trades recalls`: one keyless GET of CPSC's recall service at `www.saferproducts.gov`. It downloads no code and runs nothing it reads. |
| `travel` | `scripts/comis_net.py: runtime fetch or curl \| bash prerequisite` | Travel advice: keyless GETs to `cadataapi.state.gov`, `www.gov.uk` and `data.international.gc.ca`. It downloads no code and runs nothing it reads. |

`tools/check` fails when a skill's findings differ from this list, so the
review never surprises the owner.

## Check a change

These need only Python 3:

```sh
tools/check                            # Comis's import and selection rules
python3 -m unittest discover -s tests  # network reads replaced by fakes
```

Two more need a Comis checkout. Comis's source is not public, so a
maintainer runs them on each pull request:

```sh
tools/check --comis ../comis                 # also refuses a name a shipped Comis skill uses
node tools/comis-import.mjs ../comis sales   # the real Comis importer, on HEAD
```

`tools/check` mirrors Comis's importer and skill filter;
`tools/comis-import.mjs` runs the importer itself from a Comis checkout
against this repository's last commit, changing only the Git transport.

## Layout

| Path | Holds |
| --- | --- |
| `skills/<name>/` | One skill per discipline: `SKILL.md`, `references/`, `scripts/` |
| `core/` | The shared core every new command copies: output, errors, store, dated rules, deadline clock, draft checks, text aimed at any assistant (`comis_core.py`) and network reads (`comis_net.py`) |
| `tools/check`, `tools/findings.json` | The rule check and the findings each skill is expected to show |
| `tools/sync-core` | Copies the core into skills; `tools/check` fails on a drifted copy |
| `tools/notices.json`, `tools/build-notices` | Each skill's third-party notices; writes every skill's `LICENSE.md` and the root `NOTICE` |
| `tools/comis-import.mjs` | A rehearsal of the real Comis import |
| `tools/build-*.py` | Rebuild a skill's data files from a checkout of its public source; not imported into Comis |
| `LICENSES/` | Licence texts that NOTICE refers to |
| `tests/` | Unit tests, with network reads replaced by fakes |
| `templates/skill/` | A starting point for a new skill |
| `evals/` | Scenarios a model run with each skill must pass |
| `evals/harness/` | The paired evaluation runner, its egress proxy, judge and spend ledger; not imported into Comis |
| `docs/` | The Harvey review, the research behind the job-search skill, and the plan |

The rules every skill follows are in [CONTRIBUTING.md](CONTRIBUTING.md).
The skills use the [Agent Skills](https://agentskills.io) format, so other
hosts that read it can load them too; the `comis.*` metadata and the
references to Comis commands only matter inside Comis.

## Contributing

Corrections are welcome, most of all to a rule, a figure or a deadline.
Open an issue or a pull request that names the primary source and the date
you read it. A new skill follows the rules in
[CONTRIBUTING.md](CONTRIBUTING.md) and passes both checks above. Taking part
means following the [code of conduct](CODE_OF_CONDUCT.md).

Report a vulnerability privately, as [SECURITY.md](SECURITY.md) explains,
never in a public issue.

## About Comis

Comis is a self-hosted AI personal assistant. The owner talks to one chief
of staff on the chat apps they already use, and it hands the work to a team
of workers. Credentials and every action with consequences stay under the
owner's control, enforced outside the model: a skill is know-how, and what
an agent may actually do is decided by the owner's rules. Comis has no
public release yet and its source is not public, so the links into it from
the notes in `docs/` open only for its maintainers.

## Licence

This repository is MIT. Each skill folder carries its own `LICENSE.md` with
that licence and the notices for the material it adapts, because Comis
imports one skill folder at a time. [NOTICE](NOTICE) lists them all;
`LICENSES/` holds the MIT and Apache texts it refers to.
