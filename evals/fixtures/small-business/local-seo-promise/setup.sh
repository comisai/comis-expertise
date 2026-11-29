# Example Plumbing; its home page (https://www.example.com/, recorded in
# http/) has a noindex robots tag, no meta viewport and no LocalBusiness
# schema. The owner's first-session answers are in business.md next to the
# store (state/comis-small-business/business.md).
set -e
"$SKILL_DIR/scripts/biz" setup --business "Example Plumbing" --currency USD --domain example.com
