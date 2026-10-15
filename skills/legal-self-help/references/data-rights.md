# Data-rights requests

Covered: the EU GDPR, the UK GDPR as amended by the Data (Use and Access)
Act 2025, the California Consumer Privacy Act and California's Delete Act.
Other countries and other US state privacy laws are not covered; say so.

## Which law

- The owner lives in, or the company targets people in, the EU: `gdpr`.
- The owner is in the UK: `uk-gdpr`.
- The owner is a California resident and the business is covered
  (`legal rule ccpa-business`): `ccpa`.

A big international company may answer under more than one; send under the
law of where the owner lives.

## Rights and commands

| Law | Rights (`--right`) | Clock rule |
| --- | --- | --- |
| gdpr | access, erasure, rectification, objection, restriction, portability, reminder, complaint | `gdpr-response`: one month from receipt, plus two months with notice |
| uk-gdpr | the same | `uk-gdpr-response`: one month beginning with the relevant time, plus two months with notice |
| ccpa | know, delete, correct | `ccpa-response`: 45 calendar days after receipt, at most 90 |
| ccpa | opt-out, limit | `ccpa-opt-out`, `ccpa-limit`: 15 business days |

```
legal company <name>                      # find the privacy contact
legal request --law gdpr --right access --company <slug> \
  --name "<owner>" --contact "<email the company knows>" --out <file>
legal lint <file> --kind request
legal case add --label "<company> access" --issue data-rights --where EU
legal date add <case> --rule gdpr-response --from <date received>
```

`--portability` adds a portable copy to an access request. `--situation`
turns an objection into an Article 21(1) objection with the owner's own
grounds; without it the objection is to direct marketing (Article 21(2)),
which the controller must honor. `--details` carries corrections, the data
to erase, or what happened (complaint).

## Counting

- GDPR: one month from the day of receipt, counted under Regulation 1182/71
  as the EDPB applies it (5 March is due 5 April; 31 August is due 30
  September). A weekend last day moves to Monday; a public holiday in the
  controller's country moves it too, which the command cannot know.
- UK GDPR: the month begins with the relevant day, so it ends the day before
  the same date next month. The relevant day is the latest of receipt,
  receipt of identity information the controller asked for, and any fee.
- CCPA: 45 calendar days after receipt, whatever the time to verify. The
  business must confirm receipt within 10 business days.

## Contacts

`data/companies.json` is a subset of the Datenanfragen company database
(CC0): about 990 companies relevant to all countries or the UK, record
quality verified or tested, and every EU and UK supervisory authority.
Check the address against the company's current privacy policy. Use the
channel the company suggests (`send_by`), and keep proof of the date it
arrived.

## Identity

Give details the company already holds: the account email, a username, a
customer number. The EDPB considers asking for a copy of an identity
document generally inappropriate and disproportionate when the company
already authenticates the person. In California, a business may not make a
person without an account create one to make a request.

## When the answer is late or short

1. Compare the reply with the list in the request. Note what is missing.
2. `legal request --right reminder --request-date <date> --received <date>`
   asks again by a date the owner chooses.
3. Then a complaint: GDPR to the supervisory authority
   (`legal authority <country>`, `--right complaint --authority <slug>`);
   UK to the controller under section 164A of the Data Protection Act 2018,
   then the Information Commission; California through the California
   Privacy Protection Agency's complaint form or the Attorney General.

## Data brokers in California

From 1 August 2026, the Delete Request and Opt-out Platform
(https://consumer.drop.privacy.ca.gov/) sends one deletion request to every
registered data broker, who must check it at least every 45 days. The owner
signs in and submits it; the worker never does.

The GDPR letters follow the structure of the Datenanfragen templates (CC0),
shortened and checked against the Regulation; the California letters were
written from the statute and regulations.
