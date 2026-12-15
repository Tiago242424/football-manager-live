# 3D stadium: research notes and the numbers we copy

Sources: the Steam store text for World League Football (app 5484940), read through WebFetch. The store screenshots could not be downloaded, because the agent proxy blocks store.steampowered.com, so we could not compare screenshots side by side. The numbers below follow the lead's brief and common broadcast practice. Re-check them by eye against the WLF screenshots on the Mac.

## Observations
1. WLF's match engine is 2D ("see the entire pitch at a glance"). Its stadium sells the atmosphere, not the simulation. We keep the same split: `Sim` is unchanged, and 3D is a presentation layer.
2. Each club's ground is shaped by its capacity, stand layout and region. Our `Stadium.spec` is driven by the club index plus the ground level, which comes from Infrastructure.
3. Tifos and giant flags unfold before kick-off, flares burn and smoke drifts. We have an animated crest tifo on the home end before kick-off.
4. Weather can change mid-match, from sun to heavy rain or snow, and the pitch gets muddy. We draw rain and snow particles and tint the pitch for rain or snow.
5. Animated LED boards, with one broadcast package per league. Ours scroll fictional sponsors and flash "GOLO" on a goal.
6. The camera is either a classic camera or live broadcast cuts. We have a broadcast follow camera, a zoom on set pieces, and the Classic 2D toggle.
7. Broadcast scoreboard graphics. Ours keep the existing scoreboard, restyled as glass while 3D is on.
8. The main camera sits on the main-stand gantry, so the near stand never appears in shot. We do not build it, which saves about a quarter of the geometry.
9. The far stand has to fill the top of the frame from edge to edge, so we close the far corners and add a roof fascia.
10. Upper tiers overhang the tier below and have a dark roof underside, and vomitories break up the seat bowl.
11. The crowd is mostly the home club's colours, with the away end in the visitors' colours.
12. At night, floodlights bloom and the camera shows lens flares.

## Settings (numbers)
| Setting | Value |
|---|---|
| Camera FOV (vertical) | 35° in open play, 30° on set pieces |
| Camera tilt | 25° in open play, 29° on set pieces (inside the 22–30° range) |
| Visible width at the ball | 72 m landscape, 46 m portrait, 36 m set pieces |
| Camera distance clamp | 35–130 m; exponential lerp 1.6/s (2.2/s on set pieces) |
| Stand rake by tier | 24° / 30° / 34°, ±2° per club |
| Row depth, seat width | 0.82 m, 0.55 m |
| Capacity by ground level 1/2/3 | 9k / 24k / 46k, ×0.85–1.15 per club |
| Tiers | 1 under 14k, 2 under 32k, otherwise 3 |
| Vomitories | 3 seats wide, 4 rows deep, every 40 seats |
| Crowd | at most 20k points (Low 5k, Med 12k, High 20k); away end is the east stand, about 30% |
| Intro orbit | 8 s, skippable, skipped when reduced motion is on |
| Mast height | 38 m + 9 m per tier |

## Round 2 (broadcast polish)
| Setting | Value |
|---|---|
| Crowd | one InstancedBufferGeometry draw call; billboards 0.74 × 1.42 m cut from a 256×128 canvas atlas with 4 poses (standing, scarf held up, arms folded, arms up); channels R = shirt, G = skin, B = scarf |
| Crowd caps | Low 9k, Med 26k, High 52k; above the cap every n-th seat in a row is kept and widened, so it never speckles |
| Fill | home end 100%; other stands 82% / 95% / 100% by ground level 1/2/3; away end 70% / 88%; gaps come from smooth value noise, so empty seats are whole patches |
| Sections | colour block per 12-seat section: 68% dominant colour, 18% second colour, the rest neutral jackets; scarves 16–30% of fans |
| Stand detail | stair aisle every 13th seat column; concrete fascia 1.5 m with a club band; sponsor ring between tiers; roof rafters every 7 m plus two chords; roof-edge lamps every 3 m |
| Pylons | tapered 4-sided mast; head frame 11 × 7.2 m with 6 × 4 lamps, tilted 20° to the centre spot |
| Players | 10 instanced parts (torso, shorts, head, hair, thigh, shin, boot, upper arm, forearm, number); gait phase rate 2.2 + 1.25 × speed rad/s; hip swing up to 0.74 rad, knee up to 1.6 rad; arms up for 5 s after a goal |
| Pitch | mowing pattern per club: stripes, wide stripes, checks, diagonal, rings; goal-mouth wear from 0.05 (August) to 0.95 (May) |
| Net | grid shader, 14 cm mesh; ripple amplitude 0.9 m, decays in about 2 s |
| Camera | handheld drift ±0.35 m (off with reduced motion); replay 2.6 s after a goal, the last 6 s at 0.8× from the end line (x = ±55.6 m, 1.9 m high, 11 m off the post); bench camera for 7 s at half time |

## Round 3: upgradable stadiums from the Blender kit (agent/stadup)
- **Kit:** `tools/blender/build_stadium.py` models the modules in Blender and assembles five levels. Run it on the Mac with `blender -b -P tools/blender/build_stadium.py -- --out art/3d/stadium`; it uses only Blender's bundled Python. Output: `art/3d/stadium/level-1..5.glb` (AO baked into vertex colours), `level-N.json` (seat-row anchors, masts, screens, stand backs), `construction-2..5.glb` and `mod-*.glb`.
- **Levels:** 1 small ground with one main stand (4k) · 2 four low stands (12k) · 3 two-tier sides with corner infill (25k) · 4 bowl with partial roof (45k) · 5 three-tier bowl, full roof, two big screens (70k). Capacities for the economy are fixed numbers; the modelled seats are 3.6k / 10.8k / 18.5k / 31.6k / 50.3k.
- **Economy:** a replayed `stadium` event `{lvl}` from STAD_T (16 Dec 2026 00:00 UTC). It must name the next level, only one build can run at a time, and the bank must cover the cost. Costs are 0.4m / 1.2m / 3m / 6m and builds take 2 / 4 / 6 / 9 days. While building, 30% of the seats are shut. The base level comes from Infrastructure (0–1 → 1, 2–3 → 2, 4+ → 3). League home gate = floor(capacity × fill) × €8, with fill = 0.55 + 0.4 × reputation (max 1), halved in public worlds.
- **Textures:** `comfy/workflows/stadium-01..06.json` → `tools/blender/pack_stadium_atlas.py` → `art/3d/tex/stadium-atlas.jpg` (3 × 2 tiles). The game uses the atlas when it is present and flat colours otherwise.
