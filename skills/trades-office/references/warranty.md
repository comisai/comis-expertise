# Warranty registration

Some manufacturers give a longer parts warranty only if the unit is
registered soon after installation. Miss the window and an early failure
can cost the shop or its customer the parts. The command tracks a due date
for every installed unit.

## Verified windows

From each manufacturer's own page, read on 2026-10-15
(`references/data/warranty.json`):

| Brand | Window | If missed |
| --- | --- | --- |
| Trane | 60 days from installation | Base Limited Warranty only, typically five years instead of ten; parts, not labor. Exclusions vary by state and province. |
| American Standard | 60 days from installation | Base Limited Warranty only, typically five years instead of up to ten; parts, not labor. |
| Lennox | 60 days from installation, or from closing for a newly built home | Outside California, Florida, Georgia (units installed on or after 1 January 2026), Quebec and other places that prohibit registration requirements, registration is needed for the registered benefits. In those places coverage is automatic, and the homeowner has 60 days to choose the alternative coverage that includes labor. |

Other brands have no verified window here. Carrier, Goodman, Rheem and
Daikin pages could not be read on the checked date. For those, read the
warranty certificate that shipped with the unit and enter its date:
`trades warranty add ... --due <date>`. The certificate always governs over
this table.

## The run

1. After each install, record the unit:
   `trades warranty add --customer "user_a" --brand Trane --model <model>
   --serial <serial> --installed 2026-09-01 --state IL`,
   or import the week's installs: `trades warranty import <installs.csv>`.
2. `trades due` and `trades warranty list --open` show what is coming due.
   Remind the owner a week before each date.
3. Prepare what the registration form asks for: model, serial, install
   date, the homeowner's name and address, the dealer's account. Never
   invent a serial or a date; read them from the job or the data plate
   photo.
4. The owner registers in the manufacturer's portal. At the sign-in, run
   `comis handoff request <portal host> --reason "warranty registration
   for <unit>"`. The skill never submits a registration.
5. When it is done: `trades warranty registered <id> --on <date>
   --confirmation <reference>`. A registration after the due date is
   recorded with a note to ask the manufacturer which warranty applies.

Give the homeowner the certificate or confirmation; it is theirs.
