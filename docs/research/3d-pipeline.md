# 3D asset pipeline: audit and decision

Audit date: 14 December 2026. Branch `agent/asset3d`.

## Decision

- **Main route: geometry written in code at build time, exported as GLB.** A Python script per asset family in `tools/asset3d/` writes the mesh, the UVs and the named material slots. Cost €0, files of 50–500 KB, club colours changed at run time, and every asset rebuilds byte for byte.
- **Helper route: "the image model paints the code".** Z-Image on the Mac paints flat material tiles (wood, brass, fabric, grass, crowd, boards). `pack_atlas.py` joins them into one atlas per family and the build script maps the atlas onto the code-made geometry.
- **Not chosen:** Meshy as the default (paid, and its output needs clean-up to hit web budgets), and local image-to-3D in ComfyUI (see the licence and memory rows below).
- **Meshy stays an option for one thing only:** the four human figures, if the code-made low-poly player does not look good enough. That is about 434 credits, one month of Pro (about €18).

The proof asset is the league trophy: `art/3d/trophy-league.glb`, 492 KB, 17,554 triangles, 5 draw calls, shown by `Model3D.show()` in the office trophy shelf close-up.

![The league trophy in three clubs' colours](img/trophy-beauty.jpg)

![Trophy shelf close-up, desktop](img/shelf-1470.jpg)

![Trophy shelf close-up, phone](img/shelf-390.jpg)

> **Round 2 (15 December 2026):** the main route was used for 23 more assets. The catalogue, the stadium plug-in notes and the game hooks are in [`3d-assets.md`](3d-assets.md).

## Decision table

| | 1. Meshy | 2. Blender headless (`bpy`) | 3. ComfyUI image-to-3D | 4. Z-Image textures on code geometry | 5. Pure procedural three.js |
|---|---|---|---|---|---|
| **Quality** | Best for organic shapes (people, mascots). Hard-surface props come out soft and need clean-up. Not tested here: no account, nothing generated. | Highest ceiling: bevels, booleans, baking, armatures. | Untextured or vertex-coloured blobs from one image; weakest of the five. | Good for everything hard-surface. The trophy above is this route with a placeholder texture. | Same geometry as route 4 but built in the browser on every visit, with no baked textures. |
| **Cost** | Paid. API needs Pro or above. See the credit list below. | €0. | €0 in money, several GB of downloads. | €0. Z-Image is already on the Mac. | €0. |
| **Speed** | Minutes per model, plus retries. | Seconds per model once installed. | About 3.5 minutes per model for TRELLIS.2 on a 24 GB M4 Pro; no figure found for a 16 GB M4. | Trophy builds in under 2 seconds. About 9 sampler steps per tile on the Mac. | Instant to author; costs start-up time on the phone instead. |
| **Licence** | Paid plans: private, full commercial use, you own the output. Free plan: CC BY 4.0, so attribution is required. | GPL applies to Blender itself, not to what it exports. | Hunyuan3D-2: the licence excludes the EU, the UK and South Korea, so it is **not usable from Portugal**. TripoSR: MIT. TRELLIS.2 weights MIT, but two of its helper models carry non-commercial terms. | Ours. Geometry is original code; textures come from our own Z-Image runs. | Ours. |
| **File size for the web** | Unknown until one is generated. Expect a remesh step (5 credits) to reach our budget. | Under 1.5 MB is easy; we control it. | Unoptimised meshes; would need a decimation step. | Trophy 492 KB including a 512 px atlas. Props will be 50–300 KB. | 0 KB of assets, more code in `index.html`. |
| **Animation** | Auto-rig 5 credits, 3 credits per clip; clips arrive inside the GLB and play through three.js `AnimationMixer`. | Armatures and keyframes exported in the GLB. | None. Meshes are not rigged. | Rigid parts are separate nodes turned by code (the viewer spins the trophy this way). Skinned characters need route 1 or 2. | Code only. |
| **Runs where** | Their cloud. | **Not installed here.** The wheel `bpy 5.3.1` exists for our Python 3.13 on Linux x86-64 but is 428 MB, over the 300 MB limit, so it was not downloaded. The repo's `blender/stadium.py` shows it has run headless before. | Hunyuan3D-2mini wants about 5 GB and would fit alone; TRELLIS.2 peaked near 18 GB on a 24 GB machine and will not fit in 16 GB. None fits **next to** Z-Image (about 10 GB loaded). | Build script runs in this Linux workspace with numpy and Pillow only. Tiles are painted on the Mac. | The player's browser. |
| **Verdict** | Optional, humans only | Second tool for the same main route, once the 428 MB is approved | Rejected | **Helper** | Kept for the stadium (agent 1), not for hero objects |

Route 2 and the main route are the same idea with different tools. The pure-Python writer covers lathes, tubes, ribbons, prisms and bead rings. Blender is worth its 428 MB only when an asset needs bevel modifiers, booleans, texture baking or an armature.

### Is "the image model paints the code" a good idea?

Yes, as the texture half of the pipeline. It is not a way to get shapes.

What works:
- Z-Image is free, local and already matches the look of the room pictures.
- Geometry stays in code, so club colours, polygon counts and file size stay under our control.
- A tile is 30–120 KB as JPEG or WebP at 512–1024 px.

What it cannot do, and how the pipeline handles each:
- **It does not draw a clean grid.** One material per picture; `pack_atlas.py` joins them.
- **Its pictures do not repeat without a seam.** `pack_atlas.py` cross-fades each edge into the opposite one.
- **It bakes light and shadow in.** Every prompt asks for flat, even light from directly above.
- **It cannot be trusted with words or crests.** Sponsor words and numbers are drawn by canvas on top; the tiles are blank.
- **It cannot paint to a UV layout.** No unwrapped shirt templates. Shirts use a repeating fabric tile multiplied by the kit colour, with collars and panels as geometry.
- **Tinting needs neutral input.** Fabric, crowd and seat tiles are prompted light grey.
- **No normal or roughness maps.** Roughness is one number per material slot for now.

Status: the slot is proved with a procedural placeholder atlas, because the Mac is out of reach from here. The first real Z-Image tile will be the test of how good it looks.

## The recommended pipeline, step by step

"Z-Image texture → 3D model in code", from nothing to the game:

1. **Design the shape in code.** Add `tools/asset3d/build_<family>.py`. Use the helpers in `tools/asset3d/glb.py`: `lathe` (anything turned: cups, balls, cones, posts), `tube` (handles, goal frames, rails), `strip` (ribbons, nets, flags), `quad`, `beads`, `smooth`. Units are metres, y is up, the origin is the centre of the base.
2. **Name the material slots.** One glTF material per slot. `club_primary` and `club_secondary` are re-coloured by the game. Anything textured gets a UV rectangle inside the family's atlas.
3. **Build with the placeholder atlas.** `python3 tools/asset3d/build_trophy.py` writes the GLB and prints its size and triangle count. The script fails if the file is over 1.5 MB.
4. **Queue the tile workflows on the Mac.** `comfy/workflows/atlas-01.json` to `atlas-08.json`, listed in `comfy/workflows/manifest-atlas.json` with prompt, seed and target file name.
5. **Save each result** as `art/3d/tex/src/<tile>.png` (names are in the manifest).
6. **Pack the atlas.** `python3 tools/asset3d/pack_atlas.py trophy` writes `art/3d/tex/atlas-trophy.jpg`. Missing tiles keep the placeholder.
7. **Rebuild with the real atlas.** `python3 tools/asset3d/build_trophy.py --atlas art/3d/tex/atlas-trophy.jpg`.
8. **Look at it.** Run `SHOTS=/tmp python3 tests/asset3d_test.py` and open `/tmp/asset3d_shelf_1470.png` and `/tmp/asset3d_shelf_390.png`.
9. **Show it in the game.** Put `<div class="m3d" data-m3d="art/3d/<file>.glb" data-a="#hex" data-b="#hex">` in the screen's HTML and call `Model3D.scan(container)`, or call `Model3D.show(el, url, { tint })` directly.
10. **Commit** the script, the GLB, the atlas and the tile sources.

To change the workflows, edit `tools/asset3d/make_workflows.py` and run it; do not edit the JSON by hand.

## What to install on the 16 GB M4

Names and sizes only. Nothing here was downloaded, and the lead asks Tiago before any download.

**Needed for the recommended route: nothing new, if the room workflows already run.** The atlas workflows use core ComfyUI nodes only (`UNETLoader`, `CLIPLoader`, `VAELoader`, `ModelSamplingAuraFlow`, `CLIPTextEncode`, `EmptySD3LatentImage`, `KSampler`, `VAEDecode`, `SaveImage`) and these three files:

| File | Folder | Size | Status |
|---|---|---|---|
| `z_image_turbo_int8_convrot.safetensors` | `models/diffusion_models/` | 6.2 GB | Should already be there |
| `qwen_3_4b_fp4_mixed.safetensors` | `models/text_encoders/` | 3.48 GB | Should already be there |
| `ae.safetensors` | `models/vae/` | size not checked | Should already be there |

I could not read the Mac or the room workflows (there is no `comfy/` folder in the repo), so the two file names come from the public Comfy-Org repository. If the Mac's files are named differently, change the one line at the top of `make_workflows.py`.

**Optional, not recommended:**

| What | Download | Fits in 16 GB? | Why not |
|---|---|---|---|
| Hunyuan3D-2mini turbo, `model.fp16.safetensors` | 3.82 GB | Alone, yes (about 5 GB). Not beside Z-Image. | Licence excludes the EU. ComfyUI's built-in nodes also give an untextured mesh only. |
| TripoSR, `model.ckpt` | 1.68 GB, plus a custom node pack | About 6 GB on its default settings; Apple GPU support not confirmed | MIT, so legal, but the output is a rough vertex-coloured mesh. Only useful as a blockout. |
| TRELLIS.2 Mac port | Size not found | No: about 18 GB at peak | Does not fit, and no texture output on Apple GPUs yet. |

## Meshy: credits per asset and the bill for 30

Prices read on 14 December 2026. Nothing was bought and no account was made.

- Credits per request: text- or image-to-3D with the current models is 20 without texture and 30 with texture; the low-poly option adds 10; remesh 5; rigging 5; animation 3 per clip.
- Plans, billed monthly: Pro $20 for 1,000 credits, Premium $40 for 3,000 credits. The pricing page showed these as sale prices. Monthly credits reset on the 1st and do not carry over.
- API access needs Pro or above. The free plan gives 100 credits and 10 downloads a month, no API, and a CC BY 4.0 licence.
- Euro figures use the 10 December 2026 reference rate of 1.0855 dollars per euro. VAT may be added at checkout; I could not confirm it.

Credits per asset if Meshy made all 30 (textured, low-poly, one remesh to reach the web budget):

| # | Asset | Generate | Remesh | Rig | Clips | Credits |
|---|---|---|---|---|---|---|
| 1 | Outfield player | 40 | 5 | 5 | 10 × 3 | 80 |
| 2 | Goalkeeper | 40 | 5 | 5 | 4 × 3 | 62 |
| 3 | Referee | 40 | 5 | 5 | 2 × 3 | 56 |
| 4 | Manager on the touchline | 40 | 5 | 5 | 2 × 3 | 56 |
| 5 | Crowd figure | 40 | 5 | – | – | 45 |
| 6–14 | Ball, goal with net, corner flag, dugout, floodlight mast, ad board, big screen, tunnel mouth, camera gantry | 40 | 5 | – | – | 45 each, 405 |
| 15–19 | Cone, mannequin, mini goal, hurdle, ball bag | 40 | 5 | – | – | 45 each, 225 |
| 20–25 | League trophy, domestic cup, continental cup, super cup plate, golden boot, golden ball | 40 | 5 | – | – | 45 each, 270 |
| 26–30 | Desk, leather chair, tactics board, shelf unit, desk lamp | 40 | 5 | – | – | 45 each, 225 |
| | **Total, every asset right first time** | | | | | **1,424** |
| | **Total, two tries per model (my estimate of a realistic run)** | | | | | **2,774** |

What that costs:

| Plan for the 30 assets | Credits | Cheapest way to buy | Dollars | Euros |
|---|---|---|---|---|
| All 30 on Meshy, first time right | 1,424 | 1 month of Premium | $40 | €36.85 |
| All 30 on Meshy, two tries each | 2,774 | 1 month of Premium (226 credits spare) | $40 | €36.85 |
| Same, on Pro instead | 2,774 | 3 months of Pro | $60 | €55.27 |
| **Recommended: code for 26, Meshy for the 4 humans only, two tries** | 434 | 1 month of Pro | $20 | **€18.42** |
| **Recommended, no Meshy at all** | 0 | – | $0 | **€0** |

The "two tries" factor is my assumption, not a measured rate.

### Cost of the 30 on the recommended route

| Family | Count | Money | Mac time | New code |
|---|---|---|---|---|
| Trophies | 6 | €0 | Tiles 01–02 (done once, shared) | 1 done; 5 more are new profiles in the same script |
| Match props | 9 | €0 | Tiles 04, 06, 07 | `build_matchprops.py` |
| Training props | 5 | €0 | Tile 04 | `build_training.py` |
| Office hero | 5 | €0 | Tile 01 | `build_office.py` |
| Humans | 5 | €0 in code, or €18.42 with Meshy | Tile 03, tile 05 | `build_player.py`: a jointed low-poly figure with limbs as separate nodes |
| **Total** | **30** | **€0, or €18.42** | **8 tiles, one queue run** | **4 scripts** |

### If Tiago decides to pay for Meshy

1. Tiago subscribes to Pro at meshy.ai/pricing: $20, about €18.42, for one month. Cancel after the month.
2. In a terminal on a machine with Node: `npm exec --yes --package=meshy-cli@0.4.0 -- meshy auth login --device`. It prints a web address and a code; Tiago approves it in his browser. No key is pasted into chat.
3. Check the balance: `meshy balance --output-schema v1 --format json --no-update-check`.
4. Price a model without spending: `meshy make "low-poly football player, A-pose, plain grey kit" --dry-run --output-schema v1 --format json --no-update-check`.
5. Generate, rig and animate with the `meshy-3d-agent:meshy-3d-generation` skill, which is already in the session. Ask for GLB, A-pose, a low polygon target and a plain grey kit so our `club_primary` tint still works.
6. Run the result through `Model3D.show()` and check file size before committing.

## The viewer

`Model3D.show(el, url, opts)` in `index.html`:
- Loads three.js r128 (the same file the 2D stadium tab already uses) and its `GLTFLoader` only when a model is first shown.
- Lights the model with a small studio built in code. No environment image is downloaded.
- Re-colours `club_primary` and `club_secondary` from `opts.tint`.
- Turns slowly, follows a drag, and stays still under reduced motion.
- Draws only when something changed, caps the pixel ratio at 2, and frees the WebGL context when its element leaves the page.
- Falls back to a flat drawing if the library, WebGL or the file fails.

**New runtime dependency, for the lead to approve:** `https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/loaders/GLTFLoader.js`, pinned to the three.js version already in use. If the 3D stadium agent moves the game to a newer three.js module, the viewer should move with it; the two loaders must be the same version.

## Open points

- Frame rate on a real GPU is not measured. The test browser draws in software on a shared machine, where the numbers are meaningless. The asset is 17.5k triangles in 5 draw calls, which is small, but it should be checked on the Mac and on a phone.
- No Z-Image tile has been through the pipeline yet.
- Blender was not run here.

## Sources

- Meshy API credit prices: https://docs.meshy.ai/en/api/pricing
- Meshy plans and licence: https://meshy.ai/pricing and https://docs.meshy.ai/en/webapp/pricing
- Hunyuan3D-2 licence territory: https://scancode-licensedb.aboutcode.org/tencent-hunyuan-3d-2.0-cla.html
- Hunyuan3D-2 in ComfyUI: https://docs.comfy.org/tutorials/3d/hunyuan3D-2
- Hunyuan3D-2mini files: https://huggingface.co/tencent/Hunyuan3D-2mini
- TripoSR: https://github.com/VAST-AI-Research/TripoSR and https://huggingface.co/stabilityai/TripoSR
- TRELLIS.2 on Apple Silicon: https://lilting.ch/en/articles/trellis2-apple-silicon-mps-cuda-free
- Z-Image Turbo files: https://huggingface.co/Comfy-Org/z_image_turbo and https://docs.comfy.org/tutorials/image/z-image/z-image-turbo
- `bpy` wheels: https://pypi.org/project/bpy/
- Exchange rate: https://www.bancaditalia.it/compiti/operazioni-cambi/cambio/cambi_rif_20261210
