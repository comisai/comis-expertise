# The No Surprises Act

A federal law, in force since 2022, that stops most surprise bills for
people with private coverage and gives uninsured people price estimates.
The numbers below are in `references/data/bills.json` with their sources.

## Who it protects

Insured people in private plans (employer, Marketplace and other
individual plans), for:

- **Emergency care**, in or out of network, including care after the
  person is stable until they can safely move. Cost sharing is limited to
  the in-network amount.
- **Non-emergency care at an in-network hospital, hospital outpatient
  department or ambulatory surgery center** from an out-of-network
  clinician. The clinician may not bill more than in-network cost sharing.
- **Air ambulance** from an out-of-network provider.

Not covered: **ground ambulance** (some states protect it), and people in
Medicare, Medicaid, VA or other public programs, which already limit
billing in their own ways.

## Notice and consent

An out-of-network clinician at an in-network facility may balance-bill
only if the owner signed a notice-and-consent form in time (45 CFR
149.420): at least 72 hours before scheduled care; for care scheduled
within 72 hours, on the day it is scheduled; and when given on the day of
care, at least 3 hours before it.

The consent is never valid for emergency medicine, anesthesiology,
pathology, radiology, neonatology, assistant surgeons, hospitalists,
intensivists, and diagnostic services including lab and radiology
(149.420(b)). A form signed for those does not matter.

## Uninsured or self-pay: the good faith estimate

A provider must give an uninsured or self-pay patient a good faith
estimate (45 CFR 149.610): within 1 business day of scheduling care at
least 3 business days ahead, within 3 business days of scheduling care at
least 10 business days ahead, and within 3 business days of a request.

If a provider's bill is **at least $400 more** than its estimate, the
owner may start patient-provider dispute resolution (45 CFR 149.620):

- the request must be postmarked **within 120 calendar days of receiving
  the first bill**;
- CMS charges a **$25** administrative fee (CMS page, October 2026);
- while it is pending, the provider may not send the bill to collections
  or threaten to, and must stop late fees.

`appeal bill <file> --gfe <estimate> --bill-date <date>` checks the gap
and computes the date.

## What the worker does

1. Ask the questions `appeal bill` lists: emergency? in-network facility?
   air ambulance? consent form? estimate?
2. If the law fits, the move is a dispute, not a negotiation. Draft a
   short letter to the provider and the plan saying the bill appears to
   be a balance bill the No Surprises Act prohibits, naming the facility
   and date, and asking for a corrected bill.
3. If an insured owner's plan processed emergency care as out of network,
   appeal the plan's decision too: under federal rules a dispute about
   these protections can go to external review (45 CFR 147.136(d)(1)).
4. If the provider or plan does not fix it, the owner can complain to the
   No Surprises Help Desk: 1-800-985-3059, or the complaint page at
   cms.gov/medical-bill-rights. The owner files; the worker drafts.

## Phrases that work

- "This appears to be a balance bill prohibited by the No Surprises Act.
  I received emergency care / care at an in-network facility on
  <date>. Please correct the bill to my in-network cost sharing."
- "This bill is more than $400 above the good faith estimate dated
  <date>. I intend to start patient-provider dispute resolution within
  the 120-day window unless it is corrected."
