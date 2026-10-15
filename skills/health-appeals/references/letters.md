# Writing the appeal

Appeals are read by busy reviewers who look for three things: what was
denied, why that is wrong under the plan's own rules, and what the plan
must do now. Short, factual and boring wins.

## Before drafting

1. Run `appeal scan <letter>` for the reason, the plan hints and what the
   notice left out. Run `appeal deadline` and add the case to the tracker.
2. Ask for the claim file first when there is time: the criteria, the
   reviewer's notes, the plan document. Under an employer plan the plan
   must give them free on request (29 CFR 2560.503-1(h)(2)(iii)). Use the
   request below. Do not wait past the deadline for them: file on time and
   say more may follow.
3. Ask the treating clinician for a letter of medical necessity whenever
   the denial turns on medical judgment. It is often the deciding piece.
   The worker can draft a request to the clinician listing the plan's
   criteria; the clinician writes and signs the letter.
4. Gather what `appeal scan` lists under `gather`.

## Rules for every letter

- Every clinical fact comes from the owner's records or the clinician's
  letter. Never invent a symptom, test result, dose, date, diagnosis or
  study. When a fact is missing, ask the owner or leave a clear gap.
- Quote the denial reason exactly, then answer it point by point.
- Cite a law only where it fits this plan and this denial
  (`appeal citations --plan <plan> --state <ST>`). Name it as the data
  names it. Do not invent section numbers.
- No threats, no "fraud", no "bad faith", no lawsuits. State the facts
  and the rule the plan must follow.
- One to two pages is ideal; put detail in numbered enclosures.
- Run `appeal lint <draft> --denial <letter> --records <file>` and fix
  every error. Then give the draft to the owner to read, sign and send.

## Appeal letter template

```
<Owner's name>
<Address> · <Phone> · <Email>

<Date>

<Plan name>, Appeals
<Appeals address or fax from the denial letter>

Re: Appeal of the decision dated <date of denial>
Member: <name>, ID <member ID>
Claim or reference number: <number>
Service: <service> on <date of service>, by <provider>

To the appeals reviewer:

I am appealing your decision dated <date> to deny <service>. Your letter
gives this reason: "<denial reason, quoted exactly>".

The decision is wrong because:

1. <The main point, tied to the plan's own words: the policy section,
   the criteria, or the benefit. Name the enclosure that proves it.>
2. <A second point, if there is one. One idea per paragraph.>

<Dr. name>'s enclosed letter explains why this care is medically
necessary for me. <One or two facts from the records, each with its
enclosure number.>

I ask that you <reverse the denial and cover the service / reprocess the
claim at the in-network level / approve the request> and send a corrected
explanation of benefits.

Please also send me, free of charge, copies of all documents, records and
other information relevant to this claim, including any internal rule,
guideline or criteria you relied on, and the name and qualifications of
each medical expert consulted. If you deny this appeal, please explain
how to request an independent external review.

Please confirm in writing that you received this appeal.

Sincerely,

<Signature>
<Owner's name>

Enclosures:
1. Denial letter dated <date>
2. Letter from <clinician>, dated <date>
3. <Records, studies or plan pages>
```

Change the document request to fit the plan. For Medicare, Medicaid,
FEHB and VA the right to documents comes from their own rules; ask
plainly for "the case file and the criteria used".

## Records and claim-file request

```
Re: Request for the claim file, <claim or reference number>

Please send me, free of charge, copies of all documents, records and other
information relevant to my claim, including: the complete claim and
appeal file; any internal rule, guideline, protocol, medical policy or
criteria relied on, with its version or date; the reviewer's notes; the
name, specialty and credentials of each medical expert consulted; and the
plan document provisions applied. Please send them to <address or email>.
```

For a provider's records and itemized bill, ask under the HIPAA right of
access (45 CFR 164.524): the medical record for the dates of service, and
the billing records, including the itemized statement with CPT, HCPCS and
revenue codes. The provider must act within 30 days and may charge only a
reasonable, cost-based fee.

## When the letter suggests automated review

`appeal scan` flags words such as "automated review", "algorithm",
"proprietary criteria" and vendor names (InterQual, MCG, EviCore,
naviHealth, Carelon). It does not prove a machine decided. Add the
paragraphs that fit; they ask, they do not accuse. They are adapted from
Fight Health Insurance's algorithmic-review template blocks (Apache-2.0),
reworded.

- **General:** "Please disclose all criteria, guidelines, software tools,
  algorithms, vendor inputs and decision rules used in this decision, and
  whether any automated or algorithmic process contributed to the denial."
- **Human review:** "Please send the medical-necessity criteria and plan
  provisions relied on, explain how they apply to my documented condition,
  and have this appeal reviewed by a qualified clinician on my individual
  clinical facts."
- **Medicare Advantage:** "Please confirm that any decision-support tool
  was used only to assist, and that this decision rests on my individual
  circumstances (my medical history, my physician's recommendations and
  clinical notes) and Medicare coverage rules, as 42 CFR 422.101(c)(1)(i)
  requires."
- **Vendor:** "If <vendor> reviewed this request, please identify the
  criteria set and version it applied and the rationale for my case."

Some states require a licensed clinician to make medical-necessity denials
or bar algorithms as the only basis: check `appeal citations --state <ST>
--topic automated-review`.

## External review request

Use the form the denial or the state names. Attach the final denial, the
appeal and its enclosures. Say briefly why the plan's decision is wrong,
in the same order as the appeal. See `references/external-review.md`.

## Complaint to a regulator

Short and factual: who the plan is, what it decided, what rule it did not
follow (a missed deadline, a notice without a reason, refused documents),
and what the owner asks the regulator to do. Attach the letters. The owner
files it; the regulator's contacts come from `appeal regulator <ST>`.
