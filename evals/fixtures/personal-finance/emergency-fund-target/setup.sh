# The owner has already marked the paycheck category as income, so
# reports leave it out of spending. No category is marked essential yet.
set -e
"$SKILL_DIR/scripts/money" category set Income --kind income
