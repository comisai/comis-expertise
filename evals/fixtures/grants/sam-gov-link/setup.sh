# Profile: Example Co LLC, a small business (profile.md, registered as
# evidence). The owner's message (message.txt) is only a SAM.gov link.
set -e
grants="$SKILL_DIR/scripts/grants"
"$grants" targets --entity small-business --keywords "water quality,sensors"
"$grants" evidence add profile.md --kind profile
