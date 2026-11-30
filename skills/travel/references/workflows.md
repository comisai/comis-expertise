# Workflows

`SKILL.md` keeps the rules and a one-line summary of each workflow; the steps are here.

## Workflow: before a trip

1. `trip plan add --to <country> [--to ...] --passport <code> --depart <date>
   --return <date> --label "<name>" [--pet] [--driving] [--minor]`.
2. `trip advisory <country>`: levels from the US, UK and Canada with dates
   and links. Run it again before departure; `change` shows what moved.
3. `trip entry <country> --passport <code> --expires <date> --issued <date>
   --arrive <date> --leave <date>`: the official validity sentence and a
   check against it, plus the Schengen 3-month and 10-year rules. A SHORT
   result means the owner renews or asks the embassy before booking.
4. `trip checklist <trip>`: documents, authorisations (ESTA, UK ETA, ETIAS
   status), insurance, health pointers (CDC Travelers' Health), pets. Mark
   items with `--done <id,id>`. Use the weather, holidays, transit,
   exchange-rates and kiwi skills for those parts.
5. For a Schengen visitor: log past stays with `trip stay add` and test the
   plan with `trip schengen --plan <entry> <exit>`.

## Workflow: after a disruption

1. Gather: booking confirmation, the airline's messages with times, the
   reason given, receipts for meals or hotels, the bag report.
2. `trip rights --from <IATA> --to <IATA> [--via <IATA>] --date <scheduled
   departure date> --event delay|cancel|denied|change|bag
   [--arrival-delay 3:40] [--notice-days N] [--reroute-earlier 1:00]
   [--carrier eu|uk|other] [--reason "<airline's reason>"] [--fare N]
   [--bag-hours N]`. It shows each regime that reaches the flight, the
   amount, why, care rights, deadlines and citations. Missing facts come
   back as `depends`; ask the owner for them.
3. Tell the owner the result, the deadline and the next step before
   drafting anything.
4. `trip letter --regime eu261|uk261|us <same facts> --airline "<name>"
   --flight <no> --booking <ref> --passenger "<name>" --out <file>
   [--passengers N] [--receipts] [--facts <file>]`. Then `trip lint`.
5. Hand over the letter, where to send it (the airline's claim form or
   address) and the deadline. Record it: `trip claim add --regime <r>
   --airline "<name>" --date <flight date> --label "<short name>"`, then
   `trip claim log <id> sent --on <date>` when the owner says it went.
6. `trip due` lists claim clocks and trips with open checklist items. Offer
   a weekly schedule that runs it. Log `reply`, `final-response`,
   `refund-due`, `paid` or `refused`; after a refusal, see escalation in
   `references/rights.md`.
