#!/bin/bash
# Full suite, one pass: bash tests/run_all.sh | grep -E "passed|^FAIL"   (full_online_test.py is the shared MOCK harness, not a suite; tests/retired/ holds suites for removed features or needing production data)
cd "$(dirname "$0")/.."
for f in tests/*_test.py; do n=$(basename $f .py); [ $n = full_online_test ] || [ $n = steam_test ] && continue
  out=$(timeout 900 python3 $f 2>&1); p=$(echo "$out" | grep -c '^PASS'); f2=$(echo "$out" | grep -c '^FAIL\|Traceback')
  [ "$f2" = 0 ] && echo "$n passed $p" || { echo "FAIL $n ($p pass)"; echo "$out" | grep -E "^FAIL|Error" | head -3 | cut -c1-200; }; done
node tests/eng15_test.js
node tests/eng16_test.js
node tests/chancecam_test.js
node tests/server_boot_test.mjs   # the server economy loads this same index.html: never push when this fails
node tests/rules_test.mjs
node tests/legend_codes_test.mjs
[ -x steam/node_modules/electron/dist/electron ] && node steam/stage.mjs && xvfb-run -a python3 tests/steam_test.py
