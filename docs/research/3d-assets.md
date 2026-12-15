# 3D assets, round 2: the catalogue

Branch `agent/assets2`, 15 December 2026. Route: geometry written in code, exported as GLB (see `3d-pipeline.md`). No Meshy, no Blender, no downloads.

**24 assets, 4,308 KB in all, largest 492 KB (budget 600 KB each).** The four human figures are not in this round.

![Every asset, drawn by the game's viewer in red and white club colours](img/assets2-sheet.jpg)

## The list

Sizes are width × height × depth in metres. Slots in bold are re-coloured by the game.

| File | Family | Size | Triangles | Metres | Material slots |
|---|---|---|---|---|---|
| `trophy-league.glb` | trophies | 492 KB | 17,554 | 0.419 × 0.444 × 0.218 | metal_gold, **club_primary**, **club_secondary**, plinth_wood, plaque_metal |
| `trophy-cup.glb` | trophies | 432 KB | 19,364 | 0.361 × 0.498 × 0.196 | metal_silver, **club_primary**, **club_secondary**, plinth_wood, plaque_metal |
| `trophy-super.glb` | trophies | 228 KB | 8,740 | 0.3 × 0.334 × 0.111 | metal_silver, metal_gold, **club_primary**, **club_secondary**, plinth_wood, plaque_metal |
| `trophy-continental.glb` | trophies | 335 KB | 15,676 | 0.229 × 0.398 × 0.228 | metal_gold, **club_primary**, **club_secondary**, plinth_stone |
| `football.glb` | office | 117 KB | 4,500 | 0.22 × 0.22 × 0.22 | ball_white, **club_primary** |
| `desk-lamp.glb` | office | 104 KB | 4,436 | 0.368 × 0.51 × 0.176 | lamp_metal, lamp_arm, **club_primary**, lamp_inner, lamp_bulb |
| `tactics-board.glb` | office | 151 KB | 4,378 | 0.9 × 1.366 × 0.59 | board_pitch, board_lines, board_frame, **club_primary**, **club_secondary**, rubber |
| `laptop.glb` | office | 217 KB | 7,878 | 0.325 × 0.228 × 0.291 | laptop_shell, laptop_keys, laptop_pad, screen, screen_blocks, **club_primary** |
| `phone.glb` | office | 46 KB | 1,722 | 0.09 × 0.152 × 0.107 | **club_primary**, phone_glass, screen, screen_blocks, stand |
| `coffee-mug.glb` | office | 118 KB | 5,952 | 0.155 × 0.101 × 0.152 | **club_primary**, **club_secondary**, coffee |
| `filing-cabinet.glb` | office | 125 KB | 4,682 | 0.46 × 1.05 × 0.808 | cabinet_body, cabinet_front, cabinet_handle, **club_secondary**, **club_primary**, paper_tabs, rubber |
| `cones.glb` | training | 139 KB | 7,292 | 0.598 × 0.379 × 0.625 | **club_primary**, **club_secondary** |
| `mannequin.glb` | training | 173 KB | 9,124 | 0.639 × 1.841 × 0.639 | **club_primary**, **club_secondary**, rubber, steel |
| `poles.glb` | training | 161 KB | 5,952 | 1.076 × 1.714 × 0.416 | **club_primary**, **club_secondary**, rubber, spring_steel |
| `mini-goal.glb` | training | 59 KB | 1,060 | 1.622 × 1.046 × 0.746 | **club_primary**, net, rubber |
| `ball-bag.glb` | training | 321 KB | 14,832 | 0.909 × 0.715 × 0.647 | **club_primary**, **club_secondary**, bag_lining, ball_white, ball_dark |
| `bibs.glb` | training | 105 KB | 5,056 | 0.481 × 0.842 × 0.23 | **club_primary**, **club_secondary**, hanger |
| `treatment-bed.glb` | medical | 90 KB | 3,124 | 1.855 × 0.969 × 0.66 | **club_primary**, **club_secondary**, steel, shelf, towel, rubber |
| `ice-bath.glb` | medical | 222 KB | 9,568 | 1.72 × 0.827 × 1.254 | **club_primary**, **club_secondary**, bath_liner, ice, steel, step, water |
| `goal.glb` | stadium | 98 KB | 896 | 7.56 × 2.56 × 2.086 | goal_frame, goal_stays, net |
| `corner-flag.glb` | stadium | 36 KB | 1,500 | 0.517 × 1.513 × 0.169 | **club_primary**, **club_secondary**, pole, rubber |
| `dugout.glb` | stadium | 196 KB | 8,056 | 5.3 × 2.146 × 1.9 | **club_primary**, **club_secondary**, dugout_frame, concrete, perspex |
| `adboard-frame.glb` | stadium | 64 KB | 1,970 | 6 × 0.98 × 0.8 | board_face, **club_primary**, board_frame, rubber |
| `floodlight-head.glb` | stadium | 278 KB | 12,720 | 2.62 × 2.124 × 1.151 | flood_frame, flood_can, flood_lens |

All files are in `art/3d/`; `art/3d/manifest.json` holds the same table for code.

Notes on the slots:
- `club_primary` and `club_secondary` are tinted at run time. The goal and the floodlight head have none: a goal is white and a lamp is a lamp.
- The three older trophies carry one 512 px atlas (walnut and brass, still the procedural placeholder). The continental cup and all 20 props have no texture: flat-colour slots only, which is why they are 36–335 KB.
- Nets (`net` on the goal and the mini goal) are thin lines, not triangles.
- `adboard-frame.glb` → `board_face` has 0..1 UVs (u left to right, v top to bottom) and no picture: the game lays its sponsor canvas on it.
- Screens and lamps (`screen`, `screen_blocks`, `lamp_bulb`, `flood_lens`) are emissive.
- Every design is ours. Nothing carries a word, a crest or a logo, and no trophy copies a real one.

## Rebuild

```
python3 tools/asset3d/build_all.py            # all 24, plus art/3d/manifest.json; fails if any file is over 600 KB
python3 tools/asset3d/contact_sheet.py        # beauty render of everything to /tmp/assets2.png, through the game's viewer
python3 tests/asset3d_test.py                 # 50 checks, port 8984
```

| Script | Builds |
|---|---|
| `build_trophy.py` | `trophy-league` (round 1, unchanged byte for byte) |
| `build_cups.py` | `trophy-cup`, `trophy-super`, `trophy-continental` |
| `build_office.py` | `football`, `desk-lamp`, `tactics-board`, `laptop`, `phone`, `coffee-mug`, `filing-cabinet` |
| `build_training.py` | `cones`, `mannequin`, `poles`, `mini-goal`, `ball-bag`, `bibs`, `treatment-bed`, `ice-bath` |
| `build_stadium_props.py` | `goal`, `corner-flag`, `dugout`, `adboard-frame`, `floodlight-head` |

New helpers in `glb.py`: `rbox` (rounded box), `cyl`, `rod` (cylinder between two points), `ball`, `pipe` (smoothed tube with closed ends), `tube_any`, `grid` (any surface from a function), `net` and `lines` (thin-line nets), `sharp` (hard edges on a lathe), `xf` and `rot` (move, turn, scale), `mat`, `save` (one primitive per slot, with the size budget).

## Where the game uses them

| Screen | What shows | Rule |
|---|---|---|
| Office → trophy shelf | A cabinet with one turning trophy for each competition the club has won, with the count and the seasons | See "Honours" below |
| Training → whiteboard | The kit for the chosen drill, turning slowly, in club colours | `KIT` map in `index.html`, one asset per drill |
| Training, dressing room, medical → physio | The treatment bed | |
| Medical → equipment | The ice bath | |

![Trophy cabinet with a league title and a cup, desktop](img/cabinet-1470.jpg)

![Whiteboard on a phone: the drill and its kit](img/drill-390.jpg)

Drill → kit: Finishing and Goalkeeping → goal · Passing patterns → football · Defensive shape and Defensive drills → mannequin · Sprints → poles · Endurance run → cones · Recovery → treatment bed · Small-sided game → mini goal · Attacking moves → ball bag · Possession rondos → bibs.

Round 3 (`agent/props`) placed the rest:

| Screen | What shows |
|---|---|
| Office → desk | Laptop, phone, mug and lamp on one walnut desk top, in one viewer (`set3d`, `DESKSET` in `index.html`) |
| Office, dressing room, tunnel → tactics board | `tactics-board.glb` under the starting eleven |
| Office → scouting files (new close-up `files`) | `filing-cabinet.glb` above the squad by line and the best player on sale |

Still not placed: the five stadium props (matches are 2D only, by Tiago's decision of round 3) and the super cup (no competition behind it).

### Honours: only what was won

`honours(club)` in `index.html` reads results and nothing else:
- **League title:** the season is finished (every league match has a result) and the club is first in the top division. Same rule as the club page's "Trophies" card.
- **Cup ({CUPNAME}, "Taça Lusitana"):** the final has a result and the club won it.
- **Continental (Taça Atlântica):** the final has a score and `FMCt` names the club as winner.
- **Super cup:** the game has no super cup competition, so `trophy-super.glb` is never shown as won. When a super cup exists, add one line to `honours()` and one entry to `WON` in the `shelf` close-up.

With nothing won, the shelf shows the league trophy marked "not won yet", as before, with the leaders' ribbons.

## Plugging the stadium props into `Stadium`

I did not edit the `Stadium` module. Everything it needs is exported.

**Axes.** The stadium has the pitch centre at the origin, x along the pitch (goal lines at x = ±52.5), z across it (touchlines at z = ±34), y up, metres. The props use the same units and sit on y = 0.

| Prop | Origin | Faces | Place it |
|---|---|---|---|
| `goal.glb` | Middle of the goal line, on the ground | Mouth towards +z, net back to z = −2.0 | `position (s*52.5, 0, 0)`, `rotation.y = -s * Math.PI / 2` for s = −1, +1 |
| `corner-flag.glb` | Foot of the pole | Flag flies towards +x | `position (±52.5, 0, ±34)`; turn each a little so the flags differ |
| `dugout.glb` | Centre of its slab (5.3 m × 1.9 m), on the ground | Open towards +z | Two behind the z = −34 touchline: `position (±9, 0, -37)`, no turn (they look towards +z, the pitch); on the far side use `rotation.y = Math.PI` |
| `adboard-frame.glb` | Middle of the board, on the ground | Face towards +z, 6 m long | Chain along a touchline every 6 m; map the LED canvas onto the child named `board_face` |
| `floodlight-head.glb` | Foot of the mast stub | Lamps towards +z, 24° down | On top of each mast: `position (mx, mastH, mz)`, `rotation.y = Math.atan2(-mx, -mz)` so it looks at the centre |

**Loading.** `Stadium` imports three.js 0.170 as a module and has no GLTFLoader. Two ways:

1. **No new dependency (recommended).** `tools/asset3d/glb_min_loader.js` is a 30-line reader for exactly what our writer emits. Paste `glbToGroup` into the module. It is tested against all five props (sizes, ground level, slot names, tint, UVs):

```js
const prop = async (file, tint) => glbToGroup(T, await (await fetch("art/3d/" + file + ".glb")).arrayBuffer(), { tint });
const tint = { club_primary: o.home.a, club_secondary: o.home.b };
const goal = await prop("goal");                                   // then remove the cylinder posts and the wireframe box
for (const s of [-1, 1]) { const g = goal.clone(); g.position.set(s * 52.5, 0, 0); g.rotation.y = -s * Math.PI / 2; scene.add(g); }
const flag = await prop("corner-flag", tint);
for (const [sx, sz] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const f = flag.clone(); f.position.set(sx * 52.5, 0, sz * 34); f.rotation.y = sx * sz * 0.6; scene.add(f); }
const board = await prop("adboard-frame", tint);
board.children.find(c => c.name === "board_face").material = ledM;   // the existing LED canvas material
```

   Children are named after their slots, so `group.children.find(c => c.name === "club_primary")` gives the part to re-colour. Clones share geometry; add each to `disposeList` once. The reader was run against three.js r128 only; it uses nothing that changed by 0.170, but that has not been run here (the CDN is blocked in this workspace).

2. **GLTFLoader 0.170.** Needs an import map so the loader's `import "three"` resolves to the same copy. That is a new runtime dependency and a change to the page head, so it is the lead's call.

**Cost in the stadium scene.** Two goals 1,792 triangles and 6 draw calls; four flags 6,000 and 16; two dugouts 16,112 and 10; twelve floodlight lamps per head are heavy (12,720 triangles a head): for four masts consider one head per mast only at quality "high", or `InstancedMesh` from the head's three children.

## Viewer changes (`Model3D`)

- Painted and plastic parts take a third of the studio light (`envMapIntensity 0.34` when a material is not metal). The studio was tuned for gold and washed everything else out. Gold and silver are unchanged; the league trophy's walnut base is a little darker.
- The camera fits the model's turning circle, not its front view, so wide props are not cut off as they turn.
- `Model3D.scan(root, keep)` takes a list of viewers to keep, for panels with more than one model.
- A missing prop falls back to a plain crate drawing; trophies keep the cup drawing.
- Closing a close-up frees its viewers at once (it used to wait for the viewer's next frame).

## The Mac

Not reachable from here, and nothing was run on it. Sixteen workflows are ready in `comfy/workflows/`, listed with prompts and seeds in `manifest-atlas.json`: `atlas-01` to `08` from round 1 and `atlas-09` to `16` new (silver plate, dark stone, ball leather, nylon, vinyl, powder coat, whiteboard pitch, cone plastic). Save each result as `art/3d/tex/src/<tile>.png`. Today only tiles 01 and 02 change a file (`pack_atlas.py trophy`, then `build_all.py --atlas art/3d/tex/atlas-trophy.jpg`); a props atlas for 09–16 is the next step and is not built.

## Open points

- On the desktop whiteboard close-up the panel's white background is overridden by a later glass rule, so its blue text is hard to read. That is in the unmodified game too (not from this branch); the kit caption inherits it.

- No frame rate on a real GPU. The test browser draws in software (about 3 frames a second with a model on screen), so the numbers mean nothing. Check the cabinet with two or three trophies on a phone: each viewer is its own WebGL context.
- The super cup has no competition behind it.
- Seven office props and the super cup are not placed in a screen.
- The continental honour is tested only in the negative (not awarded without a final); the league and the cup are tested both ways.
- Nets are 1-pixel lines. They read well at viewer size; in the stadium at a distance they may shimmer, where the old wireframe box did the same.
