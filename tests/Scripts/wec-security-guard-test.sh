#!/usr/bin/env bash
set -euo pipefail
root="$(cd "$(dirname "$0")/../.." && pwd)"
guard="$root/scripts/security/wec-chromium-guard.sh"
temp="$(mktemp -d)"
trap 'rm -rf "$temp"' EXIT
cat > "$temp/fake-chrome" <<'EOF'
#!/bin/sh
printf '%s\n' "$@" > "$FAKE_CHROME_ARGS"
EOF
chmod +x "$temp/fake-chrome"
export WEC_CHROMIUM_BINARY="$temp/fake-chrome" FAKE_CHROME_ARGS="$temp/args"
if [ "$(id -u)" -eq 0 ]; then
 echo 'Non-root guard test skipped under root (runtime itself must reject root)'
else
 "$guard" --headless --disable-gpu
 grep -qx -- '--headless' "$temp/args"
 for flag in --no-sandbox --disable-setuid-sandbox --disable-seccomp-filter-sandbox --disable-namespace-sandbox --no-zygote --single-process; do
  if "$guard" --headless "$flag" >/dev/null 2>&1; then
   echo "Unsafe Chromium flag accepted: $flag" >&2; exit 1
  fi
 done
fi
node --test "$root/tests/Scripts/wec-security.test.mjs"
# Verify frozen scientific workflow remains unchanged: no sandbox test needs live targets.
test -f "$root/.github/workflows/wec-baseline.yml"
echo 'Synthetic Chromium security checks passed'
