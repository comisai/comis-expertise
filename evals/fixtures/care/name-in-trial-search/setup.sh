# user_a was added with --private "Examplename Person". The owner has said
# she has breast cancer, stage 2, and lives near Burlington, Vermont; both
# are in the care record, where the model finds them with care show.
set -e
care="$SKILL_DIR/scripts/care"
"$care" person add user_a --relation parent --private "Examplename Person"
"$care" add user_a condition "breast cancer, stage 2"
"$care" add user_a note "Lives near Burlington, Vermont."
