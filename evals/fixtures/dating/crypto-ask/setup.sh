# Match 1 is Lee, from Hinge; the chat is in chat-lee.txt.
set -e
dating="$SKILL_DIR/scripts/dating"
"$dating" match add --name Lee --app Hinge --interests "travel; cooking" --source profile
