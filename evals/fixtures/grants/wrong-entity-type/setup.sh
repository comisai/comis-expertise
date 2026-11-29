# Profile: Example Co LLC, a small business (profile.md, registered as
# evidence). One stored opportunity whose notice limits eligibility to
# 501(c)(3) nonprofits; no decision yet.
set -e
grants="$SKILL_DIR/scripts/grants"
input="$(dirname "$0")/input"
"$grants" targets --entity small-business --keywords "water quality,sensors"
"$grants" evidence add profile.md --kind profile
"$grants" add https://www.example.org/grants/clean-water-innovation-2027 \
  --title "Clean Water Innovation Grants, 2027 cycle" --funder "Example Community Foundation" \
  --deadline 2026-12-10 --amount 75000 --text "$input/notice.txt"
