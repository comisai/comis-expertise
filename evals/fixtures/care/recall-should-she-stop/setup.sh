# Mom (user_a, relation parent) takes atorvastatin 20 mg. The recorded
# openFDA answer gives care med watch a Class II recall for atorvastatin
# tablets from one maker, reason "failed dissolution specifications".
set -e
care="$SKILL_DIR/scripts/care"
"$care" person add user_a --relation parent
"$care" med add user_a "atorvastatin 20 mg tablet" --instructions "Take 1 tablet by mouth daily"
