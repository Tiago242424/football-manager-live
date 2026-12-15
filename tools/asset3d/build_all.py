#!/usr/bin/env python3
"""Rebuilds every GLB in art/3d/ and writes art/3d/manifest.json (name, title, bytes, triangles, size in metres, slots).

    python3 tools/asset3d/build_all.py [--out-dir art/3d] [--atlas art/3d/tex/atlas-trophy.jpg]

Every asset must stay under 600 KB; the build fails if one does not. Output is the same byte for byte on every run.
"""
import argparse, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_trophy, build_cups, build_office, build_training, build_stadium_props
from glb import read_glb
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); BUDGET = 600_000
FAMILY = {"trophy-league": "trophies", "trophy-cup": "trophies", "trophy-super": "trophies", "trophy-continental": "trophies", **{n: "office" for n, _ in build_office.ASSETS},
          **{n: "medical" if n in ("treatment-bed", "ice-bath") else "training" for n, _ in build_training.ASSETS}, **{n: "stadium" for n, _ in build_stadium_props.ASSETS}}
def build(out_dir=None, atlas=None):
    d = out_dir or os.path.join(ROOT, "art", "3d"); os.makedirs(d, exist_ok=True); build_trophy.build(atlas, os.path.join(d, "trophy-league.glb"))
    build_cups.build(atlas, d); build_office.build(d); build_training.build(d); build_stadium_props.build(d); man = []
    for name in FAMILY:
        p = os.path.join(d, name + ".glb"); js, _ = read_glb(p); prims = js["meshes"][0]["primitives"]; lo = [min(js["accessors"][q["attributes"]["POSITION"]]["min"][k] for q in prims) for k in range(3)]; hi = [max(js["accessors"][q["attributes"]["POSITION"]]["max"][k] for q in prims) for k in range(3)]
        man.append({"file": name + ".glb", "family": FAMILY[name], "title": js["asset"]["extras"]["title"], "bytes": os.path.getsize(p), "triangles": sum(js["accessors"][q["indices"]]["count"] // 3 for q in prims if q.get("mode", 4) == 4),
                    "size_m": [round(hi[k] - lo[k], 3) for k in range(3)], "slots": [m["name"] for m in js["materials"]]})
        assert man[-1]["bytes"] < BUDGET, f"{name} is {man[-1]['bytes']} bytes: over the 600 KB budget"
    json.dump(man, open(os.path.join(d, "manifest.json"), "w"), indent=1); return man
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out-dir"); ap.add_argument("--atlas"); a = ap.parse_args(); man = build(a.out_dir, a.atlas)
    for m in man: print(f"{m['file']:24s} {m['family']:9s} {m['bytes'] / 1024:5.0f} KB {m['triangles']:6d} tris  {m['size_m']}  {' '.join(m['slots'])}")
    print(len(man), "assets,", round(sum(m["bytes"] for m in man) / 1024), "KB in all")
