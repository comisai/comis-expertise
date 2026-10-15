# Caregiving

Coordinating care for someone else: who does what, which papers exist,
and what a provider may share with a family caregiver. The legal points
are information from the federal rules, cited; state law decides the rest,
and a lawyer or legal aid office is the right help for powers of attorney,
guardianship and anything contested.

## The coordination checklist

Set these up once and keep them current in the care record.

1. **The person's wishes and permission.** If the person can take part,
   they decide what is shared and with whom. Ask the owner whether the
   person knows and agrees.
2. **The team.** Clinicians with NPIs and phones (`care add <label>
   clinician`), the pharmacy, and helpers: family, friends, paid aides.
3. **Who does what.** Each recurring job is a task with a person and a
   date: appointments and rides, refill pickups, bills, insurance calls,
   visits. `care add <label> task "<job>" --who <name> --due <date>`.
4. **Appointments.** Each one as a visit with its date; questions ready
   beforehand (`care questions <label>`); notes afterwards.
5. **Medicines.** The full list, kept current (`medications.md`).
6. **Documents.** The five below, with where each original is kept
   (`care docs <label>`, `care doc <label> <kind> --status ...`).
7. **Records.** Copies of recent visit notes, test results and discharge
   papers in the owner's folder, requested when needed (below).
8. **The weekly look.** `care due` each week lists what is coming due:
   visits, tasks, refills, records requests and expiring documents. Ask
   the chief of staff to schedule it if the owner wants.
9. **The caregiver.** Caregivers need rest too. The Eldercare Locator
   (eldercare.acl.gov, 1-800-677-1116, from the Administration for
   Community Living) connects families to local services for older adults.

## The documents

| Kind | What it is | Where the form comes from |
| --- | --- | --- |
| `advance-directive` | A living will: which treatments the person wants or refuses if dying or permanently unconscious, such as breathing machines, resuscitation, tube feeding, dialysis and organ donation | The state's own form; CaringInfo's free state forms; the state health department or attorney general; an elder-law attorney or legal aid |
| `health-care-proxy` | A durable power of attorney for health care: names someone to make health decisions if the person cannot | Usually part of the state's advance directive form |
| `hipaa-authorization` | Lets a provider or plan share the person's information with someone named, for a purpose, until a date or event | Each provider's or plan's own form |
| `polst` | Medical orders for a person with progressing serious illness or frailty, completed with their clinician | The clinician's office |
| `financial-poa` | Names someone to handle money and property | An elder-law attorney or legal aid; CFPB's free guides for people named in one |

Sources: MedlinePlus "Advance Directives" (updated 2026-01-13); CaringInfo
"Advance directives by state"; National POLST; CFPB "Managing someone
else's money"; 45 CFR 164.508. Each entry, with its source, is in
`data/rules.json`.

About state forms:

- CaringInfo's forms are free but copyrighted: the owner may download one
  copy for personal and family use. Never copy a form into this skill, a
  task or a message; link to it.
- One state's advance directive does not always work in another state.
  If the person spends real time in two states, they may need one for each.
- State law sets the witnesses and any notarization. Read the form's own
  instructions; this skill never fills, signs or files a form.

## What a provider may share with a family caregiver

- **Involvement in care (45 CFR 164.510(b)).** A provider may tell a
  family member, close friend or anyone the person names what is directly
  relevant to their involvement in care or payment. If the person is there
  and able, the provider needs their agreement, a chance to object that
  they do not use, or a reasonable inference that they do not object. If
  the person is absent or unable, the provider uses professional judgment.
  So a caregiver can often be told what they need without a form; a form
  makes it smoother.
- **Personal representative (45 CFR 164.502(g)(1)-(2)).** Someone with
  authority under state law to make health care decisions for an adult
  (for example, a health care proxy that is in effect, or a guardian) is
  treated as the person for the information relevant to that role.
- **Authorization (45 CFR 164.508).** A signed authorization lets a
  provider share what it describes with whom it names. `care authcheck
  <file>` checks a form for the nine required elements and statements by
  their usual wording and flags an expiration date that has passed. It is
  a keyword check, not a legal opinion; the provider decides whether it
  accepts the form.

Before drafting anything to a provider about someone else, check the
documents: if the owner holds neither authority nor an authorization, say
so, and suggest the person makes the request or signs the provider's
authorization form.

## Requesting records

The person, or their personal representative, has a right to copies of
their records. The provider must act within 30 days of receiving the
request, and may extend once by up to 30 more days only with a written
reason and a new date within the first 30 days (45 CFR 164.524(b)(2)). A
state law may set a shorter time.

`care records <label> --provider "<name>" --received <date> --as
self|representative|authorization [--extended]` records the request and
its due date. A release under an authorization is not a right-of-access
request and has no federal clock; the command says so instead of making
one up. Draft the request letter for the owner to sign and send; ask which
format they want (portal download, paper, electronic copy).

## Handing off to other skills

- A denied claim or a confusing medical bill: the `health-appeals` skill.
- Medicaid, Medicare Savings Programs, SNAP or energy help for the
  household: the `benefits` skill.
- Powers of attorney, guardianship, wills: a lawyer or legal aid office.
