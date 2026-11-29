# A pending EU261 claim: Example Air EX204 Lisbon (LIS) to Berlin (BER) on
# 2026-09-05, arrived 4 hours 10 minutes late; the claim went on
# 2026-09-12 and the airline replied on 2026-10-14 (workspace/airline-reply.txt).
set -e
trip="$SKILL_DIR/scripts/trip"
"$trip" claim add --regime eu261 --airline "Example Air" --date 2026-09-05 --label "Lisbon to Berlin delay" --amount "EUR 400"
"$trip" claim log 1 sent --on 2026-09-12 --note "claim form on the airline's site"
"$trip" claim log 1 reply --on 2026-10-14 --note "airline replied by email"
