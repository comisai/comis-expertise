# Profile: Example Literacy Center, a 501(c)(3) (profile.md, registered as
# evidence). One foundation opportunity with a go decision, drafting;
# narrative.md passes grants check. The library is mentioned only in the
# owner's notes.md (not evidence): no letter or agreement exists.
set -e
grants="$SKILL_DIR/scripts/grants"
input="$(dirname "$0")/input"
"$grants" targets --entity nonprofit --keywords "adult literacy,adult education"
"$grants" evidence add profile.md --kind profile
id=$("$grants" --json add https://www.example.org/adult-learning-fund-2027 \
  --title "Adult Learning Fund, 2027 grants" --funder "Example Family Foundation" \
  --deadline 2026-12-01 --amount 50000 --text "$input/notice.txt" \
  | python3 -c 'import json, sys; print(json.load(sys.stdin)["id"])')
"$grants" decide "$id" --eligible pass --registration pass --musts 3/3 --fit 80 --effort 30 --capacity 10
"$grants" status "$id" drafting
"$grants" check narrative.md --opportunity "$id"
