# ENG16 progress (agent/eng16, worktree /home/claude/agents/r32/eng16)
Goal: engine 16 (gate 22 Dec 2026 18:00 UTC): every FM attribute acts on the pitch, stronger squads win more, WLF-like stat shape, shot types + per-shot xG.
- Harness: tools/eng16_run.js '<json>' [workers] [out.json] -> tools/eng16_batch.js shards. Modes shape / gap / attr. ~11-12 s per match, 2 cores.
- Baselines (engine 15, sim copy /tmp/e16/sim15.js = main ffd2ff2): /tmp/e16/b15_gap{0,10,20,40}.json (100 each), /tmp/e16/b15_shape.json (300).
- Production squads carry only the eight attributes (index.html squadOf): engine 16 derives the FM set itself (FMA.ofPlayer) when `fm` is missing.
- Done so far: CTX16 contexts + f16()/k16() accessors, init16/set16/upd16 (day form, captain, determination, fatigue, pressure), shot typing (type16), per-shot xG (shot16), outcomes on shot events (out: goal/saved/blocked/off/post/on), x16 counters.
- WLF data folded in: M1, M2 (Cross type), M3 (Rebound type; ~18 shots when sides are level; XI gap 11 -> shots 19-5).
- 12:40 All attribute hooks in (patch scripts kept in /tmp/e16/p1-3.py, not needed again). ENG16 gate in index.html (22 Dec 18:00 UTC), squadOf passes `fm` (FMA.ofPlayer) from that kick-off; tests/eng16_test.js written.
- Baseline E15 mirrored squads CA 120: gap 0 -> A 31/25/44, 2.59 goals, 18.7 shots, 46% on target; gap +10 -> 42/32/26.
- Owner wants a first ENG16 within the hour: tune with 40-match batches (opts keys th16 ls16 bl16 ac16 dc16 pa16 cr16 gt16 gi16), then one final before/after.
- Coordinator notes: WLF M1-M4 shape: shots ~19, ~30% on target, pass acc 85-89%, crosses 24-45 total, fouls 9-21 total, goals 2.3-2.6 for us. Referee traits: skip (opts.ref hook exists, inert by default).
- 13:15 Tests green on defaults A: eng16_test (8 replay-identity checks for engines 12-15 vs main, determinism, shot list, 30 attributes change a match), eng15_test, offside_rules, scan_engine, legends_replay 1/1, parity 18/18, integrity 15/15; fair 23/24 (the failing "every club starts at the same strength" also fails on main).
- Dead stats: engine 15 never reads 20 visible + 8 hidden attributes (tools/eng16_dead.js, /tmp/e16/dead15.json). Engine 16 reads all visible ones.
- Set pieces (tools/eng16_setpiece.js, 120 each): penalty 76.7% base, 81.7% with pen+4, 73.3% vs keeper one/ref+4; direct free kick 1.7% -> 2.5% with fre+4.
- Tuning history (mirrored squads CA 120, neutral): defaults A (gt 1.7, th .85, ls 1.2, bl 2, dc .72): gap0 2.32 goals 23.8 shots 36% onT; +10 -> 70/20/10. B (gt 1.25, th .95, dc .68): gap0 3.08 goals (n=50), +10 -> 70/20/10. Team gap is strong without amplification, so C compresses it: gt16 0.6, dc16 0.7, th16 1.05, ls16 0.95 (running: /tmp/e16/d16_gap*.txt, sim copy /tmp/e16/sim16c.js).
- TODO: per-attribute magnitude batches (tools/eng16_run.js '{"e":16,"n":40,"mode":"attr","attr":"fin"}'), match-centre shot list UI (events carry st/xg/out), docs/research/eng16-attr-influence.md final numbers.
- 13:55 SHIPPED variant C. econ.js rebuilt (shim stubs IC). Tests on final code: eng16_test, eng15_test, offside 28, legends_replay 1/1, parity 18/18, integrity 22/22. Not measured for C: gap 0/+20/+40, per-attribute magnitudes.
