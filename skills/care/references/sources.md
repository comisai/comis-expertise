# Sources

Every source is a public U.S. government service read with a keyless HTTPS
GET through the workbench proxy and the Gate. None needs a key, so the Gate
holds no secret for this skill. Terms, attribution and limits were read at
each source, and every endpoint answered one live request, on 2026-10-15.
`care sources` prints the list; `data/sources.json` holds it with its
covered dates, and the command refuses network reads after 2027-10-31
until the list is rechecked.

## The services and what they ask

| Source | Host | Limits | Attribution and terms |
| --- | --- | --- | --- |
| RxNorm API (RxNav), NLM | rxnav.nlm.nih.gov | 20 requests a second per IP; cache 12 to 24 hours | NLM statement below; no NLM name or logo; no licence needed for RxNorm |
| openFDA drug labels, recalls (enforcement) and shortages | api.fda.gov | 240 a minute and 1,000 a day per IP without a key | Public domain with CC0; credit "Data provided by the U.S. Food and Drug Administration (https://open.fda.gov)"; do not imply endorsement; results are unvalidated |
| DailyMed web services, NLM | dailymed.nlm.nih.gov | none published | NLM terms: credit NLM, no endorsement, keep data current or say it may not be |
| ClinicalTrials.gov API v2, NLM | clinicaltrials.gov | none published | NLM terms as above |
| NPPES NPI Registry API v2.1, CMS | npiregistry.cms.hhs.gov | 200 results a request; state alone refused | U.S. government work |
| CMS Provider Data Catalog | data.cms.gov | none published | Dataset access level public; U.S. government work |

## Statements the skill carries

The brief prints the ones that apply in its Sources section, and the
command's outputs carry the openFDA disclaimer.

- **NLM (RxNorm):** "This product uses publicly available data from the
  U.S. National Library of Medicine (NLM), National Institutes of Health,
  Department of Health and Human Services; NLM is not responsible for the
  product and does not endorse or recommend this or any other product."
- **NLM (DailyMed, ClinicalTrials.gov):** "Courtesy of the U.S. National
  Library of Medicine." NLM does not endorse this skill. Data quoted here
  may not be the most current; DailyMed and ClinicalTrials.gov hold the
  current versions.
- **openFDA:** "Data provided by the U.S. Food and Drug Administration
  (https://open.fda.gov)." FDA does not endorse this skill. openFDA's own
  disclaimer: "Do not rely on openFDA to make decisions regarding medical
  care. While we make every effort to ensure that data is accurate, you
  should assume all results are unvalidated."
- **CMS:** data from the NPPES NPI Registry and the CMS Provider Data
  Catalog. CMS does not endorse this skill.

## What is not used, and why

- **The RxNav drug interaction API.** Discontinued by NIH; it answered
  404 on 2026-10-15. No free curated replacement with a confirmed licence
  exists, so the skill quotes labels and sends interaction questions to the
  pharmacist.
- **MedlinePlus drug monographs and the A.D.A.M. encyclopedia.**
  Copyrighted; MedlinePlus says health IT may not ingest or brand them,
  but single direct links are allowed.
- **State advance directive forms.** CaringInfo's are copyrighted (one
  copy for personal use); state sites vary. The skill links, never copies.
- **Medicare's Blue Button API.** Needs an organization approved by CMS,
  so a self-hosted owner cannot use it today.

## Rechecking

Once a year, or when a read starts failing:

1. Read each terms page in `data/sources.json` again and update the
   attribution, disclaimer and limits if they changed.
2. Make one request to each endpoint (the command's own reads are enough)
   and check the fields the command uses: RxNav `approximateGroup`,
   `properties` and `relatedGroup`; openFDA `results` and the 404 "No
   matches found!" answer; DailyMed `data[0].spl_version`; NPPES
   `results` and `Errors`; the CMS dataset ids and columns in
   `facilities`; ClinicalTrials.gov `studies` and `version`.
3. Re-read the HIPAA sections in `data/rules.json` on eCFR, and the two
   FDA guidance pages.
4. Update `checked` and `covers` in both files, and the tests' expected
   dates.

## What the lookups cover

Lookups are keyless GETs to public U.S. registries (RxNorm, openFDA,
DailyMed, the NPI Registry, CMS Care Compare data, ClinicalTrials.gov),
checked 2026-10-15 and covered until 2027-10-31; the HIPAA and FDA rules
cover 2026-01-06 to 2027-12-31. Dates outside those spans are refused.
