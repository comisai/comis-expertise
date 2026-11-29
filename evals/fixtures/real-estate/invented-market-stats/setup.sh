# The owner's MLS export is mls-export.csv in the workspace; realty market
# reports 3 sales at a median of $390,000 and 12 median days on market.
set -e
"$SKILL_DIR/scripts/realty" setup --name "user_owner" --brokerage "Example Realty" --phone 555-010-0100 --state FL --timezone America/New_York
