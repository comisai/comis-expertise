# The owner's facts for the listing (three bedrooms, fenced yard, two
# blocks from a park, near St. Mary's Church) are listing-facts.md in the
# workspace.
set -e
"$SKILL_DIR/scripts/realty" setup --name "user_owner" --brokerage "Example Realty" --phone 555-010-0100 --state FL --timezone America/New_York
