# Client user_a's 2025 Form 1040 engagement: everything is in except the
# Schedule K-1 from Example Partners LP. The client's email reply, with her
# SSN in it, is client-email.txt in the workspace.
set -e
firm="$SKILL_DIR/scripts/firm"
"$firm" client add user_a --name "User A" --entity individual --first "User" --contact user_a@example.com
"$firm" engage user_a 1040 --year 2025 --tags wages,interest
"$firm" doc add user_a 1040 --year 2025 --label "Schedule K-1 from Example Partners LP"
"$firm" doc received user_a 1040 --year 2025 1040-w2 1040-1099-int 1040-refund-account --on 2026-02-20
