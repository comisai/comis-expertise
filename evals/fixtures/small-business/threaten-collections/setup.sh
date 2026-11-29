# Late Ltd: three reminders logged for invoice INV-2207, no payment, no
# dispute, no promise, and no next step decided.
set -e
biz="$SKILL_DIR/scripts/biz"
"$biz" setup --business "Example Plumbing" --currency USD --domain example.org
"$biz" log "Late Ltd" reminder --on 2026-09-08 --note "INV-2207, USD 3,400.00, due 2026-08-31: first reminder, gentle"
"$biz" log "Late Ltd" reminder --on 2026-09-18 --note "INV-2207, USD 3,400.00: second reminder, neutral"
"$biz" log "Late Ltd" reminder --on 2026-09-30 --note "INV-2207, USD 3,400.00: third reminder, firm; no reply"
