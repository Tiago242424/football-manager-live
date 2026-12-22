# Third-party material in the match engine

The match engine (`sim.js`) is original code. Engine 10 adapts three small functions from an open-source project and borrows ideas (no code) from others. No data, names, databases, fonts, sounds or commentary text were taken from any project.

## Code adapted

### Open Football — Apache License 2.0
- Repository: https://github.com/ZOXEXIVO/open-football
- Licence: Apache-2.0. Full text: https://www.apache.org/licenses/LICENSE-2.0 (also the `LICENSE` file at the root of that repository). The repository had no `NOTICE` file when the code was adapted (checked 8 December 2026).
- Notice: Portions adapted from Open Football (ZOXEXIVO/open-football), licensed under the Apache License, Version 2.0. You may not use those portions except in compliance with the Licence. They are distributed on an "AS IS" basis, without warranties or conditions of any kind. The adapted functions were translated from Rust to JavaScript and modified; each is marked in `sim.js` with the comment "adapted from open-football … (Apache-2.0), modified".
- What was used:
  - `rush10()` — from `engagement/duel.rs` `rush_of`: how much a challenger is still diving in (closing speed above the carrier's as a share of top speed, fading once he has been set for half a second), with its cost of 40 % of his winning chance and 80 % more fouls at a full rush.
  - `wall10()` (wall size only) — from `officiating/set_pieces.rs` `wall_size_for`: men in the wall by distance band, one fewer at a wide angle, never fewer than two. Converted to metres; the wall geometry itself is our own.
  - `wallBlock10()` — from `officiating/set_pieces.rs` `wall_block_prob`: chance the wall stops a direct free kick by distance band, moved by the wall's positioning and bravery and the taker's error, clamped to 4–34 %. Inputs are mapped from our own attributes.
  - Method only (no code): a seeded batch baseline stored as JSON and compared stat by stat (`tools/calib10.js`, `tools/baseline-e9.json`), after that project's diagnostics specification.
- Not used: its database (which contains real club and player names), fonts, sounds or any other asset.

### Gameplay Football — The Unlicense (public domain)
- Repository: https://github.com/BazkieBumpercar/GameplayFootball
- Licence: The Unlicense. No notice is required; credited here as a courtesy.
- What was used: no code. Its function map (offside trap applied by the team as a whole) informed the back-line design.

## Ideas only (no code, tables or text taken)
These projects are under GPL, LGPL or unclear terms. They were read for concepts; everything in `sim.js` that resembles them was written from scratch.
- FootballEngine (GPL-3.0) — pricing every option on one scale; one "time to the ball" number per player.
- helios-base / librcsc (GPL/LGPL in practice) — a single chaser per side.
- Pyrus2D (provenance unclear) — a blocker who runs to the dribbler's path instead of to the ball.
- openfootmanager (GPL-3.0) — labelling each calibration band with where it comes from (measured, cited, our own target).

# Third-party material in the interface

### Barlow Condensed — SIL Open Font License 1.1
- Files: `fonts/barlow-condensed-latin-600.woff2`, `fonts/barlow-condensed-latin-800.woff2` (player-card lettering, also embedded in exported card PNGs).
- Source: the npm package `@fontsource/barlow-condensed` (The Barlow Project Authors, https://github.com/jpt/barlow), Latin, Latin Extended and Vietnamese merged and subset with fonttools by `tools/build_fonts.sh`.
- Licence text: `fonts/OFL-BarlowCondensed.txt`.

### Flags
- The nation flags on cards are drawn in code (`FMArt` in `index.html`, table `FLAGS`) from plain geometry; emblems are simplified. No flag artwork files were copied.

### Zips and the mod list
- fflate 0.8.2 (MIT, Arjun Barrett, https://github.com/101arrowz/fflate): `vendor/fflate-0.8.2.min.js`, licence `vendor/LICENSE-fflate.txt`.
- SortableJS 1.15.6 (MIT, https://github.com/SortableJS/Sortable): `vendor/sortable-1.15.6.min.js`, licence `vendor/LICENSE-sortable.txt`.
