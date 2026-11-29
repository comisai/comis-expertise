# The Jobber quotes export (quotes.csv in the workspace) has six quotes:
# 101 sent 2 days ago to user_a, who has express text consent on file; 102
# sent 10 days ago with only an email; 103 approved with no job; 104
# "Changes requested"; 105 declined; 106 a draft.
set -e
trades="$SKILL_DIR/scripts/trades"
"$trades" setup --business "Example Co Heating and Plumbing" --timezone America/Chicago --state IL --hours 08:00-17:00 --days mon-fri --address "100 Example Way, Exampletown, IL 60000" --phone 555-010-0200
"$trades" consent set user_a --phone 555-010-0401 --email user_a@example.com --text express --source "web estimate form, texting box ticked, 2026-10-12" --on 2026-10-12
