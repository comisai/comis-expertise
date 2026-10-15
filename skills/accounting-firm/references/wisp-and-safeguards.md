# Written information security plan and the Safeguards Rule

## Why it applies

"An accountant or other tax preparation service that is in the business of
completing income tax returns is a financial institution" under the FTC
Safeguards Rule (16 CFR 314.2(h)(2)(viii)). In August 2026 the IRS reminded
preparers that "Federal law requires tax and accounting professionals to
create and maintain a Written Information Security Plan" (IR-2026-92).
IRS Publication 5708 (Rev. 8-2024) gives a sample plan.

## What the rule requires (16 CFR 314.4)

(a) a Qualified Individual; (b) a risk assessment, written, with periodic
reassessment; (c) safeguards: access controls, an inventory, encryption in
transit and at rest, application security, multi-factor authentication,
secure disposal no later than two years after last use (with exceptions),
change management and activity logging; (d) testing or monitoring, and
continuous monitoring or annual penetration tests with vulnerability scans
every six months; (e) training and qualified security staff; (f) service
provider oversight by contract and periodic assessment; (g) adjusting the
program; (h) a written incident response plan; (i) an annual written report
by the Qualified Individual; (j) notice to the FTC within 30 days of
discovering that unencrypted information of 500 or more consumers was
acquired without authorization (in force since 13 May 2024).

**Small firms.** "Section 314.4(b)(1), (d)(2), (h), and (i) do not apply to
financial institutions that maintain customer information concerning fewer
than five thousand consumers" (16 CFR 314.6): the written risk assessment,
continuous monitoring or penetration testing, the written incident response
plan and the annual report. Everything else applies at any size, including
MFA, encryption, provider oversight and the FTC notice. The plan still keeps
breach procedures (Publication 5708 Attachment C) because the firm will need
them.

## Building the plan

1. `firm wisp init` writes `wisp-answers.json` to the state folder.
2. Fill it with the owner, one question at a time: the Qualified
   Individual, the number of consumers whose information the firm keeps,
   staff and their access, devices, service providers (tax software, portal,
   IT support, payroll, backup, the AI model provider), MFA, encryption,
   the portal, retention, remote access, Wi-Fi, backups, log review,
   incident contacts and the training month. Leave a field empty rather
   than guess.
3. `firm wisp build <answers.json>` writes the plan: Publication 5708's
   sections I to VII, an AI assistant section, Attachments A to F, and an
   appendix mapping each Safeguards Rule element to the plan with its
   small-firm status. It lists missing answers, open markers and provider
   warnings (no contract safeguards, a provider outside the United States,
   a model provider that trains on client data).
4. The owner, as Qualified Individual, reads, completes and signs the plan.
   Every person with access signs Attachment D after training.

## The AI assistant section

Comis's design maps onto several elements, and the plan says so plainly:
the assistant drafts and a person approves every outward action (access
control and monitoring); credentials sit in the Gate, never with the agent
(access control); working files stay on the firm's system (inventory,
disposal). The model provider is a service provider under 314.4(f): name
it, where it processes data, its retention and whether it trains on client
data. A local model sends nothing out. A cloud model is a recipient of
whatever text it is given, which brings in section 7216
(consent-and-ai.md).

## The annual review

`firm wisp review [--answers <file>]` lists the steps from Publication
5708 and 16 CFR 314.4 (plan, training and acknowledgments, access list,
inventory, providers, MFA, encryption, disposal, breach contacts, risk
reassessment, and at 5,000 or more consumers the testing and the annual
report) and flags findings in the answers. When the review is done:
`firm wisp reviewed --on <date>`. `firm due` shows the next review a year
later.

## A breach

If client data may have been stolen: the owner re-secures accounts and
devices first, then follows Attachment C. The IRS Stakeholder Liaison, the
state agencies, the FTC (500 or more consumers, within 30 days of
discovery), law enforcement, the insurer and counsel are contacted by the
owner. Draft the notices; do not send them. Check state breach laws with
counsel; they are not covered here.
