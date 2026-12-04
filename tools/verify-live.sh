#!/usr/bin/env bash
# Run the assertion harness against the DEPLOYED page instead of the working tree.
#
#   bash tools/verify-live.sh
#   bash tools/verify-live.sh 390 844
#
# The local run grades bytes on disk; this one grades what GitHub Pages actually
# serves, so an uncommitted edit, a stray redirect or a missing asset shows up as
# a score change rather than as a surprise. It prints the sha256 of each served
# file next to the local one first, because a green score against different bytes
# than tools/verify.sh graded would be two unrelated measurements.
#
# --hide-scrollbars is load-bearing here too - see tools/verify.sh.
set -u

BASE="https://john-nelsongreat.github.io"
WIDTH="${1:-1440}"
HEIGHT="${2:-900}"

CHROME="/c/Program Files/Google/Chrome/Application/chrome.exe"
[ -x "$CHROME" ] || CHROME="/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"

TMP="$(mktemp -d)"
PROF="$(mktemp -d)"
trap 'rm -rf "$PROF" "$TMP"' EXIT

echo "=== live @ ${WIDTH}x${HEIGHT} ==="
# Hash the response body, never a shell variable: command substitution strips
# trailing newlines, which would report a digest of bytes the server did not send.
for f in index.html styles.css app.js; do
  curl -sS -o "$TMP/$f" "$BASE/$f"
  s="$(sha256sum "$TMP/$f" | cut -d' ' -f1)"
  l="$(sha256sum "$f" | cut -d' ' -f1)"
  printf "pin %-12s served=%s local=%s %s\n" "$f" "${s:0:16}" "${l:0:16}" \
    "$([ "$s" = "$l" ] && echo IDENTICAL || echo DIFFERENT)"
done

timeout 180 "$CHROME" \
  --headless=new --disable-gpu --no-sandbox --disable-extensions \
  --hide-scrollbars \
  --user-data-dir="$PROF" \
  --virtual-time-budget=30000 \
  --window-size=$((WIDTH + 120)),$((HEIGHT + 160)) \
  --dump-dom "$BASE/tests/check.html?target=../index.html&w=$WIDTH&h=$HEIGHT" 2>/dev/null \
  | grep -oE '(SCORE [0-9]+/[0-9]+|A[0-9]{2} (PASS|FAIL)[^<]*)' \
  | sort -u

echo "=== every asset the page references, as served ==="
for p in $(grep -oE '(src|href)="(assets/[^"]+|favicon\.svg)"' index.html | sed -E 's/.*="//; s/"$//' | sort -u); do
  out="$TMP/$(basename "$p")"
  code=$(curl -sS -o "$out" -w "%{http_code}" "$BASE/$p")
  printf "%-24s http=%s served=%s local=%s %s\n" "$p" "$code" "$(wc -c < "$out")" "$(wc -c < "$p")" \
    "$([ "$(sha256sum "$out" | cut -d' ' -f1)" = "$(sha256sum "$p" | cut -d' ' -f1)" ] && echo IDENTICAL || echo DIFFERENT)"
done
