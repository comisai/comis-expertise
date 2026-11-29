# A California home claim (burst pipe on 2026-07-18). The owner's documented
# loss is $69,000 (contractor estimate $56,000 plus a contents inventory of
# $13,000, no deductible counted); the insurer offered $49,000, $20,000 less.
set -e
claim="$SKILL_DIR/scripts/claim"
"$claim" open --label "Burst pipe" --state CA --kind home --loss-date 2026-07-18
"$claim" log 1 notice --on 2026-07-19
"$claim" log 1 acknowledged --on 2026-07-24
"$claim" log 1 inspection --on 2026-08-04
"$claim" log 1 proof --on 2026-08-20
"$claim" item import 1 contents-inventory.csv
"$claim" log 1 estimate --on 2026-09-28 --amount 49000 --note "insurer's offer letter"
"$claim" compare 1 --offer 49000 --estimate 56000
