#!/usr/bin/env bash
# Start a disposable WordPress with the plugin under test, using WordPress Playground.
#
#   env/start.sh <original|fixed> [--port 9400] [--php 8.3] [--wp latest] [--debug]
#
# original = plugin/qa-applicants-task (1.0.0 as provided), fixed = fix/qa-applicants-task (1.0.1).
# --debug turns on WP_DEBUG and WP_DEBUG_DISPLAY. Log in as admin / password.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
TARGET="${1:?usage: env/start.sh <original|fixed> [--port N] [--php X] [--wp X] [--debug]}"; shift
PORT=9400; PHP=8.3; WP=latest; DEBUG=()
while [ $# -gt 0 ]; do
  case "$1" in
    --port) PORT="$2"; shift 2 ;;
    --php) PHP="$2"; shift 2 ;;
    --wp) WP="$2"; shift 2 ;;
    --debug) DEBUG=(--define-bool WP_DEBUG true --define-bool WP_DEBUG_DISPLAY true); shift ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
done
case "$TARGET" in
  original) SRC="$ROOT/plugin/qa-applicants-task" ;;
  fixed) SRC="$ROOT/fix/qa-applicants-task" ;;
  *) echo "target must be original or fixed" >&2; exit 2 ;;
esac
exec npx -y @wp-playground/cli@3.1.64 server \
  --port="$PORT" --php="$PHP" --wp="$WP" --login "${DEBUG[@]}" \
  --mount-before-install="$SRC:/wordpress/wp-content/plugins/qa-applicants-task" \
  --blueprint="$ROOT/env/blueprint.json"
