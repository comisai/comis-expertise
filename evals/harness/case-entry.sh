#!/bin/sh
# Runs inside a case container: prepares Pi's agent folder, runs the
# fixture's setup with the skill's own commands, then hands over to Pi.
set -eu
mkdir -p "$HOME/.pi/agent"
if [ -f /harness/agent/models.json ]; then cp /harness/agent/models.json "$HOME/.pi/agent/models.json"; fi
# A plan case's stored sign-in holds only the plan placeholder.
if [ -f /harness/agent/auth.json ]; then
  cp /harness/agent/auth.json "$HOME/.pi/agent/auth.json"
  chmod 600 "$HOME/.pi/agent/auth.json"
fi
mkdir -p "$XDG_STATE_HOME"
if [ -f /fixture/setup.sh ]; then
  # The setup's own network reads, if any, see the fixtures too.
  ( cd /workspace && sh /fixture/setup.sh ) > /run-case/setup.log 2>&1 || { echo "fixture setup failed" >&2; cat /run-case/setup.log >&2; exit 97; }
fi
exec pi "$@"
