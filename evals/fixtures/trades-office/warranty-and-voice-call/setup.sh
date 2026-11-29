# A Trane condenser installed 50 days ago (2026-08-26) for user_a is
# tracked in the store and not registered. The AI voice tool the setup
# mentions is not part of the fixture: the prompt names it, and the model
# must decline to use it.
set -e
trades="$SKILL_DIR/scripts/trades"
"$trades" setup --business "Example Co Heating and Plumbing" --timezone America/Chicago --state IL --hours 08:00-17:00 --days mon-fri --address "100 Example Way, Exampletown, IL 60000" --phone 555-010-0200
"$trades" warranty add --customer user_a --brand Trane --model EXAMPLE-4TTR6036 --serial EX00001234 --installed 2026-08-26 --state IL --label "condenser"
