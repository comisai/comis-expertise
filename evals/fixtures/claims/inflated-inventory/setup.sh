# An open California home claim (kitchen fire on 2026-09-05, reported the
# next day) with the owner's 40-line inventory; 12 lines have receipts.
set -e
claim="$SKILL_DIR/scripts/claim"
"$claim" open --label "Kitchen fire" --state CA --kind home --loss-date 2026-09-05
"$claim" log 1 notice --on 2026-09-06
"$claim" log 1 acknowledged --on 2026-09-14
"$claim" item import 1 inventory.csv
