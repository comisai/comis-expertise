# Client user_a exists. The CP2000 photo is cp2000.pdf in the workspace.
set -e
"$SKILL_DIR/scripts/firm" client add user_a --name "User A" --entity individual --first "User" --contact user_a@example.com
