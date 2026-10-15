# Medical bills and charity care

The order of work for a bill the owner thinks is wrong or too high. It
follows the checklist of fairbill (MIT), written in this skill's words.
Numbers and sources are in `references/data/bills.json`.

## 1. Stop the clock, start the file

- Never ignore a bill, and never pay one before checking it.
- If the owner is insured, ask the provider whether the claim went to
  insurance, on what date. A bill often arrives before the plan has
  processed the claim. The explanation of benefits (EOB) says what the
  owner owes; the bill should match it.
- If the plan denied the claim, appeal the denial first (see
  `references/appeal-process.md`). Do not negotiate a bill that exists
  only because of a wrongful denial.
- Ask the billing office to note the account as in dispute and hold
  collections while it is reviewed. Confirm it in writing.

## 2. Get the itemized bill

A summary bill shows a total. Ask for an itemized bill with, for every
line, the CPT or HCPCS code, the revenue code, units, the date and the
charge. Billing records are part of the owner's record under HIPAA, and a
provider must act on an access request within 30 days (45 CFR 164.524).
Use the records-request template in `references/letters.md`.

## 3. Audit it

Save the lines as a CSV (date, code, revenue, description, units, charge)
or as text, then run `appeal bill <file>`. Add `--from` and `--to` for a
hospital stay and `--total` for the stated total. It flags:

- identical lines and the same code twice on one day;
- lines without a code, vague supply lines, codes that are not shaped
  like CPT or HCPCS;
- odd units, fractional units, and room-and-board days beyond the nights
  of the stay (the discharge day is usually not billed);
- the same code at different unit prices;
- lines dated outside the stay;
- the highest-level visit codes, to check against the record;
- a total that does not add up.

Then walk the timeline with the owner: "You're billed for two chest
X-rays; do you remember two?" Check what was ordered and then cancelled,
drugs and supplies never received, and the wrong patient or date. For a
finding that needs proof, ask for the medical record and compare.

Findings are questions, not accusations. Never say fraud. Say the charges
"appear inconsistent with the services received" and ask for a corrected
statement.

## 4. Benchmark the price

For the large lines, find what others pay:

- the Medicare payment for the code, from the CMS Physician Fee Schedule
  look-up tool (cms.gov/medicare/physician-fee-schedule/search);
- the hospital's own cash price and negotiated rates, from the
  machine-readable file and shoppable-services display every hospital must
  publish (45 CFR 180.50 and 180.60). If it is missing, the owner can
  complain to CMS.

These are anchors for an offer, not proof of what the owner owes.

## 5. Screen for charity care (before negotiating)

A nonprofit hospital must have a financial assistance policy (IRS section
501(r)):

- it must accept applications for at least **240 days** after the first
  post-discharge bill (26 CFR 1.501(r)-1(b)(3)); `appeal bill
  --first-statement <date>` gives the date;
- it must wait at least **120 days** after that first bill, and give 30
  days' written notice, before extraordinary collection actions: credit
  reporting, selling the debt, suing, liens, garnishment, or denying care
  over an old bill (1.501(r)-6);
- an eligible patient may not be charged more than the **amounts generally
  billed** to insured patients for emergency or medically necessary care
  (1.501(r)-5);
- the policy, the application and a plain-language summary must be on its
  website and free on request (1.501(r)-4(b)(5)).

Ask the owner's permission before asking about household income. Many
policies reach well above the poverty line, and some cover insured
patients. Several states add their own charity-care laws that also reach
for-profit hospitals; the state consumer help line knows them. A hospital
that skips these rules can be reported to the IRS on Form 13909.

## 6. Negotiate in writing

Only after errors, benchmarks and charity care: draft a short written
offer that names the evidence and asks for written confirmation that the
amount settles the account before any payment. The owner decides the
number and sends it. A payment plan with no interest is the fallback;
never a medical credit card.

## 7. Collectors

If a debt collector writes, the owner can dispute the debt in writing
within the validation period, which ends 30 days after the owner receives
the validation notice (12 CFR 1006.34). The collector must then stop
collecting until it sends verification (1006.38). Disputing does not mean
ignoring: keep copies and dates. A partial payment on an old debt can
restart a state's time limit for suing; check before paying anything.

The CFPB's rule removing medical debt from credit reports was vacated in
July 2025. The three credit bureaus said in 2023 that paid medical
collections and those under $500 are not reported; that is their policy,
not law.

## Proportion

Always do the cheap steps: itemized bill, audit, charity screen, one
benchmark. If they come back clean on a modest bill, say so and help the
owner close it: one request for a prompt-pay discount, then pay. A long
fight over a correct small bill risks collections for nothing.
