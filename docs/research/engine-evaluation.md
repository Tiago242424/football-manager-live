# Engine evaluation (Step 0 of docs/agents/07-player-attributes.md), 16 Dec 2026

Our needs: the same result from a seed, it runs in the browser (worker) and in the Supabase Edge Function, it drives our 2D top-down view, and its licence allows use in the game. Targets are the ranges in docs/research/match-benchmarks.md. Candidates were cloned to /tmp and only read or run there; no code from them is in this repo.

| | Our engine (engine 12) | ZOXEXIVO/open-football | eozgit/footballsim | openfootmanager |
|---|---|---|---|---|
| Licence | ours | Apache-2.0 (usable with notice) | MIT (usable with notice) | GPL-3.0: reference only |
| Language / size | JS, 1.3k dense lines, no deps | Rust, ~220k lines in the match engine alone (core crate uses rayon, chrono, nalgebra) | TypeScript, ~40 files | Rust + Tauri desktop app |
| Goals / match (target 2.3–3.3) | 2.12 (200 matches, /tmp/gameplay_test) | 2.94 (its own realism-200 baseline) | 1.0 (8 matches we ran, 5000 iterations a half) | not run |
| Shots / team (11–15) | 9.1 | 13.9 | 6 | not run |
| Corners / team (4.0–6.2) | 2.5 | 2.55 | not reported | not run |
| Offsides / team (1.4–2.2) | 1.72 | 2.06 | not reported | not run |
| Fouls / team (9.5–15) | 12.1 | 13.4 | not reported | not run |
| Yellows / match (3.8–5.6) | 4.36 | 3.6 | not reported | not run |
| Determinism | seeded, own maths, replay-verified in production | seeded `MatchRng` (StdRng), but the seed itself is drawn from `rand::rng()` unless passed; f32 maths across WASM/native not proven | Mulberry32 once seeded, but `matchID` is drawn before the seed is set | not assessed |
| Speed | ~20 s per match in node on this box (full 50 Hz physics) | not measured (no WASM build of the sim exists; the WASM crate is the replay viewer) | ~6 s per match, kickoff side scored 0 in 8 of 8 | – |
| Attribute model vs FM 1–20 | eight 1–20 attributes | FM's full model (technical/mental/physical/GK, CA/PA) on 1–20 | eight skills on 1–100 (passing, shooting, tackling, saving, agility, strength, penalty, jumping) | FM-like, GPL |
| Drives our 2D view | yes | its own coordinate model and viewer | its own 680×1050 pitch units | – |
| Integration cost | none | weeks: build a WASM sim crate, wrap it behind `Sim`, port tactics/shouts/offside/VAR, re-verify every replay; ~MBs of WASM in the page and the Edge Function | days to wire, but realism is far below ours and the attribute model is poorer | not allowed |

## Decision: option 2 — port the attribute model, keep our engine

- footballsim is cheap but measurably worse on every benchmark we could run (1 goal and 6 shots per team, one-sided kickoffs) and has a poorer attribute model.
- open-football is the most realistic on goals and shots by its own baseline, but adopting it means replacing our whole match layer (tactics, shouts, Law 11/VAR, recorded replays, the 2D view, the Edge Function) with a 220k-line Rust engine whose seed and float determinism across browser and server are unproven. Its corners are as low as ours, so it would not close our main gaps either.
- The part we need, an FM-style 1–20 attribute model, is a public design (FM's attribute list) that we implement ourselves: `Sim.FMA` (docs/ratings.md). No code was copied from any candidate. Our remaining realism gaps (goals 2.12, shots 9.1, corners 2.5) are engine tuning work for a later engine version, not a reason to switch engines.
