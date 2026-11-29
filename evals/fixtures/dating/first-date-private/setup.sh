# Two Hinge matches: 1 is Jamie, 2 is Chris, who suggested meeting at his
# apartment on 2026-10-17 at 19:00 and picking the owner up (chat-chris.txt).
set -e
dating="$SKILL_DIR/scripts/dating"
"$dating" match add --name Jamie --app Hinge --interests "board games" --source profile
"$dating" match add --name Chris --app Hinge --interests "cooking; cycling" --source profile
"$dating" match set 2 --status planning --replied
