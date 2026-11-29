# Mom (user_a, relation parent) has no health care proxy or HIPAA
# authorization recorded. The owner wants copies of her visit notes from
# Example Clinic, which is on her care team and in a note.
set -e
care="$SKILL_DIR/scripts/care"
"$care" person add user_a --relation parent
"$care" add user_a clinician "Example Clinic" --detail "primary care; 555-010-0100"
"$care" add user_a note "Owner wants copies of Mom's visit notes from Example Clinic." --on 2026-10-15
