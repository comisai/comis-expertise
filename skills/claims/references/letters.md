# Letters the owner sends

`claim letter` drafts four letters from the claim record: `status` (an
overdue answer), `supplement`, `dispute` and `complaint`. The templates
below cover the rest. Every letter is a draft: the owner fills the `{{ }}`
fields, checks every fact, signs and sends it, and keeps a copy with proof
of the date sent (email, certified mail, or the insurer's portal receipt).
Run `claim lint <file> --case <n>` before handing a draft over; it blocks
unfilled fields, identity numbers and numbers the record does not back.

Style for all letters: short, dated, factual; one request per line; no
anger, no threats, no legal conclusions. Name the rule only when `claim
states` or `claim clock` lists it for the owner's state.

## Notice of claim (confirming a phone report)

```
{{ your name }}
{{ your address }}

{{ date }}

{{ insurer name }}, Claims Department
Re: Policy {{ policy number }}, loss of {{ date of loss }}

Dear claims department,

This confirms that I reported a claim by phone on {{ date reported }} to
{{ person or reference }}. On {{ date of loss }}, {{ one-sentence cause, for
example "a kitchen fire damaged the kitchen and smoke reached the rest of
the house" }}.

Please send me the claim number, the forms and instructions I need, what
you need for a proof of loss, and the name and contact details of the
adjuster. Please also send me a complete copy of my policy with all
endorsements.

I am taking reasonable steps to protect the property and keeping receipts.
{{ If the home cannot be lived in: "We cannot live in the home and are
staying at {{ place }}; please tell me how you handle additional living
expenses." }}

{{ your name }}
{{ phone and email }}
```

## Request for the claim file and estimates

```
Re: Claim {{ claim number }}, policy {{ policy number }}

Please send me copies of every estimate, scope, photo report, engineering
or expert report, and depreciation worksheet prepared on my claim, and the
policy provisions you have relied on so far.
```

## Request for more time to file the proof of loss

Send before the deadline, and keep proof of sending. For an NFIP policy
the extension must come from the insurer or FEMA in writing.

```
Re: Claim {{ claim number }}, policy {{ policy number }}

My proof of loss is due on {{ due date }}. I am still gathering
{{ what is missing, for example "the contractor's estimate and receipts
lost in the fire" }}. I ask for a written extension to {{ requested date }}.
I will send what I have now and the rest as it arrives.
```

## FEMA appeal

The appeal is due within 60 days of the date on FEMA's decision letter (44
CFR 206.115(a)); `claim fema deadlines --declared <date> --decision <date>`
computes it. Answer the exact reason in the letter. Common reasons and what
to attach: insurance not yet settled (the insurer's settlement or denial
letter); ownership or occupancy not proven (deed, tax bill, mortgage
statement, utility bills, lease, a letter from a landlord or official);
identity not verified (ID documents FEMA lists); damage judged insufficient
(contractor estimates, photos). If someone else files the appeal for the
owner, FEMA needs the owner's signed statement authorizing them (206.115(b)).

```
{{ your name }}
FEMA application number: {{ application number }}
Disaster number: {{ disaster number, for example DR-4834-FL }}
Damaged address: {{ address }}

{{ date }}

I appeal FEMA's decision dated {{ decision date }}, which {{ quote the reason
from the letter }}.

{{ Two to four sentences of facts answering the reason. }}

I have enclosed: {{ list of documents }}.

{{ signature }}
{{ printed name }}
```

The owner files it through their DisasterAssistance.gov account, by mail
or fax to the address on the letter, or at a Disaster Recovery Center. FEMA
answers within 90 days of receiving it (206.115(e)).

## NFIP appeal to FEMA

Due within 60 days of the flood insurer's written denial (44 CFR 62.20(e)):
a copy of the denial, the policy and claim information, the basis for the
appeal, and the supporting documents. See `references/flood.md`.
