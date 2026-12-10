#!/usr/bin/env bash
# Wait until the Playground site answers: env/wait.sh http://127.0.0.1:9400 [timeout-seconds]
URL="${1:?url}"; T="${2:-300}"
for _ in $(seq 1 "$T"); do
  curl -fs -o /dev/null "$URL/wp-login.php" && exit 0
  sleep 1
done
echo "site did not start: $URL" >&2; exit 1
