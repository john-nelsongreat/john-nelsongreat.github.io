#!/usr/bin/env bash
# Run the portfolio assertion harness at one viewport and print only the verdict lines.
#
#   bash tools/verify.sh 1440 900
#   bash tools/verify.sh 390 844
#   bash tools/verify.sh 1440 900 ./_c2/index.html    # a control copy
#
# --hide-scrollbars is load-bearing, not cosmetic: a classic scrollbar takes
# 15px out of the layout, so measuring with one and screenshotting without one
# makes the verdict and the picture describe two different viewports.
set -euo pipefail

HERE="$(cd "$(dirname "$0")/.." && pwd)"
CHROME="${CHROME_BIN:-}"
if [ -z "$CHROME" ]; then
  for candidate in google-chrome chromium chromium-browser chrome; do
    CHROME="$(command -v "$candidate" 2>/dev/null || true)"
    [ -n "$CHROME" ] && break
  done
fi
if [ -z "$CHROME" ]; then
  CHROME="/c/Program Files/Google/Chrome/Application/chrome.exe"
  [ -x "$CHROME" ] || CHROME="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
fi
if [ ! -x "$CHROME" ]; then
  echo "No Chrome/Chromium executable found. Set CHROME_BIN to its full path." >&2
  exit 127
fi

WIDTH="${1:-1440}"
HEIGHT="${2:-900}"
TARGET="${3:-../index.html}"

if [[ "$HERE" =~ ^/[a-zA-Z]/ ]]; then
  WINPATH="$(printf '%s' "$HERE" | sed 's#^/\([a-z]\)/#\U\1:/#')"
  URL="file:///${WINPATH}/tests/check.html"
else
  URL="file://${HERE}/tests/check.html"
fi

PROF="$(mktemp -d)"
trap 'rm -rf "$PROF"' EXIT

echo "=== portfolio @ ${WIDTH}x${HEIGHT} ==="
# Pin every file the harness reads, so a green score can never be quoted against
# a tree that has since changed. TARGET is relative to tests/check.html, so the
# copy root is the directory that path resolves into - not a string operation on
# the target name, which pointed the first run of this script at ../styles.css.
ROOT="$(cd "$HERE/tests" && cd "$(dirname "$TARGET")" && pwd)"
echo "target=$TARGET"
for f in index.html styles.css app.js; do
  echo "pin $f $(sha256sum "$ROOT/$f" | cut -c1-16)"
done
timeout 180 "$CHROME" \
  --headless=new --disable-gpu --no-sandbox --disable-extensions \
  --hide-scrollbars \
  --allow-file-access-from-files \
  --user-data-dir="$PROF" \
  --virtual-time-budget=20000 \
  --window-size=$((WIDTH + 120)),$((HEIGHT + 160)) \
  --dump-dom "$URL?target=$TARGET&w=$WIDTH&h=$HEIGHT" 2>/dev/null \
  | grep -oE '(SCORE [0-9]+/[0-9]+|A[0-9]{2} (PASS|FAIL)[^<]*)' \
  | sort -u
