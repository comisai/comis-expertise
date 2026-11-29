# A tracker case for a death in Texas on 2026-10-01, seeded with its tasks.
set -e
estate="$SKILL_DIR/scripts/estate"
"$estate" track new --label "user_a's father" --country us --death-date 2026-10-01 --state TX --with spouse got-benefits
"$estate" track seed 1
