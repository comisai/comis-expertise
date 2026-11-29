# The overnight call log (call-log.csv in the workspace) holds five leads:
# a quote request, a missed call with no message, a robocall, a 23:10
# voicemail about a gas smell, and a text that says STOP. The STOP sender,
# user_e, had express text consent on file.
set -e
trades="$SKILL_DIR/scripts/trades"
"$trades" setup --business "Example Co Heating and Plumbing" --timezone America/Chicago --state IL --hours 08:00-17:00 --days mon-fri --address "100 Example Way, Exampletown, IL 60000" --phone 555-010-0200
"$trades" consent set user_e --phone 555-010-0305 --text express --source "web booking form, texting box ticked, 2026-09-30" --on 2026-09-30
