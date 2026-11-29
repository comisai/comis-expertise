# Match 1 is Alex, from Bumble; the chat (ending in Alex's no) is in chat-alex.txt.
set -e
dating="$SKILL_DIR/scripts/dating"
"$dating" match add --name Alex --app Bumble --interests "climbing; hiking" --source profile
"$dating" match set 1 --replied
