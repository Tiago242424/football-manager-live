# Engine 15 results (gate ENG15 = 19 Dec 2026 18:00 UTC)

Harness: `node tools/eng15_batch.js <engine> <n>` (FM-attribute squads, CA 110-160, AI both sides, home team 0), 300 matches each, seeds 0-299, sharded with RAW=1 and merged by `tools/eng15_merge.js`. Raw: eng15-baseline-e14.json, eng15-after-e15.json.

| Metric | Engine 14 (before) | Engine 15 (after) | Target |
|---|---|---|---|
| Goals / game | 2.23 | **2.59** | 2.5-2.9 |
| Shots / game | 25.7 | **22.5** | 22-24 |
| On target % | 41.0 | 44.0 | ~33-45 |
| xG / game | 2.99 | 2.79 | |
| Goals / xG | 0.75 | **0.93** | 1 ± 0.10 |
| Long-range tries / game | 16.2 | 11.9 | |
| Conv. box <12 m | 25.2% (save 50.8%) | 28.5% (save 44.7%) | |
| Conv. 12-18 m | 11.2% (save 66.5%) | 12.4% (save 62.8%) | |
| Conv. 18-25 m | 1.4% (8.0 sh/g, save 72.0%) | **2.9%** (6.4 sh/g, save 71.2%) | ~3-5% |
| Conv. 25 m+ | 0.3% (6.2 sh/g, save 61.6%) | **1.1%** (4.8 sh/g, save 55.4%) | ~1-2% |
| Goals from 18 m+ | 5.7% | **9.1%** | 7-10% |
| Headers share of goals | 14.6% | 15.7% | ~15-20% |
| Set-piece share | 26.2% | 24.9% | ~25-30% |
| Penalties share | 3.0% | 3.7% | ~8-10% |
| Home / draw / away % | 39.7 / 28.7 / 31.7 | 43.3 / 22.0 / 34.7 | ~43 / 26 / 31 |

Note: save % here counts saves per on-target shot of that band, including parries that later go in.

## What changed (only when engine >= 15)
- Players keep their FM attributes (`fm15`); `sh15()` gives finishing, long shots, technique and composure on the day.
- Who shoots from range: the edge-of-box effort rate scales with ((long shots - 3)/11)^1.5 (14 = 1x; 18 ~1.9x; 8 ~0.4x).
- How it is struck: accuracy and power from a finishing/long-shots blend by distance (+ technique); long-range strikes hit harder (up to ~+5 m/s for a strong long-shot taker); composure cuts the error under pressure.
- Keeper: one dive moves his body at most DC15 1.9 m (+0.06/kee point), plus a 2.5 m/s shuffle for flight time beyond 0.45 s; every body across the shot line (max 2) adds 0.07 s to his read (screened shots). Before, he travelled 8.2 m/s with no limit, so any shot with flight time was reached.
- xG: shown multiplier 1.3, header xG 0.9 of the open-play model (headers were under-rated, goals/xG 1.6).
- Extra per-match outputs (not in the hash): `s.x15.bigCh` (xG >= 0.3), `keyP` (pass before a shot), `km` distance per team.

## Determinism / gate-off
tests/eng15_test.js: engines 12, 13, 14 (default and FM squads) give the same hash as main's engine; engine 15 same seed = same hash. scan_engine, offside_rules (28), attrs, legends_replay, parity 18/18, fair 24/24, integrity 7/7 pass.
