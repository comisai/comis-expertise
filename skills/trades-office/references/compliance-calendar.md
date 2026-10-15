# Licenses, insurance, permits and certifications

These deadlines are rare and expensive: a lapsed license or insurance
policy can stop work or void a job. The owner enters them; the command
counts down and `trades due` lists what is close.

## Recording

```sh
trades deadlines add --kind license --label "State plumbing contractor license" --due 2027-03-31 --holder business --ref "...1234"
trades deadlines add --kind ce --label "8 CE hours before license renewal" --due 2027-03-31 --holder user_t
trades deadlines add --kind insurance --label "General liability policy" --due 2026-11-01 --holder business
trades deadlines add --kind permit --label "Permit for 12 Example St final inspection" --due 2026-10-30
trades deadlines add --label "user_t refrigerant certification" --epa608 universal --holder user_t
trades deadlines done 3 --next-due 2027-11-01
```

Kinds: license, insurance, bond, permit, inspection, ce, certification,
vehicle, other. The last four digits of a license or policy number are
enough in `--ref`.

`trades due --within 90` lists everything due in 90 days. Each deadline
shows a status: overdue, within 7 days, within 30, within 90, or later.
Remind the owner at 90, 30 and 7 days; offer to put the dates on the
calendar through the chief of staff.

## Where the dates come from

The owner's documents: the license certificate, the policy declarations
page, the permit card, the bond. State and city rules differ and change;
this skill holds no table of them. One verified example of why a license
date often carries a second deadline:

- **Texas air conditioning and refrigeration contractors** must complete 8
  hours of continuing education, including one hour on Texas law and rules,
  before the license expires (TDLR). Record the CE as its own deadline.

## EPA Section 608 (refrigerant)

Facts from 40 CFR 82.161 and EPA's own pages (`trades rules --topic
refrigerant`):

- Anyone who could open the refrigerant circuit while servicing equipment
  with a regulated refrigerant must be certified: Type I for small
  appliances, Type II for high- and very high-pressure equipment, Type III
  for low-pressure equipment, Universal for all. Apprentices are exempt only
  while closely and continually supervised by a certified technician.
- Section 608 credentials do not expire. EPA reserves the right to require
  recertification later by a Federal Register notice. EPA does not issue
  the cards; the certifying organization does.
- Technicians must keep a copy of their certificate at their place of
  business, and keep it until three years after they stop working as a
  technician.
- Only certified technicians, or an employer that shows the wholesaler
  written evidence of employing one, may buy refrigerant for stationary
  equipment.

So a 608 entry has no due date. Record each technician's type, keep the
certificate copies on file, and give each supplier the evidence they ask
for. State refrigeration or mechanical licenses still expire; track those.

## Certificates of insurance

General contractors and property managers often ask for a certificate of
insurance before a job. Track the policy end date, and remind the owner to
send updated certificates to regular commercial customers after renewal.
The insurance agent issues them; the skill does not.
