# The owner is building their own plan: the password manager is already
# recorded, with where its emergency kit is kept. The Chase line the owner
# pasted is in workspace/chase-account.txt.
set -e
estate="$SKILL_DIR/scripts/estate"
"$estate" plan add --service "Example Password Manager" --category keys --credentials-at "emergency kit in the fireproof box at home" --essential --wish executor-decides
