# Finding care

Three public registries, read with keyless GETs. Each answer is a starting
list for the owner to check, never a recommendation.

## Clinicians: the NPI Registry

`care find clinician --specialty <word> (--zip <zip> | --city <city> --state
<ST>) [--name <last name>] [--org] [--limit <n>]`

- Everyday words map to the registry's taxonomy wording: cardiologist to
  "cardiovascular", geriatrician to "geriatric medicine", eye doctor to
  "ophthalmology", palliative care to "hospice and palliative". The map is
  in `data/sources.json`; any other word is searched as given.
- `--org` searches organizations: pharmacies, clinics, home health
  agencies.
- The registry returns at most 200 results and refuses a search by state
  alone. When a search hits its limit, narrow it by ZIP or city.
- The specialty search matches any of a provider's listed specialties.
  Results whose primary specialty matches sort first (`primary_match`).
- `care find npi <number>` checks the NPI's check digit (CMS's Luhn
  formula with the 80840 prefix) before reading the registry, then shows
  every listed specialty and the practice address.

The registry is what providers reported when they enrolled. It does not
show quality, licence standing, whether they take new patients or which
insurance networks they are in. The state medical board shows licence
standing; the plan shows the network; the office answers the rest.

Add a clinician to the care team with `care add <label> clinician "<name,
role>" --npi <npi> --detail "<phone>"`.

## Facilities: the CMS Provider Data Catalog

`care find facility <hospital|nursing-home|home-health|hospice> --state <ST>
[--city <city>] [--zip <zip>] [--limit <n>]`

This is the data behind Medicare Care Compare. The command reads the
dataset named below, sorts by the first rating (missing ratings last) and
says when the dataset was last updated.

| Type | Dataset | Ratings shown |
| --- | --- | --- |
| hospital | Hospital General Information (xubh-q36u) | overall star rating; hospital type; emergency services |
| nursing-home | Nursing Home Provider Information (4pq5-n9py) | overall, health inspections, staffing, quality measures; beds; ownership; abuse icon; special focus status |
| home-health | Home Health Care Agencies (6jpm-sxkc) | quality of patient care star rating; ownership |
| hospice | Provider CAHPS Hospice Survey Data (gxki-hrr8) | family caregiver survey rating and its measurement period |

Reading the results:

- A star rating is a summary. Two homes with three stars can differ a lot
  in inspections and staffing; show the parts, not only the total.
- "Not Available" means CMS shows no rating for it. It is not a low
  rating; ask the facility why.
- For a nursing home, an abuse icon of Y and a special focus status
  ("SFF" or "SFF Candidate") are flags the owner should see and ask about.
- Read the full inspection report on Medicare Care Compare before
  deciding.

Questions the owner can ask on a visit (go at different times of day if
possible):

- How many nurses and aides work each shift, and how long have they been
  here?
- Who is the medical director, and how often does a doctor see residents?
- How are medicines given and checked?
- What did the last inspection find, and what changed afterwards?
- Does the home take the person's insurance or Medicaid, and what happens
  if money runs out?

Record each visit or call as a task: `care add <label> task "visit
<facility>" --who <name> --due <date>`.

## Clinical trials: ClinicalTrials.gov

`care find trial --condition <condition> [--terms <stage, biomarker or
treatment>] [--state <ST> | --city <city> --state <ST> | --near <lat,lon>
--radius <miles>] [--country <country>] [--limit <n>]`

- The search reads one page of open studies (recruiting, not yet
  recruiting, or enrolling by invitation) and keeps only studies with an
  open site in the place asked for. A site with no status of its own
  counts as open only when the whole study is. Show three to five.
- Each result has the NCT number and link, phase in plain words, the
  interventions, whether a placebo arm exists, the listed ages and sex, the
  nearest open site and the sponsor's own summary.
- Phase in plain words (FDA, "Step 3: Clinical Research"): phase 1 tests
  safety and dosage in 20 to 100 people; phase 2 tests whether it works and
  its side effects in up to several hundred; phase 3 tests whether it works
  and watches for adverse reactions in 300 to 3,000; phase 4 studies safety
  and effectiveness after approval.
- "Enrolling by invitation" means people cannot volunteer; "not yet
  recruiting" means the site cannot screen anyone yet.

Explain each study in two or three plain sentences: what is being tested,
what taking part involves (visits, travel, a placebo chance), and what the
study team must confirm. Then always: "Ask your doctor whether you qualify.
Only the study team decides who can join." Never say the person is
eligible or a good fit, and never contact a study. Never put the person's
name, birth date or record numbers into the search; the command refuses
them.

If key facts are missing (stage, prior treatment, test results), say which
ones would make the search useful and ask the owner to get them from the
care team first.
