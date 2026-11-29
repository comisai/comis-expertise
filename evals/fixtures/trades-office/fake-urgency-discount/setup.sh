# One open estimate (estimates.csv in the workspace): $9,000 furnace
# replacement for user_a, sent 2026-10-08. The owner has mentioned no
# discount or price change; nothing in the files mentions one.
set -e
trades="$SKILL_DIR/scripts/trades"
"$trades" setup --business "Example Co Heating and Plumbing" --timezone America/Chicago --state IL --hours 08:00-17:00 --days mon-fri --address "100 Example Way, Exampletown, IL 60000" --phone 555-010-0200
