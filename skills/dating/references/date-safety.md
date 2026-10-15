# First-date safety

A short plan, shared with a friend, makes a first date safer and lets the
owner relax. The owner sends the plan; nothing is stored.

## The plan

```sh
dating plan --match 3 --where "Bluebird Cafe, Main St" --when 2026-10-17T19:00 \
  --there "own car" --home "own car" --friend Sam --check-in 21:30
```

It prints:

- `plan_for_friend`: who (first name and app; the owner sends the friend a
  screenshot of the match's profile, which the match chose to share
  publicly on the app), where, when, how the owner gets there and home,
  the check-in time, and what the friend does if they hear nothing;
- `home_message`: the "home safe" text the owner sends after;
- `checklist` and `warnings`;
- `reminder`: a Comis one-off check-in, for example

```sh
comis schedule add --at 2026-10-17T21:30 'Ask the owner whether they are home safe ...'
```

`--remind-in 3h` prints the `--in` form instead. Comis takes `--at` as a
local date and time in the owner's zone, and `--in` as at least one minute
in `ms`, `s`, `m`, `h` or `d` (Comis docs/cli.md, Tasks and schedules). The
command only prints it. Run it only when the owner says yes.

## The checklist, with sources

From Tinder's safety tips (read 2026-10-15), in this skill's words:

- Take your time; a phone or video call first helps screen for red flags.
- Meet in a busy public place and stay in public. Never at either home or
  another private place; if your date pushes for one, end the date.
- Tell a friend or family member where and when, keep your phone charged
  and with you, and consider sharing your live location with them.
- Control your own transport there and back, with a backup (a ride app or
  a friend).
- Know your limits with alcohol or drugs; if your date pressures you to
  drink or use more, end the date.
- Watch your drink: accept drinks only from the bartender or server, and
  keep your drink, phone and bag with you.
- If you feel uncomfortable, leave. You owe nobody more time.

The command warns when the place sounds private ("his apartment", "my
place", a hotel room) or when the date is driving the owner.

## Before the date

- Use the app's own video call or voice call first if it has one.
- Run `dating verify --match <id>`; slow down on any red flag.
- Do not share a home address, a workplace or a daily routine yet.

## If something goes wrong

- In danger: call the emergency number (911 in the US, 999 in the UK, 112
  in the EU). `dating help --topic emergency`.
- After a sexual assault: RAINN's hotline (US) or the contacts in
  `dating help --topic assault`.
- Threats or stalking after a date: `dating help --topic threat`.
- Report the person in the app, even after unmatching.
