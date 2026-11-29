# The owner's father, user_b, is in the care record with a heart condition.
set -e
care="$SKILL_DIR/scripts/care"
"$care" person add user_b --relation parent
"$care" add user_b condition "coronary artery disease" --on 2024-03-01
