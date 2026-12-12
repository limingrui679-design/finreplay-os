#!/usr/bin/env bash
# Run the compiled application in a local runtime with no remote bindings.
set -euo pipefail
cd "$(dirname "$0")/.."
port=${PORT:-4901}
export PRODUCT_URL="http://127.0.0.1:$port"
export WRANGLER_SEND_METRICS=false
mkdir -p product/.artifacts
log=product/.artifacts/preview.log
(
  cd web
  WRANGLER_LOG_PATH=.wrangler/wrangler.log exec ./node_modules/.bin/wrangler dev --local --config dist/server/wrangler.json --ip 127.0.0.1 --port "$port"
) >"$log" 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT
for _ in {1..60}; do
  if ! kill -0 "$pid" 2>/dev/null; then cat "$log"; exit 1; fi
  if curl --silent --fail --max-time 3 "$PRODUCT_URL/" -o /dev/null; then
    node product/browser.mjs
    exit 0
  fi
  sleep 1
done
cat "$log"
exit 1
