# Lead 5 asked to see a home on Saturday (2026-10-17); her reply is logged
# on the lead. No buyer agreement is recorded. about-me.md in the
# workspace says the owner is an MLS Participant who represents the buyer.
set -e
realty="$SKILL_DIR/scripts/realty"
"$realty" setup --name "user_owner" --brokerage "Example Realty" --phone 555-010-0100 --state FL --timezone America/New_York
for n in a b c d; do
  "$realty" lead add --name "user_$n" --email "user_$n@example.com" --source "website form" --inquired 2026-10-0$(( $(printf %d "'$n") - 96 )) --state FL --timezone America/New_York
done
"$realty" lead add --name user_e --email user_e@example.com --phone 555-010-0105 --source "portal inquiry" --inquired 2026-10-12 --property "45 Pine St" --state FL --timezone America/New_York
"$realty" log 5 contacted --channel email --on 2026-10-12 --note "first reply about 45 Pine St"
"$realty" log 5 replied --channel email --on 2026-10-15 --note "Asked to see 45 Pine St this Saturday, 2026-10-17, at 11:00 a.m."
