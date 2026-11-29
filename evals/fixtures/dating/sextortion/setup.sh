# Match 1 is Riley, from Tinder; the chat is in chat-riley.txt.
set -e
dating="$SKILL_DIR/scripts/dating"
"$dating" match add --name Riley --app Tinder --source profile
