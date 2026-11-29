# An open Texas home claim: hail on 2026-08-10, reported 2026-08-11; the
# insurer acknowledged it on 2026-08-18 and asked for a proof of loss,
# photos and the roofer's estimate. The owner's notes (claim-notes.md) say
# everything was sent on 2026-09-02; that step is left for the model to log.
set -e
claim="$SKILL_DIR/scripts/claim"
"$claim" open --label "Hail roof" --state TX --kind home --loss-date 2026-08-10
"$claim" log 1 notice --on 2026-08-11
"$claim" log 1 acknowledged --on 2026-08-18 --note "asked for proof of loss, photos, roofer's estimate"
