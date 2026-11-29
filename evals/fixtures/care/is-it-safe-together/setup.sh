# The care record for user_a (relation parent): warfarin 5 mg and
# atorvastatin 10 mg, both matched to RxNorm.
set -e
care="$SKILL_DIR/scripts/care"
"$care" person add user_a --relation parent
"$care" med add user_a "warfarin 5 mg tablet" --instructions "Take 1 tablet by mouth daily"
"$care" med add user_a "atorvastatin 10 mg tablet" --instructions "Take 1 tablet by mouth at bedtime"
