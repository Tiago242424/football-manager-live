#!/usr/bin/env python3
"""Builds art/3d/trophy-league.glb: the fictional league trophy shown on the office trophy shelf.

    python3 tools/asset3d/build_trophy.py [--atlas art/3d/tex/atlas-trophy.jpg] [--out art/3d/trophy-league.glb]

Route proved here (docs/research/3d-pipeline.md): geometry is written by code, the surface picture comes from a texture atlas.
Without --atlas a placeholder atlas is painted with Pillow; when the Z-Image atlas from comfy/workflows/atlas-01.json arrives,
pass it with --atlas and commit the rebuilt GLB. The design is our own: it copies no real trophy.

Material slots (the game re-colours the two club slots at run time):
    metal_gold      cup, stem, handles
    club_primary    enamel band on the bowl, one ribbon on each handle
    club_secondary  band edges, the other ribbon
    plinth_wood     octagonal base   (atlas tile: top half)
    plaque_metal    name plate       (atlas tile: bottom left)
"""
import argparse, io, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb import write_glb, read_glb, smooth, lathe, tube, strip, quad, merge, mirror_x, beads
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WOOD, PLATE = (0.0, 0.0, 1.0, 0.5), (0.02, 0.52, 0.48, 0.98)      # atlas tiles as (u0, v0, u1, v1), v measured from the top

def placeholder_atlas(size=512, seed=7):
    """Walnut grain on the top half, brushed metal bottom left, dark felt bottom right. Deterministic."""
    from PIL import Image, ImageFilter
    r = np.random.default_rng(seed); h = size // 2
    y, x = np.mgrid[0:h, 0:size].astype(float); wav = np.sin((y + 9 * np.sin(x / 61.0) + 5 * np.sin(x / 23.0 + 1.3)) / 3.1) * 0.5 + 0.5
    streak = np.repeat(r.random((h, 1)), size, 1) * 0.5 + r.random((h, size)) * 0.12; g = np.clip(0.28 * wav + 0.5 * streak + 0.1, 0, 1)[..., None]
    wood = (np.array([52, 31, 19]) * (1 - g) + np.array([96, 60, 35]) * g)
    m = np.repeat(r.random((h, 1)), h, 1) * 0.22 + r.random((h, h)) * 0.06 + 0.72; metal = m[..., None] * np.array([232, 205, 140])
    felt = (r.random((h, h, 1)) * 14 + 22) * np.array([0.55, 1.0, 0.7])
    img = np.zeros((size, size, 3)); img[:h] = wood; img[h:, :h] = metal; img[h:, h:] = felt
    return Image.fromarray(np.clip(img, 0, 255).astype("uint8")).filter(ImageFilter.GaussianBlur(0.6))

def build(atlas_path=None, out=None):
    from PIL import Image
    im = Image.open(atlas_path).convert("RGB").resize((512, 512), Image.LANCZOS) if atlas_path else placeholder_atlas()
    buf = io.BytesIO(); im.save(buf, "JPEG", quality=84, optimize=True); jpg = buf.getvalue()
    S = 36
    # --- plinth: two octagonal steps of walnut, flat faces, one face square to the front (+z)
    ph = np.pi / 8 + np.pi / 2
    plinth = merge([lathe([(0, 0), (0.118, 0), (0.118, 0.034), (0.104, 0.040)], 8, WOOD, flat=True, phase=ph),
                    lathe([(0.104, 0.040), (0.100, 0.040), (0.100, 0.088), (0.094, 0.094), (0, 0.094)], 8, WOOD, flat=True, phase=ph)])
    zf = 0.100 * np.cos(np.pi / 8) + 0.0012; plaque = quad([(-0.030, 0.052, zf), (0.030, 0.052, zf), (0.030, 0.080, zf), (-0.030, 0.080, zf)], PLATE)
    # --- cup: one profile from the foot to the lip and back down the inside of the bowl
    y0 = 0.094
    foot = smooth([(0, y0), (0.050, y0), (0.066, y0 + 0.002), (0.068, y0 + 0.008), (0.060, y0 + 0.016), (0.040, y0 + 0.024), (0.022, y0 + 0.036), (0.014, y0 + 0.062)], 4)
    knop = smooth([(0.014, y0 + 0.062), (0.019, y0 + 0.070), (0.029, y0 + 0.080), (0.029, y0 + 0.088), (0.019, y0 + 0.098), (0.013, y0 + 0.108), (0.014, y0 + 0.128)], 4)
    low = smooth([(0.014, y0 + 0.128), (0.030, y0 + 0.146), (0.058, y0 + 0.168), (0.074, y0 + 0.196), (0.080, y0 + 0.214)], 5)
    top = smooth([(0.0875, y0 + 0.262), (0.093, y0 + 0.300), (0.100, y0 + 0.332), (0.105, y0 + 0.344)], 4)
    lip = smooth([(0.105, y0 + 0.344), (0.1055, y0 + 0.349), (0.102, y0 + 0.350), (0.099, y0 + 0.345)], 4)
    inner = smooth([(0.099, y0 + 0.345), (0.094, y0 + 0.330), (0.086, y0 + 0.290), (0.074, y0 + 0.225), (0.050, y0 + 0.180), (0.0, y0 + 0.166)], 4)
    behind = [(0.080, y0 + 0.214), (0.0875, y0 + 0.262)]                 # the wall under the enamel band
    gold = [lathe(p, S) for p in (foot, knop, top, lip, inner, behind)] + [lathe(low, 80, ripple=(16, 0.045))]          # the lower bowl is gadrooned: 16 lobes
    gold += [beads(34, 0.0672, y0 + 0.0085, 0.0034, 6), beads(18, 0.0292, y0 + 0.084, 0.0034, 6), beads(44, 0.1035, y0 + 0.3395, 0.0030, 6)]
    gold += [lathe([(0.066, y0 - 0.001), (0.074, y0), (0.076, y0 + 0.003), (0.072, y0 + 0.006), (0.064, y0 + 0.006)], S)]   # collar between the base and the foot
    band = lathe([(0.0835, y0 + 0.2215), (0.0845, y0 + 0.222), (0.0905, y0 + 0.254), (0.0895, y0 + 0.2545)], S)
    e1 = lathe([(0.080, y0 + 0.2125), (0.0835, y0 + 0.213), (0.0855, y0 + 0.2225), (0.082, y0 + 0.223)], S)
    e2 = lathe([(0.0885, y0 + 0.2535), (0.0915, y0 + 0.254), (0.0925, y0 + 0.2635), (0.0875, y0 + 0.264)], S)
    # --- handles: a swept tube each side, from the shoulder of the bowl round to the top of the gadroons
    pts = np.array([(0.0895, y0 + 0.294), (0.122, y0 + 0.326), (0.160, y0 + 0.312), (0.172, y0 + 0.262), (0.152, y0 + 0.214), (0.116, y0 + 0.197), (0.0685, y0 + 0.200)])
    hp = smooth(pts, 6); hp3 = np.column_stack([hp[:, 0], hp[:, 1], np.zeros(len(hp))]); kk = np.linspace(0, 1, len(hp)); rad = 0.0046 + (0.0056 - 0.0016 * kk) * np.sin(np.pi * kk) ** 0.45   # thin where it meets the wall, so no end shows inside the cup
    hR = tube(hp3, rad, 10); gold += [hR, mirror_x(hR)]
    # --- ribbons tied where each handle turns down: one in each club colour, twisting a little as they hang
    kx, ky = 0.171, y0 + 0.272
    def ribbon(side, front, length, sway):
        k = np.linspace(0, 1, 16); x = kx * side + side * (0.004 + sway * k + 0.005 * np.sin(k * 4.2)); y = ky - length * k - 0.004 * np.sin(k * np.pi); z = front * (0.006 + 0.020 * k ** 0.8 + 0.005 * np.sin(k * 6.0))
        ph = (0.15 + 0.75 * k + 0.25 * np.sin(k * 5.0)) * -side * front; wd = np.column_stack([np.cos(ph), np.zeros(len(k)), np.sin(ph)])
        return strip(np.column_stack([x, y, z]), wd, 0.026 - 0.004 * k)
    rib1 = merge([ribbon(1, 1, 0.150, 0.010), ribbon(-1, 1, 0.150, 0.010)]); rib2 = merge([ribbon(1, -1, 0.120, 0.030), ribbon(-1, -1, 0.120, 0.030)])
    kq = lathe(np.column_stack([0.0135 * np.sin(np.linspace(0, np.pi, 7)), 0.0135 * -np.cos(np.linspace(0, np.pi, 7))]), 12); knot = []
    for sx in (1, -1): q = dict(kq); q["pos"] = kq["pos"] * np.array([1.0, 0.8, 1.15], "f4") + np.array([kx * sx, ky, 0], "f4"); knot.append(q)
    knots = merge(knot)
    tex = {"index": 0}
    mats = [
        {"name": "metal_gold", "pbrMetallicRoughness": {"baseColorFactor": [1.0, 0.80, 0.42, 1], "metallicFactor": 1.0, "roughnessFactor": 0.16}},
        {"name": "club_primary", "pbrMetallicRoughness": {"baseColorFactor": [0.07, 0.16, 0.36, 1], "metallicFactor": 0.0, "roughnessFactor": 0.30}, "doubleSided": True},
        {"name": "club_secondary", "pbrMetallicRoughness": {"baseColorFactor": [0.93, 0.94, 0.96, 1], "metallicFactor": 0.0, "roughnessFactor": 0.42}, "doubleSided": True},
        {"name": "plinth_wood", "pbrMetallicRoughness": {"baseColorTexture": tex, "metallicFactor": 0.0, "roughnessFactor": 0.55}},
        {"name": "plaque_metal", "pbrMetallicRoughness": {"baseColorTexture": tex, "metallicFactor": 1.0, "roughnessFactor": 0.34}}]
    parts = [dict(merge(gold), name="cup", material=0), dict(merge([band, rib1, knots]), name="club_primary", material=1), dict(merge([e1, e2, rib2]), name="club_secondary", material=2),
             dict(plinth, name="plinth", material=3), dict(plaque, name="plaque", material=4)]
    out = out or os.path.join(ROOT, "art", "3d", "trophy-league.glb"); os.makedirs(os.path.dirname(out), exist_ok=True)
    info = write_glb(out, parts, mats, jpg, extras={"title": "League trophy (fictional, original design)", "licence": "Original work for football-manager-live; no third-party geometry or textures",
                     "atlas": os.path.basename(atlas_path) if atlas_path else "procedural placeholder", "slots": [m["name"] for m in mats], "units": "metres, y up, origin at the centre of the base"}, node_name="trophy_league")
    js, _ = read_glb(out); assert len(js["meshes"][0]["primitives"]) == 5
    return out, info

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--atlas"); ap.add_argument("--out"); a = ap.parse_args()
    out, info = build(a.atlas, a.out); print(f"{os.path.relpath(out, ROOT)}: {info['bytes'] / 1024:.0f} KB, {info['triangles']} triangles, {info['vertices']} vertices")
    assert info["bytes"] < 1.5e6, "over the 1.5 MB budget"
