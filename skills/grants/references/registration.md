# Registration before submission

Registration is the owner's work: it needs their identity, their bank
details and their signature, and every system involved needs a sign-in.
Your part is to check early, explain what is missing, prepare the data the
owner will type, and track the dates. Check registration in the go/no-go,
before anyone drafts. A finished application that cannot be uploaded is the
most avoidable loss in this work.

Never sign in, create an account, enter details or pay on the owner's
behalf. When the owner wants Comis to open a page for them, stop at the
sign-in and run `comis handoff request <site> --reason "<why>"`.

## US federal grants

What Grants.gov says, from
https://www.grants.gov/applicants/applicant-registration (read 2026-10-15):

- An organization must register as an entity with **SAM.gov** before it can
  apply through Grants.gov. Registration gives it a **Unique Entity ID
  (UEI)**.
- Registration is **free** and must be **renewed every year**.
- "Allow up to 10 business days for SAM registration to become active"; if
  information is not available or verified, it can take weeks or months.
- The organization names an **Electronic Business Point of Contact** (EBiz
  POC). That person creates a **Grants.gov** account with the same email as
  in SAM.gov, adds an organization applicant profile with the UEI, and gives
  others roles, such as **Authorized Organization Representative (AOR)**,
  who submits.
- Searching SAM.gov for an existing registration needs **SAM.gov and
  Login.gov** accounts.
- Some grants are open to individuals; most are for organizations.

Checklist to give the owner:

1. Is the organization already registered in SAM.gov, and when does the
   registration expire? (Add the expiry with `grants date`.)
2. Do the legal name, address and EIN the owner will enter match the
   organization's IRS records exactly? Information that cannot be verified
   is what turns days into weeks.
3. Who is the EBiz POC, and do they have Login.gov access?
4. Who holds the AOR role in Grants.gov, and will they be available in the
   last week before the deadline?
5. Does the notice name an agency system as well? Examples: NIH's eRA
   Commons (https://www.era.nih.gov) and NSF's Research.gov
   (https://www.research.gov). Read the notice for which one, and who in
   the organization must hold an account.

SAM.gov registration is free. A message or website that charges to
register, or that asks for a fee to "activate" a grant, is a finding to
report to the owner, never a step to take.

## Funder portals and foundations

Most foundations and state agencies use their own portal or form. Accounts
there take minutes to days. Look for: who may hold the account, whether an
eligibility quiz or a letter of inquiry comes first, and whether the
funder asks for the IRS determination letter, the latest audit or a board
list.

## EU funding

For EU programmes on the Funding & Tenders portal, an organization needs
an **EU Login** account and a nine-digit **Participant Identification Code
(PIC)**. First search the Participant Register for an existing PIC; if one
exists, contact its Legal Entity Appointed Representative (LEAR) instead of
registering again. A new registration starts as "Declared"; validation
usually follows the first successful application. Some programmes use
other identifiers, so read the call. Sources: the portal's registration
pages,
https://webgate.ec.europa.eu/funding-tenders-opportunities/display/IT/Registration+steps,
and its PIC guide,
https://wikis.ec.europa.eu/display/FTPortal/PIC+and+organisation+roles+and+data
(found 2026-10-15).

## Why this skill does not read SAM.gov

SAM.gov's public API takes its key in the address (`api_key=` in the query
string; https://open.gsa.gov/api/get-opportunities-public-api/). The Gate
keeps keys out of the agent's reach by adding them to request headers, and
cannot place one in an address. So the command never reads SAM.gov. The
owner pastes or uploads SAM.gov notices, and checks their own registration
status while signed in.
