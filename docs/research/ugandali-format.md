# Ugandali's mod: file format (WLF "wlf-mod" v1)

Mod: **Full Mod Football 2026** by **Ugandali**, version 1.4.0 (Steam Workshop item 3852224054), plus the optional
"Full Mod Football 2026 - Lower Leagues & Academies" pack. Tiago has the author's permission to use it in his friends' game.
None of the mod's data or images is in this repo. The mod shelf (js/mods.js) reads the player's own copy in a worker (js/mods-worker.js, js/mods-ug.js)
and keeps players, clubs and leagues in his IndexedDB (`fml-ugandali`). In the desktop app the folder is found in his Steam libraries
(steam/modfinder.js) and pictures stay where they are, read one by one through `/__mod/`; in a browser he drops the folder or its zip and pictures are copied. Schemas below were read by sampling with `jq`; counts are from the 1.4.0 sample.

## Folder layout
| Path | What |
|---|---|
| `wlf-mod.json` | Manifest: `format: "wlf-mod"`, `version: 1`, `id`, `name`, `modVersion`, `game`, `kinds[]`, `author`, `description` (multi-line). Credits come from here verbatim. |
| `world.json` | `format: "wlf-world-edits"`, `version: 7`. Edits on top of the base game world (see below). |
| `data/*.json` | Squads, ratings, money, identities, history (see below). |
| `faces/p_<8 hex>.(webp\|jpg)` | Player portrait, keyed by player id. ~70,391 in the full pack. |
| `logos/c_<8 hex>.webp` | Club crest, keyed by club id (5,805). `nt_<FIFA>.webp` national teams, `brand-mod-*` sponsors. |
| league logos | `kinds` lists `league-logos`; files named by league id (`nat_eng`...). The importer takes any image whose stem is a known league id. |
| `names/<FIFA>.json` | `{first:[], last:[]}` name pools per country (for generated players). Not imported. |
| `brands/<FIFA>.json`, `press/<FIFA>.json`, `rules/studio.json`, `text/<lang>.json` | Sponsors, press outlets, TV channels, UI strings. Not imported. |

## world.json
- `clubs`: `{ c_id: { name, shortName?, stadiumName?, stadiumCapacity?, city?, primaryColor?, secondaryColor?, nickname?, reputation?, rivals?, coach?: {name, country, born} } }` (4,597).
- `leagues`: `{ nat_<fifa>[_<tier>]: { name, foreign? } }` (298). Tier 1 has no suffix (`nat_eng` = Premier League, `nat_eng_2` = EFL Championship).
- `players`: `{ p_id: { name, firstName, lastName, age?, nationality?, position?, role?, altRoles?, rating?, potential?, ceiling?, level?, abilities?, components?, heightCm?, loanFrom? } }` (107,963). Mostly real-name overrides of base players; some carry ratings.
- `squads`: `{ add: [player + club + wage], move: [{player, to}], remove: [p_id] }`.
- `structure`: `{ addCups: [...], addReferees: [...] }`; `cups`: 111 cup definitions. Not imported.

## data/
| File | Shape |
|---|---|
| `squads.json` | `{ c_id: [ { id, name, firstName, lastName, nationality (FIFA), age, position (GK/DF/MF/FW), side, role (GK, DC, DL, DR, WB, DM, MC, ML, MR, AMC, AML, AMR, ST, ...), altRoles?, contractYears, foot, weakFoot, heightCm, teamId, number, level, levelPlace, tags?, rating?, potential?, isLoan?, loanFromTeamId? } ] }` (2,706 clubs, 69,729 players). Names here are the base game's; `world.json.players` renames them. |
| `abilityProfiles.json` | `{ version, source, complete, rosterHash, players: { p_id: { rating (1-99), potential, potentialRange?, weakFoot, abilityProfile: { version: 2, values: {pace, accel, stamina, strength, aerial, passing, vision, crossing, dribbling, technique, finishing, longShots, tackling, marking, offBall, composure, aggression, decisions, reflexes, handling, gkPositioning, kicking, freeKick, penalty}, components: {heading, jumping, firstTouch, agility, positioning, workRate, oneOnOnes, commandOfArea, goalkeeperAerial} } } } }` (108,353). Values are 1-99. |
| `values.json` | `{ version, currency: "EUR", values: { p_id: euros } }` (106,722). |
| `wages.json` | `{ version, wages: { p_id: euros per week } }` (103,099). |
| `freeAgents.json` | `[ squad player without teamId ]` (499). |
| `clubIdentity.json` | `{ v, clubs: [ { id, nickname, founded, district?, stadiumDistrict? } ] }`. |
| `clubKoreo.json` | Tifos: `{ v, signature, clubBanners, figures, rituals }`. Not imported. |
| `behaviours.json` | `{ version, players: { p_id: { shot?, takeOn?, longPass?, cross?: [bias, weight], tier } } }`. Not imported. |
| `origins.json`, `playerHistory.json`, `worldHistory.json` | Compact history tables with index lists (`c` clubs, `k` countries/cups): player career rows, league/cup winners per season (`l.nat_xxx.r = [[year, champion, 2nd, 3rd]]` as indexes into `c`), club founding `f.c_id = [founded, ?, ?, reputation tier]`. |
| `leagueChampions.json` | `{ v, countries: { FIFA: [c_id...] } }`. |
| `classicSquads.json` | Historic squads by club (same player shape). Not imported. |

## Resolving a player (importer order)
1. Start from `squads.json`; apply `world.json.squads.remove`, `.move`, `.add`.
2. Name and any field from `world.json.players[id]`.
3. Ratings: `world.json.players[id].rating/abilities` > `abilityProfiles.players[id]` > the squad entry's `rating`.
4. Value and wage from `values.json` / `wages.json`.

## Club to league
The mod does not list league members (the base game does). The importer infers them: a club's country is the country of the
leagues it has finished top 3 in (`worldHistory.l`), else the most common nationality in its squad. Within a country, clubs
(B and youth teams last) are ranked by the mean of their best 16 ratings and cut into the country's tiers (20 for ENG/ESP/ITA/BRA,
18 for most others). The per-league report on the Mods screen shows the result so a wrong cut is easy to spot.

## Ratings in the game
- FIFA-style overall: the mod's `rating` (1-99). Card six: PAC (pace, accel), SHO (finishing, longShots), PAS (passing, vision,
  crossing), DRI (dribbling, technique), DEF (tackling, marking), PHY (strength, stamina, aggression); keepers DIV/HAN/KIC/REF/SPD/POS.
- Sim.FMA 1-20 attributes: the 1-99 values go through `Sim.FMA.fromRow(get, true)` (the EA column mapping) using `from99`.
