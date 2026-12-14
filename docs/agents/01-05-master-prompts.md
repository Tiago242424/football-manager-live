# Five master prompts

Each prompt is one agent with one branch. Read `00-common.md` first.

| # | Agent | Model | Why this model |
|---|---|---|---|
| 1 | 3D stadium | Opus | Heavy WebGL engineering that has to stay deterministic |
| 2 | 3D asset pipeline audit (Meshy / Blender / ComfyUI → code) | Fable | Wide research plus judgement on tooling |
| 3 | Crest studio | Fable | Visual craft and taste |
| 4 | Immersion and motion (rooms, transitions, training impact) | Opus | Wiring across many screens |
| 5 | Mods: real-names database, generated faces, player cards | Opus | Data pipeline and correctness |

The ComfyUI models (int8 Z-Image Turbo with the fp4 Qwen3-4B encoder) run on the Mac. Agents write workflow JSONs and the lead queues them.

---

## 1. 3D stadium (Opus) — branch `agent/stadium3d`

**Goal:** a 3D stadium around our existing 2D match, at the level of World League Football's broadcast view.

**Research first** (60 minutes maximum):
- Study WLF's stadium shots: Steam trailer descriptions, store screenshots, press articles and the wiki.
- Note the camera height and angle, the shape of the stands, the roof, floodlights, LED boards, crowd tifo mosaics, weather and the time of day.
- Write `docs/research/stadium.md` with 10–15 observations and the settings you will copy as numbers: camera FOV, tilt, stand rake, and so on.

**Build:**
- Use three.js (an ES module from cdn.jsdelivr, pinned version), loaded only on the match screen.
- **Stadium generator.** `Stadium.build(spec)` takes `{capacity, tiers 1-3, roof: none|partial|full, colours: club a/b, floodlights: corner|roofline, seed}`. Every club gets a stadium deterministically from its club index and capacity (the infrastructure skill level gives a bigger ground).
- **Pitch.** Mowing stripes, lines, goals with nets.
- **Stands.** Rows made from InstancedMesh. Seats are tinted in club colours.
- **Crowd.** Instanced billboards, at most 20k instances. For big matches, a tifo mosaic made by sampling the club crest SVG onto the crowd grid.
- **Lighting.** Day, dusk and night presets. Floodlight glow uses a sprite and bloom, kept cheap.
- **Weather.** Rain and snow particles that follow the match's weather.
- **LED boards.** A canvas texture scrolling our fictional sponsors, with no real brands.
- **Camera.** A broadcast camera follows the ball: smooth lerp, 22–30° tilt, and a zoom-in on set pieces. There is also a "Classic 2D" toggle.
- **Players.** Drawn from the existing `Sim` positions each tick as simple capsules or low-poly figures in kit colours (`Kit` colours, keeper colour, `numCol`), with the ball and its shadow. Do not change `Sim`; read its state only.

**Performance:**
- 60 fps on an M-series MacBook and 30 fps on a mid-range phone.
- A quality setting (Low / Med / High) saved in localStorage inside try/catch.
- Dispose of everything when the screen is left.

**Fallback:** if WebGL fails, the 2D view stays as it is. A thrown error must never stop a match; wrap it in try/catch the same way the kit code does.

**Tests (`tests/stadium3d_test.py`):**
- the 3D canvas mounts on the match screen;
- the same seed produces the same stadium spec;
- the toggle returns to 2D;
- no page errors;
- frame-time sampling stays under 20ms per frame.

**Screenshots:** day, night and rain, at 1470px and 390px.

---

## 2. 3D asset pipeline audit (Fable) — branch `agent/asset3d`

**Goal:** decide how we make 3D assets (players, stadium props, trophies, the office 3D hero) and prove the chosen route end to end on one asset.

**Audit** and write `docs/research/3d-pipeline.md` as a decision table:
1. **Meshy:** text-to-3D and image-to-3D, rigging and animation. Cover API cost, licence for game use, GLB output and polycount. The session has a Meshy skill (`meshy-3d-agent:meshy-3d-generation`); read it.
2. **Blender (headless, Python `bpy`):** procedural models and baking. Can it run in our Linux workspace? Check with `pip install bpy` or the Blender tarball, and ask the lead before downloading over 300 MB.
3. **ComfyUI image-to-3D nodes:** Hunyuan3D-2 mini, TripoSR, TRELLIS. Will any of them run on a 16 GB M4 next to Z-Image?
4. **"Image model paints the code":** using Z-Image renders as texture atlases (kit fabric, crowd sprites, ad boards, grass) that three.js maps onto procedural geometry. This is Tiago's idea; evaluate it seriously.
5. **Pure procedural three.js.**

For each option give quality, cost, speed, licence, file size for the web, and how it is animated.

**Recommend one main route plus one helper route.**

**Proof:**
- Produce one asset with the recommended route: a fictional trophy, or a low-poly player with a kit-colour material slot.
- Export a GLB under 1.5 MB to `art/3d/`.
- Add a small viewer (`Model3D.show(el, url)`) used by the trophy shelf close-up in the office.

**Deliverables:**
- the ComfyUI workflow JSONs for texture atlases;
- the cost to produce the 30 assets we need, as a list;
- tests: the viewer mounts, the GLB loads, and there are no errors.

---

## 3. Crest studio (Fable) — branch `agent/crests`

**Goal:** crests that look like real club badges: clean, vector, on transparent backgrounds, with no AI slop. They should be editable in a crest studio that feels like a design tool.

**Research:** World League Football's crest editor (the three reference screenshots in the repo issue or chat: shape, pattern, emblem, colours, year, top text), the classic badge families (shield, roundel, heater, Iberian, Brazilian, monogram), and heraldic rules: tinctures, contrast, and keeping it to 2–3 colours.

**Build:**
- **Badge v2**, alongside the current `Badge`, which stays as the fallback:
  - Proper construction grids: inner borders at a 0.06× outline, ribbon banners, a founding year, a curved text ring for roundels, and stars over the crest.
  - Emblems as clean single-path SVGs: at least 24 (animals, towers, anchors, ships, wheels, keys, castles, waves, sun, oak, lion rampant, eagle, wolf, bull, crown, ball, crossed hammers, lighthouse, and so on), each hand-drawn in path data, not traced or emoji.
- **Output:** transparent SVG, plus a PNG/WebP export at 256 and 1024 px via canvas. Crests appear everywhere with no background box: tables, fixtures, the match scoreboard and the dressing-room overlay.
- **Crest studio screen**, inside the existing Club → Kits & crest tab:
  - a large live preview on glass;
  - left controls: shape, pattern, emblem grid, 3 colours with harmony suggestions, top text, year, ring text, stars;
  - randomise (seeded);
  - undo and redo;
  - a before/after split view.
  - Saving uses the existing `{act: "crest", ...}` soc event; add fields only if needed and validate them in `reduce()`.
- **200 clubs:** make sure the deterministic generator gives 200 visually distinct and good-looking crests. Contact-sheet them to `/tmp/crests_200.png` and review them yourself. Reject ugly colour pairs with a WCAG-style contrast check between the emblem and the field.
- **Image model use:** optional. Z-Image may only be used to make reference moodboards. It never produces the crest itself, which stays vector.

**Tests:**
- 200 crests are unique by hash;
- each one has contrast of at least 3:1;
- saving a crest replays;
- the studio opens;
- export produces a PNG.

---

## 4. Immersion and motion (Opus) — branch `agent/immersion`

**Goal:** the game feels like walking around a club, not clicking menus. Every click opens something that moves, and training visibly changes the squad.

**Research:**
- Browse 21st.dev (components), UI Motion and uimotion-style galleries, Motion One, GSAP's free plugins, and GitHub repos for page-transition and shared-element techniques (View Transitions API).
- Pick at most 8 patterns and list them in `docs/research/motion.md` with links.

**Build:**
- **Transitions.**
  - Moving between rooms is a dolly: scale and blur in, and the new room crossfades in.
  - Opening a close-up keeps the existing zoom and adds a parallax tilt that follows the mouse (at most 6px).
  - Menu tabs morph using the View Transitions API with a fallback.
- **Training impact** (the core of this brief). After a session, play a 2–3 second scene on the training photo:
  - animated drill paths drawn with SVG stroke-dashoffset over the pitch photo (reuse `drillSvg`/`DPAT`);
  - then a results card in glass listing each player's change in condition, morale and preparation, counted up;
  - then the top improver highlighted.
  - The data must come from `econ()` diffs before and after the session. Never invent numbers.
- **Feedback everywhere.**
  - Press states, hover light-sweeps on glass, and soft sounds (off by default; a toggle in settings; Web Audio, generated with no files).
  - Toasts become small glass "notes" pinned to the room.
- **Remaining rooms.** Academy, medical and tunnel use `off: 1` until their images land. Design and wire their spots and close-ups now, using CSS/SVG placeholders, so turning them on is a one-line change.
- **Reduced motion:** every animation has an instant path.

**Tests:**
- room-to-room transition ends on the right screen;
- training shows the impact card with numbers equal to the econ diff;
- reduced motion skips the animations;
- no page errors.

**Screenshots:** before and after training, plus a mid-transition frame.

---

## 5. Mods: real-names database, faces and player cards (Opus) — branch `agent/mods`

**Goal:** an optional mod, loaded from Settings → Mods, that turns the fictional world into real-named squads for the mates' league. It includes one retired legend per club, a generated face for every player, and a FIFA-style card.

**Data, with sources that are legal to use:**
- **Use** open data for facts:
  - Wikidata SPARQL (name, birth date and age, position, current club, nationality, retired or not);
  - football-data GitHub repos with open licences (openfootball/*);
  - Transfermarkt-style facts only through datasets whose licence allows reuse; check the licence and record it in `mods/SOURCES.md`.
- **Do not use** FM27 or Football Manager databases: the editor data and attribute scrapes are Sports Interactive's copyrighted data. The same goes for EA/FIFA ratings.
- **Ratings:** compute our own 1–100 ratings from open stats instead (minutes, goals, assists, caps, league strength, age curve) with a transparent formula in `mods/ratings.md`. Map them onto our attribute set (shooting, passing, tackling, heading, pace, stamina, dribbling, GK) with position templates. Leave room in the schema for a manual override file that the mates can edit by hand.
- **Legends:** one retired club legend per club, from Wikidata (retired players with the most appearances for that club). Age them to their peak for the in-game "reborn" version; the game already has reborn legends, so reuse that path.

**Faces:**
- No photos of real people. Generate stylised, non-photoreal portraits from attributes only: skin tone range, hair style and colour, beard. Do not try to make likenesses.
- Our SVG avatar is the base. Improve it with more hair, beard and skin variety and a light/shadow pass so it looks illustrated, not clip-art.
- Optional: a ComfyUI workflow for illustrated generic portraits with no names in the prompt (`comfy/workflows/faces-NN.json`).

**Cards:**
- A FIFA-style card component: gold, silver, bronze and legend tiers; the rating; the position; six key stats out of 100; the face; the club crest; a nationality flag as a simple SVG.
- Use a glass foil sheen on hover.
- Export as PNG.
- Use it in the player profile (replacing the current small card) and in the squad grid view.

**Mod system:**
- `mods/<name>/manifest.json` plus `players.json` plus `clubs.json`.
- Load it in the browser. It is validated, and the mod's id and version are stored in the league settings so every manager sees the same world.
- Bad data never breaks the game.

**Tests:**
- the mod loads and every club has 18 or more players plus 1 legend;
- ratings fall within 1–100;
- the card renders;
- the mod can be switched off cleanly.
