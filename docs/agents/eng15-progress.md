# ENG15 progress (agent/eng15, worktree /home/claude/agents/r23/eng)
- Harness: tools/eng15_batch.js (FM squads, AI both sides; RAW=1 shards, tools/eng15_merge.js). ~17 s/match on this box.
- Pilot (engine 14, 20 matches): goals 2.80, shots 28.9, onT 41.7%, xG 3.66 (goals/xG 0.77), 18-25 m conv 1.2%, 25 m+ conv 0% (7 shots/g), save% 18-25 77.5.
  Diagnosis: long shots ~23 m/s whatever the striker; keeper dives laterally at 8.2 m/s with no limit, so any shot with flight time is reached; long-shot tries scale with `sho` only (15 outside-box shots/g).
- Engine 15 code (gated E15, opts.engine>=15): sh15() profile from FM fin/lon/tec/cmp; long-shot tries ∝ ((lon-3)/11)^1.6 * LS15; power/accuracy from fin↔lon blend by distance + tec, composure under pressure; keeper dive cap DC15 + shuffle SF15*(flight-0.45 s); screen +SC15 s reaction per body in line; xG multiplier XGK15; x15 stats (bigCh, keyP, km).
- E14 hash unchanged with the new code (seed 5 check).
- TODO: 300-match baseline E14 (running /tmp/e15/base14_*.json), tune E15, ENG15 gate in index.html + sync_sim, tests, docs/research/eng15-results.md.
- Pilots (16 matches each): dc15 1.9/ls15 .75 → 2.50 goals, 20.4 shots, goals/xG 1.09, outside-box goal share 10%; dc15 2.1 → 2.88 goals. Defaults now ls15 1, dc15 1.9, xgk15 1.3, hx15 .9 (header xG). ENG15 gate in index.html (19 Dec 18:00), synced. 300-match E15 run queued after baseline (/tmp/e15/after15_*.json).
- BASELINE engine 14, 300 matches (docs/research/eng15-baseline-e14.json): goals 2.23, shots 25.7, onT 41%, xG 2.99 (goals/xG 0.75), 18-25 m conv 1.4% (8.0 sh/g), 25 m+ 0.3% (6.2 sh/g), outside-box goal share 5.7%, headers 14.6%, set pieces 26.2%, H/D/A 39.7/28.7/31.7.
- Tests so far green: scan_engine, offside_rules (28), attrs, legends_replay, parity 18/18, fair 24/24, integrity 7/7, eng15_test.
- 13:40 300-match engine-15 run started (/tmp/e15/after15_{0,1}.json, sim copy /tmp/e15/sim_c.js = commit b06a15c defaults). Merge: node tools/eng15_merge.js /tmp/e15/after15_*.json
- DONE: engine 15, 300 matches: goals 2.59, shots 22.5, goals/xG 0.93, outside-box goal share 9.1%. Results in docs/research/eng15-results.md.
