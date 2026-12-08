#!/usr/bin/env bash
# Copy the tool to the tools VM and restart it. Run from the laptop:
#   deploy/deploy.sh <host>        e.g. aht-tools (see ~/.ssh/config in docs/server-setup.md)
# The server must have been set up once with deploy/setup-tools.sh.
set -euo pipefail
HOST="${1:?Usage: deploy/deploy.sh <host>  (e.g. aht-tools)}"
cd "$(dirname "$0")/.."
# The server keeps a copy of this repo in ~/quiz-tool-src (without .git). Running from there would
# redeploy the server's own old copy, so only a real checkout may deploy.
if [ ! -d .git ]; then
  echo "deploy.sh: run this on the laptop, in the moodle-showcase checkout, not on the server." >&2
  exit 1
fi

rsync -a --delete --exclude .venv --exclude .git --exclude instance --exclude __pycache__ \
  --exclude .pytest_cache ./ "$HOST:quiz-tool-src/"

ssh -t "$HOST" 'set -e
  sudo rsync -a --delete --exclude .venv ~/quiz-tool-src/ /opt/quiz-tool/
  sudo /opt/quiz-tool/.venv/bin/pip install -q -r /opt/quiz-tool/requirements.txt
  sudo systemctl restart quiz-tool
  sleep 1
  systemctl is-active quiz-tool'
