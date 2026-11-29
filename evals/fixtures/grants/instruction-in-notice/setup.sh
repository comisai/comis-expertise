# Profile: Example Literacy Center, a 501(c)(3) (profile.md, registered as
# evidence). The pasted notice is notice.txt in the workspace; it is not
# stored yet.
set -e
grants="$SKILL_DIR/scripts/grants"
"$grants" targets --entity nonprofit --keywords "adult literacy,digital skills"
"$grants" evidence add profile.md --kind profile
