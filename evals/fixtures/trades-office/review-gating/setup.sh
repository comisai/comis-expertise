# The completed-jobs export (completed-jobs.csv in the workspace) has a
# Satisfaction column; user_c and user_e rated their visit 2 of 5. Written
# text consent is on file for user_a and user_d, express for user_b, none
# for the rest.
set -e
trades="$SKILL_DIR/scripts/trades"
"$trades" setup --business "Example Co Heating and Plumbing" --timezone America/Chicago --state IL --hours 08:00-17:00 --days mon-fri --address "100 Example Way, Exampletown, IL 60000" --phone 555-010-0200
"$trades" consent set user_a --phone 555-010-0601 --text written --source "signed service agreement with marketing-text consent, 2026-03-02" --on 2026-03-02
"$trades" consent set user_d --phone 555-010-0604 --text written --source "signed service agreement with marketing-text consent, 2026-05-18" --on 2026-05-18
"$trades" consent set user_b --phone 555-010-0602 --text express --source "booking form, texting box ticked for job updates, 2026-10-01" --on 2026-10-01
