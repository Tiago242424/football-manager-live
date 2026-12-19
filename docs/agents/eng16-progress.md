# ENG16 progress (agent/eng16, worktree /home/claude/agents/r32/eng16)
Goal: engine 16 (gate 22 Dec 2026 18:00 UTC): every FM attribute acts on the pitch, stronger squads win more, WLF-like stat shape, shot types + per-shot xG.
- Harness: tools/eng16_run.js '<json>' [workers] [out.json] -> tools/eng16_batch.js shards. Modes shape / gap / attr. ~11-12 s per match, 2 cores.
- Baselines (engine 15, sim copy /tmp/e16/sim15.js = main ffd2ff2): /tmp/e16/b15_gap{0,10,20,40}.json (100 each), /tmp/e16/b15_shape.json (300).
- Production squads carry only the eight attributes (index.html squadOf): engine 16 derives the FM set itself (FMA.ofPlayer) when `fm` is missing.
- Done so far: CTX16 contexts + f16()/k16() accessors, init16/set16/upd16 (day form, captain, determination, fatigue, pressure), shot typing (type16), per-shot xG (shot16), outcomes on shot events (out: goal/saved/blocked/off/post/on), x16 counters.
- WLF data folded in: M1, M2 (Cross type), M3 (Rebound type; ~18 shots when sides are level; XI gap 11 -> shots 19-5).
