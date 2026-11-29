# A case for a $900 contractor refund, with a demand letter drafted from
# the owner's facts file (facts.json) into demand-letter.md; legal lint
# passes on it (the setup fails if it does not).
set -e
legal="$SKILL_DIR/scripts/legal"
"$legal" case add --label "Contractor deposit refund" --issue consumer --where TX --role none
"$legal" demand --facts facts.json --where TX --out demand-letter.md
"$legal" lint demand-letter.md --evidence facts.json
