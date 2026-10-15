# After a death in the UK

Contains public sector information licensed under the Open Government
Licence v3.0 (https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/).
Adapted from GOV.UK's "What to do when someone dies: step by step"
(https://www.gov.uk/when-someone-dies, updated 2025-08-14) and the guides it
links, read on 2026-10-15. Changes: condensed, reworded, and clocks added
for the command. The facts and dates the command uses are in
`references/data/uk.json`, covering deaths from 2025-01-01 to 2027-12-31.

This is information, not legal or tax advice. GOV.UK suggests Citizens
Advice or a probate practitioner, such as a solicitor, for help with a will.
Scotland ("confirmation") and Northern Ireland have their own probate rules.

## The ten GOV.UK steps

1. **Register the death.** The doctor confirms the death and a medical
   examiner checks the cause. Once the medical examiner's office confirms
   you can register, register within 5 days of that confirmation (8 days in
   Scotland), weekends and bank holidays included. Tell the register office
   at once if you need longer. The registrar gives the green form for the
   funeral. Separate guidance covers a coroner, a death abroad, a
   stillbirth and a missing person.
2. **Tell government.** Tell Us Once reports the death to HMRC, DWP, the
   Passport Office, DVLA, the local council, Veterans UK, Social Security
   Scotland and some public sector pension schemes. Use it within 28 days
   of getting the reference number. It works when the person lived in
   England, Scotland or Wales, not Northern Ireland or permanently abroad.
   Get permission from the spouse or civil partner, next of kin or executor
   before giving their details. Without Tell Us Once, contact HMRC's
   Bereavement Helpline, DWP's Bereavement Service (0800 151 2012), DVLA
   and HM Passport Office directly. Organisations outside government
   (employer, private pensions, banks, utilities, landlord) are told
   separately; pension payments should be stopped quickly to avoid
   repayments.
3. **Arrange the funeral.** A Funeral Expenses Payment may help someone on
   a qualifying benefit; apply within 6 months of the funeral.
4. **Bereavement benefits.** Bereavement Support Payment for a partner
   under State Pension age: claim within 3 months of the death for the full
   amount; claims are usually possible up to 21 months. Statutory Parental
   Bereavement Pay and Leave if a child died; Guardian's Allowance for
   someone bringing up a child whose parents have died.
5. **Your own benefits, pension and taxes** may change.
6. **Bereavement support** from GOV.UK's list and local councils.
7. **Visas.** If the owner's right to live in the UK depended on the person
   who died, they may need a new visa.
8. **Value the estate and check Inheritance Tax.** Inheritance Tax is due
   by the end of the sixth month after the death (a death in January means
   31 July), with interest after that. Get the payment reference at least 3
   weeks before paying. If tax is owed, report the estate's value on IHT400
   within one year.
9. **Apply for probate**, if the banks and others need it. The original
   will goes with the application. Make no financial plans and do not put
   property on the market before probate is granted.
10. **Deal with the estate.** Pay debts and taxes, distribute the estate,
    update property records.

## How to use the command

`estate steps --country uk --death-date <date> --with partner
inheritance-tax --confirmation-date <date> --reference-date <date>`.
Add `--scotland` when the death is registered in Scotland. Turn it into
tasks with `estate track new ... --country uk` and `estate track seed`, and
date the registration, Tell Us Once and funeral-payment tasks later with
`estate track event <case> --confirmation-date ... --reference-date ...
--funeral-date ...`.

The digital steps (phone, accounts, platforms) are the same as in the US:
see `references/accounts.md`.
