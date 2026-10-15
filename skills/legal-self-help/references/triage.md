# Intake and triage

`legal triage` classifies the problem, checks the hard stops, rates the
urgency and lists who can help. Its findings from text are signals to
confirm with the owner, never conclusions.

## Run it

```
legal triage --say "<the owner's words>" [--text <letter or notice>] \
  [--where <place>] [--role plaintiff|defendant] \
  [--court-date <date>] [--deadline <date>] [--flag <stop id>]
```

- `--where` takes `US`, a two-letter US state, `EU`, `EU-<country>` (for
  example `EU-DE`; plain `DE` means Delaware and `MT` means Montana) or
  `UK`.
- `--role defendant` means someone sued the owner; that is always a stop.
  `--role plaintiff` means the owner is suing, so the word "defendant" in
  the owner's own papers is not a stop.
- Give the court date whenever there is one. A date within 14 days is a
  stop.

## Levels

| Level | Means |
| --- | --- |
| `stop` | a hard stop applies: tell the owner first and point to help |
| `urgent` | a court date or deadline within 14 days, an eviction notice, a lockout or shutoff |
| `time-sensitive` | a deadline within 45 days |
| `standard` | no near deadline found |

The classes follow the triage step of the legal-clinic plugin in Anthropic's
claude-for-legal, rewritten for an owner acting alone.

## Intake, the short way

Ask for every page of every paper, not a summary. Then ask the questions
`legal triage` prints for the issue. In every case ask:

1. Which state or country, and which county?
2. Has any court paper arrived? If so, the lawsuit stop may apply.
3. Is there any date on any paper: a hearing, a deadline, a "respond by"?
4. What does the owner want to happen?

## Spotting a second issue

A problem often hides another. Note it and run triage again for it:

| The owner says | Also check |
| --- | --- |
| "The landlord said he'd call immigration" | immigration stop |
| "They're taking money from my paycheck" | a judgment or garnishment: lawsuit stop |
| "My ex threatened me" | safety stop |
| "A collector says I owe this medical bill" | debt collection; the health-appeals skill for the bill |
| "My benefits were cut and now I can't pay rent" | the benefits skill; landlord and tenant |

## Issue types and other skills

| Issue | This skill | Hands to |
| --- | --- | --- |
| `landlord-tenant` | deposit clocks (CA, NY, TX), demand letter, small claims | legal aid for any eviction |
| `small-claims` | limits and dates (CA, NY, TX, WA), checklists | |
| `consumer` | demand letter, complaints | digital-safety for scams |
| `employment-wages` | federal limit as information, Wage and Hour complaint | a lawyer or state labor agency for the rest |
| `debt-collection` | federal validation and credit-report clocks | consumer-debt for strategy and payoff |
| `family` | self-help centers, legal aid, evidence log | |
| `benefits` | evidence log, legal aid | benefits for program rules and hearings |
| `data-rights` | GDPR, UK GDPR and CCPA requests and clocks | |

A state or topic the rule files do not cover gets no rule from this skill:
say so, and point to the state court's self-help pages and legal aid.
