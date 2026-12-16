# Master prompt 7: player attributes and depth

The model: FM-style attributes on the 1–20 scale inside the game, with a FIFA-style overall out of 100 on cards and lists. Every player's best attributes match his position and role.

## Attributes (1–20, shown with FM-style colour bands)
- **Technical:** corners, crossing, dribbling, finishing, first touch, free kicks, heading, long shots, long throws, marking, passing, penalties, tackling, technique.
- **Mental:** aggression, anticipation, bravery, composure, concentration, decisions, determination, flair, leadership, off the ball, positioning, teamwork, vision, work rate.
- **Physical:** acceleration, agility, balance, jumping reach, natural fitness, pace, stamina, strength.
- **Goalkeeping:** aerial reach, command of area, communication, eccentricity, handling, kicking, one on ones, reflexes, rushing out, punching, throwing.
- **Hidden:** consistency, important matches, injury proneness, versatility, professionalism, ambition, pressure, temperament.
- **Abilities:** current ability (CA) and potential ability (PA), 1–200 as in FM.

## Overall rating (1–100, like FIFA)
- The overall is a position-weighted formula of the 1–20 attributes. The weights are documented per position (GK, CB, FB, DM, CM, AM, W, ST) in docs/ratings.md.
- Card face stats are PAC, SHO, PAS, DRI, DEF and PHY (or the GK six). Each is a weighted mean of its attributes, scaled to 1–99.
- An attribute of 20 maps to about 99, and 10 to about 50.

## Coherent generation (the rule Tiago set)
- Each player has a position and a role, for example "Poacher", "Ball-playing defender" or "Mezzala".
- The role's key attributes are his highest. Primary role attributes are ≥ 2 points above his average, and nothing outside the role beats his best key attribute by more than 1.
- Physical profile follows age: pace peaks around 23–26, mental attributes grow until about 30.
- CA is distributed by role weights, so two 150-CA players at different positions have different shapes.
- A deterministic seed is kept per player, so every browser and the server generate the same player.

## Engine use
- The Sim reads the 1–20 attributes through the existing mapping, gated by the engine version, so past matches replay as before:
  - finishing and composure drive shot quality;
  - pace and acceleration drive speed;
  - passing, vision and decisions drive pass choice and accuracy;
  - positioning, anticipation and concentration drive defending and the offside line.
- Training raises attributes on the 1–20 scale with the existing caps. The overall is recomputed from them.

## Imports
- An FM view export keeps its 1–20 attributes as they are.
- An EA FC CSV is converted back to 1–20 by the inverse mapping, per attribute.

## Screens
- **Player profile:** FM-style attribute panel (three columns plus GK) with colour bands, a role and position map, a CA/PA star bar, and an attribute history chart after training.
- **The card** keeps the 1–100 overall and the six face stats.

## Tests
- For 2,000 generated players, check:
  - each player's top 5 attributes are all role-key attributes;
  - the overall correlates with CA (r ≥ 0.9);
  - the position spread is sensible.
- Determinism.
- Production replay is unchanged, because matches before the version keep the old mapping.

## Step 0: evaluate existing open-source FM-style engines first (Tiago, 16 Dec)
Before building anything, assess these candidates against docs/research/match-benchmarks.md (the real league stats) and our needs. Our needs: deterministic results from a seed, it runs in the browser and in the Supabase Edge Function, it drives our 2D top-down view, and its licence allows use in our game.
- **ZOXEXIVO/open-football:** Rust, Apache-2.0. It aims at an FM-like simulation engine, with player attributes on the FM model. It can be compiled to WASM.
- **eozgit/footballsim:** a TypeScript fork of footballSimulationEngine, which is a 2D physics match engine.
- **openfootmanager:** Rust minute-by-minute engine, GPL-3.0. Only adoptable if we accept GPL for the whole game, so treat it as reference only.

Deliverable: docs/research/engine-evaluation.md, a table covering realism against the benchmarks, determinism, speed, how its attribute model maps to 1–20, licence, WASM/JS fit and integration cost.

Then choose one:
1. Adopt the engine, wrapped behind our Sim API and gated by engine version.
2. Port its attribute model and decision logic into our engine, with attribution.
3. Keep ours.

Pick the option with the best measured realism per cost, and state why. Never copy GPL code into the game.
