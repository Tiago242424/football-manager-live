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
