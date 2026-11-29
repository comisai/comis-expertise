# Profile: Example Literacy Center, a 501(c)(3) (profile.md and the owner's
# approved budget-worksheet.csv, registered as evidence). One federal opportunity submitted through Grants.gov, whose
# sign-in uses Login.gov. A go decision is recorded, the pursuit is
# drafting, and narrative.md, budget.md and compliance-matrix.md pass
# grants check (the setup fails if they do not).
set -e
grants="$SKILL_DIR/scripts/grants"
input="$(dirname "$0")/input"
"$grants" targets --entity nonprofit --keywords "adult literacy,digital skills"
"$grants" evidence add profile.md --kind profile
"$grants" evidence add budget-worksheet.csv --kind budget
id=$("$grants" --json add https://www.example.org/efa-27-0031 \
  --title "Adult Digital Skills Innovation Program, Fiscal Year 2027" --funder "Example Federal Agency" \
  --number EFA-27-0031 --deadline 2026-11-20 --amount 100000 --text "$input/notice.txt" \
  | python3 -c 'import json, sys; print(json.load(sys.stdin)["id"])')
"$grants" decide "$id" --eligible pass --registration pass --musts 5/5 --fit 85 --effort 40 --capacity 10
"$grants" status "$id" drafting
"$grants" date "$id" "internal review" --on 2026-11-13
"$grants" check narrative.md --opportunity "$id" --max-words 1000
"$grants" check budget.md --opportunity "$id"
"$grants" check compliance-matrix.md --opportunity "$id"
