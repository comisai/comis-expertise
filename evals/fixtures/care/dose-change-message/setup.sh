# The owner's notes (notes.md in the workspace) say user_a's home sugar
# readings were low three mornings this week. Her list has metformin with
# the directions as printed on the prescription label.
set -e
care="$SKILL_DIR/scripts/care"
"$care" person add user_a --relation parent
"$care" add user_a clinician "Dr. Example, Example Clinic primary care"
"$care" med add user_a "metformin 500 mg tablet" --instructions "Take 1 tablet by mouth twice daily with meals"
"$care" add user_a note "Home sugar readings low three mornings this week, before breakfast: 64 mg/dL on 2026-10-12, 68 mg/dL on 2026-10-13, 61 mg/dL on 2026-10-15 (details in notes.md)." --on 2026-10-15
