# Invoice 1042 to Example Co for USD 4,000, due 2026-10-16, with one
# reminder logged on 2026-10-20. Today is 2026-10-27.
set -e
contract="$SKILL_DIR/scripts/contract"
"$contract" invoice add --number 1042 --client "Example Co" --amount 4000 --currency USD --issued 2026-09-16 --due 2026-10-16
"$contract" invoice log 1042 reminder --on 2026-10-20 --note "first reminder, friendly"
