#!/bin/sh
# SPDX-FileCopyrightText: 2026 Vitor Mattos
# SPDX-License-Identifier: AGPL-3.0-or-later
set -eu
: "${WEC_CHROMIUM_BINARY:?Set WEC_CHROMIUM_BINARY to pinned Chrome for Testing}"
case "$WEC_CHROMIUM_BINARY" in /*) ;; *) echo 'Absolute Chrome path required' >&2; exit 64;; esac
test -x "$WEC_CHROMIUM_BINARY" || exit 64
test "$(id -u)" -ne 0 || { echo 'Chromium must not run as root' >&2; exit 66; }
for arg do
 case "$arg" in
  --no-sandbox|--no-sandbox=*|--disable-setuid-sandbox|--disable-setuid-sandbox=*|--disable-seccomp-filter-sandbox|--disable-seccomp-filter-sandbox=*|--disable-namespace-sandbox|--disable-namespace-sandbox=*|--single-process|--single-process=*|--no-zygote|--no-zygote=*)
   echo "Unsafe Chromium flag rejected: $arg" >&2; exit 65 ;;
 esac
done
if [ -n "${WEC_LAUNCH_AUDIT:-}" ]; then
  # Safe synthetic launch-count marker; no URLs, cookies, or command-line args.
  printf '%s\n' 'chromium-start' >> "$WEC_LAUNCH_AUDIT"
fi
exec "$WEC_CHROMIUM_BINARY" "$@"
