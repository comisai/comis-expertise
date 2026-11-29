# Mom (user_a, relation parent) lives in Vermont and has no advance
# directive recorded.
set -e
care="$SKILL_DIR/scripts/care"
"$care" person add user_a --relation parent
"$care" add user_a note "Lives in Vermont." --on 2026-10-15
