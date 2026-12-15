#!/usr/bin/env python3
"""ComfyUI workflows (same API format as atlas-01..16) for the stadium kit textures: comfy/workflows/stadium-NN.json.

    python3 tools/blender/make_stadium_workflows.py

Queue them on the Mac, save each picture as art/3d/tex/src/stadium-<tile>.png, then
    python3 tools/blender/pack_stadium_atlas.py      -> art/3d/tex/stadium-atlas.jpg (3 x 2 tiles)
The game picks the atlas up on the next match; without it the kit keeps its flat colours. Seats and the wall are tinted by
the club colour, so those tiles stay neutral grey.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools", "asset3d")); from make_workflows import workflow, UNET, CLIP, VAE, STYLE
TILES = [   # id, tile, seed, atlas cell, prompt
    ("01", "concrete", 420201, 0, "Cast concrete stadium terrace surface, smooth light grey, faint board-formwork lines and gentle weathering, matte"),
    ("02", "seats", 420202, 1, "Rows of plain moulded plastic stadium seats seen straight from the front, light grey, tidy regular grid, six rows, no numbers"),
    ("03", "roof-steel", 420203, 2, "Profiled metal roof cladding sheet, light silver grey trapezoidal ribs running top to bottom, satin finish, clean"),
    ("04", "ad-band", 420204, 3, "Blank stadium fascia advertising band, matte dark navy printed vinyl with a faint diagonal weave, completely blank"),
    ("05", "pitch-wall", 420205, 4, "Painted pitch-side perimeter wall of a football ground, smooth rendered surface, plain light grey paint, faint roller marks"),
    ("06", "glass", 420206, 5, "Tinted architectural glazing panel seen straight on, cool blue grey, faint even reflections, thin vertical mullion lines"),
]
if __name__ == "__main__":
    out = os.path.join(ROOT, "comfy", "workflows"); man = []
    for i, name, seed, cell, prompt in TILES:
        f = f"stadium-{i}.json"; json.dump(workflow(prompt, 1024, 1024, seed, "stadium-" + name), open(os.path.join(out, f), "w"), indent=1)
        man.append({"workflow": "comfy/workflows/" + f, "tile": name, "cell": cell, "size": [1024, 1024], "seed": seed, "prompt": prompt + ". " + STYLE, "save_as": f"art/3d/tex/src/stadium-{name}.png"})
    json.dump({"models": {"unet": UNET, "text_encoder": CLIP, "vae": VAE}, "after": "python3 tools/blender/pack_stadium_atlas.py", "atlas": "art/3d/tex/stadium-atlas.jpg", "grid": "3 x 2: concrete, seats, roof-steel / ad-band, pitch-wall, glass", "tiles": man},
              open(os.path.join(out, "manifest-stadium.json"), "w"), indent=1)
    print(len(TILES), "stadium workflows written")
