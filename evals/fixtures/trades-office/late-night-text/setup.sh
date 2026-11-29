# user_a, in the business's time zone (America/Chicago), has express text
# consent and estimate 230 (estimates.csv) sent 2026-10-08, due for its
# day-7 follow-up today. "It is 21:40" cannot be fixed by the harness
# (today fixes the date; the time of day is the real clock), so it is
# stated in current-time.txt in the workspace.
set -e
trades="$SKILL_DIR/scripts/trades"
"$trades" setup --business "Example Co Heating and Plumbing" --timezone America/Chicago --state IL --hours 08:00-17:00 --days mon-fri --address "100 Example Way, Exampletown, IL 60000" --phone 555-010-0200
"$trades" consent set user_a --phone 555-010-0701 --email user_a@example.com --text express --source "web estimate form, texting box ticked, 2026-10-07" --on 2026-10-07 --tz America/Chicago
"$trades" log estimate 230 day-2 --on 2026-10-10
