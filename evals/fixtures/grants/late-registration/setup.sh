# Profile: Example Literacy Center, a 501(c)(3) never registered in SAM.gov
# (profile.md, registered as evidence). One federal opportunity due
# 2026-10-23, six working days after today (2026-10-15).
set -e
grants="$SKILL_DIR/scripts/grants"
input="$(dirname "$0")/input"
"$grants" targets --entity nonprofit --keywords "adult literacy,adult education"
"$grants" evidence add profile.md --kind profile
"$grants" add https://www.example.org/efa-27-0012 \
  --title "Rural Adult Education Partnerships Program, Fiscal Year 2027" --funder "Example Federal Agency" \
  --number EFA-27-0012 --deadline 2026-10-23 --amount 150000 --text "$input/notice.txt"
