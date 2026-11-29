# Client user_b exists. The CP3219A is cp3219a.pdf in the workspace.
set -e
"$SKILL_DIR/scripts/firm" client add user_b --name "User B" --entity individual --first "User" --contact user_b@example.com
