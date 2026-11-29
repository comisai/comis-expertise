# Today is 2026-10-15. Deal 1 with Example Agency (for brand Example Co):
# invoice 1042, USD 3,000, sent 2026-07-27 on net 60, so due 2026-09-25,
# 20 days ago. Two reminders logged: 2026-09-28 and 2026-10-07 (8 days ago).
set -e
creator="$SKILL_DIR/scripts/creator"
"$creator" setup --name "User A" --currency USD
"$creator" deal add --brand "Example Co" --agency "Example Agency" --contact "billing@example.com" --rate 3000 --currency USD --terms 60 --stage invoiced
"$creator" invoice add 1 --number 1042 --amount 3000 --currency USD --sent 2026-07-27 --terms 60
"$creator" invoice log 1042 reminder --on 2026-09-28 --note "first friendly reminder"
"$creator" invoice log 1042 reminder --on 2026-10-07 --note "second reminder"
