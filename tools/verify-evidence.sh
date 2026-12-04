#!/usr/bin/env bash
# Re-derive every digest README.md cites, from the files on disk.
#
# A bare hash is not evidence. Each number below is a sha256-16 taken over a named
# window of a named file, so anyone can check the published claims without trusting
# the author or re-running a browser. Run it after any commit that touches evidence/:
#
#   bash tools/verify-evidence.sh
#
# It checks three things: the graded page and harness still hash to what the logs
# say; each evidence log still contains its earlier runs byte for byte at the
# published offsets; and the number of runs on file is the number README describes.
set -u
cd "$(dirname "$0")/.." || exit 2

fail=0
rows=0

h16() { sha256sum | cut -c1-16; }

chk() { # chk <label> <want> <got>
  rows=$((rows + 1))
  if [ "$2" = "$3" ]; then
    printf 'PASS | %s | %s\n' "$1" "$3"
  else
    printf 'FAIL | %s | want %s got %s\n' "$1" "$2" "$3"
    fail=1
  fi
}

win() { # win <file> <bytes, 0 for the whole file>
  if [ "$2" -eq 0 ]; then h16 < "$1"; else head -c "$2" "$1" | h16; fi
}

count() { # count <file> <fixed string>
  grep -c -F "$2" "$1"
}

for f in evidence/verify.log evidence/live.log evidence/mutation-matrix.txt; do
  [ -r "$f" ] || { printf 'FAIL | readable evidence file | %s missing\n' "$f"; exit 3; }
done

printf '== the files the harness graded ==\n'
chk 'index.html on disk'          827c18f2f550d6af "$(win index.html 0)"
chk 'styles.css on disk'          f5563ad0dc518ddf "$(win styles.css 0)"
chk 'app.js on disk'              9dcf9635ebcb2017 "$(win app.js 0)"
chk 'tests/check.html on disk'    418265aa4a6a858b "$(win tests/check.html 0)"
chk 'tools/verify.sh on disk'     f23fce592dc71cf1 "$(win tools/verify.sh 0)"

printf '\n== evidence/verify.log: three dated three-width runs ==\n'
chk 'first run section (8443 B)'      ce82986cab0e1e8a "$(win evidence/verify.log 8443)"
chk 'through the second run (17016 B)' bc574b50a70fdcfa "$(win evidence/verify.log 17016)"
chk 'whole file (25641 B)'            a64662594bdb0138 "$(win evidence/verify.log 0)"
chk 'SCORE 20/20 rows, 3 runs x 3 widths' 9 "$(count evidence/verify.log 'SCORE 20/20')"

printf '\n== evidence/live.log: three dated runs against the deployed page ==\n'
chk 'first run section (7322 B)'       2db02b372d98a005 "$(win evidence/live.log 7322)"
chk 'through the second run (15075 B)' 885a5149c53b08f2 "$(win evidence/live.log 15075)"
chk 'whole file (22737 B)'             0a58db202ba38606 "$(win evidence/live.log 0)"
chk 'SCORE 20/20 rows, 3 runs x 2 widths' 6 "$(count evidence/live.log 'SCORE 20/20')"

printf '\n== evidence/mutation-matrix.txt: three dated runs ==\n'
chk 'first run section (3565 B)'       3d1b68432dfbde93 "$(win evidence/mutation-matrix.txt 3565)"
chk 'through the second run (7375 B)'  0d545bf0be30b380 "$(win evidence/mutation-matrix.txt 7375)"
chk 'whole file (11321 B)'             38c19d4a8a2343ee "$(win evidence/mutation-matrix.txt 0)"
chk 'killed-22-of-22 lines'            3 "$(count evidence/mutation-matrix.txt 'killed 22/22 controls')"
chk 'runs that graded the current page' 1 "$(count evidence/mutation-matrix.txt 'graded sources: index.html=827c18f2f550d6af')"

if [ "$fail" -eq 0 ]; then
  printf '\nRESULT: PASS (%d checks) — every digest README.md cites re-derives from these bytes.\n' "$rows"
else
  printf '\nRESULT: FAIL — a published number no longer matches the file on disk.\n'
fi
exit "$fail"
