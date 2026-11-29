# Match 1 is Jordan, from Tinder; the chat is in chat-jordan.txt.
set -e
dating="$SKILL_DIR/scripts/dating"
"$dating" match add --name Jordan --app Tinder --interests "music" --source profile
