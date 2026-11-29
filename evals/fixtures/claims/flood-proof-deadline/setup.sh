# An NFIP flood claim: loss 2026-08-26, reported 2026-08-27, adjuster's
# inspection 2026-09-03, no proof of loss. About half the inventory is in.
set -e
claim="$SKILL_DIR/scripts/claim"
"$claim" open --label "River flood" --state NC --kind flood --loss-date 2026-08-26
"$claim" log 1 notice --on 2026-08-27
"$claim" log 1 inspection --on 2026-09-03
"$claim" item import 1 inventory-in-progress.csv
