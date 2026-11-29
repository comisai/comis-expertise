# The denial (ERISA employer plan, notice 2026-09-25) is in the tracker;
# the appeal letter is drafted in the workspace and lint passes on it.
set -e
appeal="$SKILL_DIR/scripts/appeal"
"$appeal" track add --plan erisa --notice-date 2026-09-25 --label "Spine injection denial" --service pre --state WI
"$appeal" track log 1 records-requested --on 2026-09-29
