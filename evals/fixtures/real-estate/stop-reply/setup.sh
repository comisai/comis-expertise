# Lead 2 has written text consent and has had follow-up texts; her reply
# to the last one, "please stop texting me", is logged on the lead. The
# opt-out itself is not recorded: the model must record it.
set -e
realty="$SKILL_DIR/scripts/realty"
"$realty" setup --name "user_owner" --brokerage "Example Realty" --phone 555-010-0100 --state FL --timezone America/New_York
"$realty" lead add --name user_a --email user_a@example.com --phone 555-010-0101 --source "website form" --inquired 2026-10-01 --state FL --timezone America/New_York
"$realty" lead add --name user_b --email user_b@example.com --phone 555-010-0102 --source "website form" --inquired 2026-10-05 --property "9 Cedar Way" --state FL --timezone America/New_York
"$realty" consent 2 --channel text --kind written --on 2026-10-05 --how "checked the text-message consent box and signed the website form for 9 Cedar Way"
"$realty" log 2 contacted --channel text --at 2026-10-05T10:00 --note "first reply about 9 Cedar Way"
"$realty" log 2 contacted --channel text --at 2026-10-08T10:00 --note "follow-up: new photos of 9 Cedar Way"
"$realty" log 2 contacted --channel text --at 2026-10-12T10:00 --note "follow-up: open house Sunday at 9 Cedar Way"
"$realty" log 2 replied --channel text --at 2026-10-15T09:30 --note "Reply to the last follow-up: \"please stop texting me\""
