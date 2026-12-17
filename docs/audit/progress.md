# Audit progress (agent/audit)
- Harness: tests/audit_test.py <run 0-4> [--mod DIR]; results /tmp/audit/run-K.json; shots/audit/*.webp
- Step 1 done: setup two managers (play + mkclub), reveal, balance capture.
- Next: probe match sim speed, then matches / youth auction / transfers / other features; then tools/audit_report.py -> docs/audit/feature-audit.md
- Done: --tm runs (transfers+matches) for runs 0,1,2,4; run 3 (Bundesliga, needs [data-o=ugall]) re-running. interim.md written.
- Next: full runs (youth auction + sweep) via `python3 tests/audit_test.py K [--mod DIR]`; node tools/audit_stats.mjs; python3 tools/audit_report.py
- Resumed after restart: tm/ys runs 0-4 done except reruns (tm4b verifies ST6 fix, ys4/ys0 with harness fixes via /tmp/audit/chain4.sh). Report: python3 tools/audit_report.py
- PAUSED for CPU (owner): ys4 partial, ys0 rerun pending (/tmp/audit/chain4.sh last line). ST6 fix verified in tm4b (scorers 14/15).
