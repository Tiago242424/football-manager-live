# Audit progress (agent/audit)
- Harness: tests/audit_test.py <run 0-4> [--mod DIR]; results /tmp/audit/run-K.json; shots/audit/*.webp
- Step 1 done: setup two managers (play + mkclub), reveal, balance capture.
- Next: probe match sim speed, then matches / youth auction / transfers / other features; then tools/audit_report.py -> docs/audit/feature-audit.md
- Done: --tm runs (transfers+matches) for runs 0,1,2,4; run 3 (Bundesliga, needs [data-o=ugall]) re-running. interim.md written.
- Next: full runs (youth auction + sweep) via `python3 tests/audit_test.py K [--mod DIR]`; node tools/audit_stats.mjs; python3 tools/audit_report.py
