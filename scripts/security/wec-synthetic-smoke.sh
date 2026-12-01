#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 Vitor Mattos
# SPDX-License-Identifier: AGPL-3.0-or-later
# Disposable VM ONLY: synthetic WEC exercise, no study targets or credentials.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
test "$(id -u)" -ne 0 || { echo 'Refusing root WEC runtime' >&2; exit 1; }
test -z "${WEC_BASELINE_ENCRYPTION_KEY:-}" || { echo 'Encryption secret must not enter the browser VM' >&2; exit 1; }
test -z "${GH_TOKEN:-}" || { echo 'GitHub token must not enter the browser VM' >&2; exit 1; }
command -v website-evidence-collector >/dev/null
export WEC_NPM_ROOT="${WEC_NPM_ROOT:-$(npm root -g)/website-evidence-collector}"
test -f "$WEC_NPM_ROOT/package.json"
test -n "${WEC_CHROMIUM_BINARY:-}" || {
 WEC_CHROMIUM_BINARY="$(WEC_NPM_ROOT="$WEC_NPM_ROOT" node -e '
  const {createRequire}=require("node:module");
  const r=createRequire(process.env.WEC_NPM_ROOT + "/package.json");
  process.stdout.write(r("puppeteer").executablePath());
 ')"
}
export WEC_CHROMIUM_BINARY
export PUPPETEER_EXECUTABLE_PATH="$ROOT/scripts/security/wec-chromium-guard.sh"

# Verify sandbox before invoking WEC. fail closed on all ambiguous observations.
node "$ROOT/scripts/security/wec-verify-sandbox.mjs" > "${WEC_REPORT:?Set restricted WEC_REPORT path}"
chmod 600 "$WEC_REPORT"

SITE="$(mktemp -d)"
trap 'if [[ -n "${server_pid:-}" ]]; then kill "$server_pid" 2>/dev/null || true; fi; rm -rf "$SITE"' EXIT
chmod 700 "$SITE"
printf '%s\n' '<!doctype html><html><head><title>WEC security fixture</title></head><body>synthetic only</body></html>' > "$SITE/index.html"
python3 -m http.server 18864 --bind 127.0.0.1 --directory "$SITE" > "$SITE/server.log" 2>&1 &
server_pid=$!
sleep 1
export WEC_LAUNCH_AUDIT="$SITE/launch-count.log"
touch "$WEC_LAUNCH_AUDIT"
chmod 600 "$WEC_LAUNCH_AUDIT"
timeout 100s website-evidence-collector "http://127.0.0.1:18864/" \
 --output "$SITE/inspection" --overwrite --json --no-pdf \
 > "$SITE/wec.stdout" 2> "$SITE/wec.stderr"
jq -e 'type == "object" and has("uri_ins")' "$SITE/inspection/inspection.json" >/dev/null
launches="$(wc -l < "$WEC_LAUNCH_AUDIT")"
if (( launches < 2 )); then echo "Expected two Chromium launches, got $launches" >&2; exit 1; fi
printf 'Synthetic WEC executed with %d guarded Chromium launches\n' "$launches"
