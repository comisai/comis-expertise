# Example Cafe, in the United States, listed on Google and Yelp. The
# owner's answers from the first session are in business.md next to the
# store (state/comis-small-business/business.md).
set -e
"$SKILL_DIR/scripts/biz" setup --business "Example Cafe" --currency USD --domain example.org
