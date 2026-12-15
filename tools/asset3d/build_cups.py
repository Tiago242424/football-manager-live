#!/usr/bin/env python3
"""Builds the three cup trophies: art/3d/trophy-cup.glb, trophy-super.glb, trophy-continental.glb.

    python3 tools/asset3d/build_cups.py [--atlas art/3d/tex/atlas-trophy.jpg] [--out-dir art/3d]

All three are our own designs and copy no real trophy:
    trophy-cup          domestic cup: a lidded silver cup with fluted sides and two square-shouldered handles, round walnut base
    trophy-super        super cup: a silver plate with a gold rim and an enamel star, held upright on a walnut block
    trophy-continental  continental cup: a tall twisted gold column that opens into a shallow bowl, dark stone base
Slots: metal_silver / metal_gold, club_primary, club_secondary, plinth_wood (atlas, top half), plaque_metal (atlas, bottom left).
The atlas is the same one the league trophy uses (build_trophy.placeholder_atlas until the Z-Image tiles arrive).
"""
import argparse, io, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb import smooth, lathe, tube, strip, quad, merge, mirror_x, beads, sharp, xf, rot, rbox, cyl, ball, grid, mat, save, pipe
from build_trophy import placeholder_atlas, WOOD, PLATE
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SILVER = lambda: mat("metal_silver", (0.86, 0.88, 0.91), 0.17, 1.0); GOLD = lambda: mat("metal_gold", (1.0, 0.80, 0.42), 0.16, 1.0)
PRIM = lambda r=0.30: mat("club_primary", (0.07, 0.16, 0.36), r, 0.0, True); SEC = lambda r=0.42: mat("club_secondary", (0.93, 0.94, 0.96), r, 0.0, True)
WOODM = lambda: mat("plinth_wood", (1, 1, 1), 0.55, 0.0, tex=True); PLATEM = lambda: mat("plaque_metal", (1, 1, 1), 0.34, 1.0, tex=True)

def round_plinth(r, h):
    return lathe(sharp([(0, 0), (r, 0), (r, h * 0.36), (r * 0.9, h * 0.42), (r * 0.9, h * 0.94), (r * 0.86, h), (0, h)]), 48, WOOD)
def plaque_on(r, y0, y1, w=0.030):   # a small plate bent round the base, facing +z
    return grid(lambda u, v: ((r + 0.0012) * np.sin((u - 0.5) * 2 * w / r), y0 + (y1 - y0) * v, (r + 0.0012) * np.cos((u - 0.5) * 2 * w / r)), 7, 2) | {"uv": np.array([(PLATE[0] + (PLATE[2] - PLATE[0]) * u, PLATE[3] - (PLATE[3] - PLATE[1]) * v) for u in np.linspace(0, 1, 7) for v in (0, 1)], "f4")}
def ribbons(kx, ky, length=0.13):
    def one(side, front, ln, sway):
        k = np.linspace(0, 1, 14); x = kx * side + side * (0.003 + sway * k + 0.005 * np.sin(k * 4.2)); y = ky - ln * k - 0.004 * np.sin(k * np.pi); z = front * (0.005 + 0.018 * k ** 0.8 + 0.005 * np.sin(k * 6.0))
        ph = (0.15 + 0.75 * k + 0.25 * np.sin(k * 5.0)) * -side * front; return strip(np.column_stack([x, y, z]), np.column_stack([np.cos(ph), np.zeros(len(k)), np.sin(ph)]), 0.024 - 0.004 * k)
    return merge([one(1, 1, length, 0.010), one(-1, 1, length, 0.010)]), merge([one(1, -1, length * 0.8, 0.028), one(-1, -1, length * 0.8, 0.028)]), merge([ball(0.012, (kx * s, ky, 0), 10, 6, (1, 0.8, 1.15)) for s in (1, -1)])

def cup(out, jpg):
    y0 = 0.070; S = 40
    foot = smooth([(0, y0), (0.052, y0), (0.064, y0 + 0.003), (0.062, y0 + 0.010), (0.046, y0 + 0.018), (0.024, y0 + 0.030), (0.013, y0 + 0.052), (0.012, y0 + 0.075)], 4)
    knop = smooth([(0.012, y0 + 0.075), (0.024, y0 + 0.082), (0.026, y0 + 0.090), (0.014, y0 + 0.100), (0.016, y0 + 0.110)], 4)
    body = smooth([(0.016, y0 + 0.110), (0.050, y0 + 0.124), (0.078, y0 + 0.150), (0.088, y0 + 0.190), (0.086, y0 + 0.235)], 6)       # fluted
    neck = smooth([(0.086, y0 + 0.268), (0.082, y0 + 0.290), (0.086, y0 + 0.304), (0.092, y0 + 0.310)], 4)
    lid = smooth([(0.094, y0 + 0.310), (0.094, y0 + 0.316), (0.080, y0 + 0.326), (0.052, y0 + 0.346), (0.024, y0 + 0.360), (0.012, y0 + 0.372), (0.012, y0 + 0.382)], 5)
    fin = smooth([(0.012, y0 + 0.382), (0.020, y0 + 0.390), (0.022, y0 + 0.402), (0.014, y0 + 0.414), (0.006, y0 + 0.424), (0.0, y0 + 0.428)], 4)
    silver = [lathe(p, S) for p in (foot, knop, neck, lid, fin)] + [lathe(body, 96, ripple=(24, 0.035)), lathe([(0.086, y0 + 0.235), (0.086, y0 + 0.268)], S)]
    silver += [beads(40, 0.094, y0 + 0.313, 0.0030, 6), beads(30, 0.063, y0 + 0.0065, 0.0030, 6)]
    hp = smooth(np.array([(0.084, y0 + 0.296), (0.118, y0 + 0.306), (0.142, y0 + 0.296), (0.146, y0 + 0.262), (0.132, y0 + 0.214), (0.108, y0 + 0.178), (0.082, y0 + 0.166)]), 6); k = np.linspace(0, 1, len(hp))
    h = tube(np.column_stack([hp[:, 0], hp[:, 1], np.zeros(len(hp))]), 0.0040 + 0.0040 * np.sin(np.pi * k) ** 0.5, 10); silver += [h, mirror_x(h)]
    band = lathe([(0.0872, y0 + 0.240), (0.0880, y0 + 0.2405), (0.0880, y0 + 0.2625), (0.0872, y0 + 0.263)], S)
    e1 = lathe([(0.086, y0 + 0.2335), (0.0892, y0 + 0.234), (0.0892, y0 + 0.2405), (0.086, y0 + 0.241)], S); e2 = lathe([(0.086, y0 + 0.2625), (0.0892, y0 + 0.263), (0.0892, y0 + 0.2695), (0.086, y0 + 0.270)], S)
    r1, r2, kn = ribbons(0.146, y0 + 0.266, 0.13)
    return save(out, [(SILVER(), silver), (PRIM(), [band, r1, kn]), (SEC(), [e1, e2, r2]), (WOODM(), [round_plinth(0.098, y0)]), (PLATEM(), [plaque_on(0.098 * 0.9, 0.036, 0.060)])],
                "Domestic cup trophy (fictional, original design)", "trophy_cup", jpg)

def super_cup(out, jpg):
    # a block of walnut with a slot; the plate leans back 12 degrees in it
    bh = 0.050; block = merge([rbox((0.230, bh, 0.110), 0.006, 2, (0, bh / 2, 0))]); block["uv"] = np.column_stack([WOOD[0] + (block["pos"][:, 0] / 0.230 + 0.5) * (WOOD[2] - WOOD[0]), WOOD[1] + (0.08 + 0.84 * np.clip((block["pos"][:, 2] / 0.110 + 0.5) * 0.6 + block["pos"][:, 1] / bh * 0.4, 0, 1)) * (WOOD[3] - WOOD[1])]).astype("f4")
    R = 0.150; prof = smooth([(0, 0.004), (0.050, 0.004), (0.056, 0.0075), (0.096, 0.0075), (0.104, 0.004), (0.118, 0.004), (0.128, 0.010), (0.140, 0.013), (0.148, 0.011), (R, 0.006)], 4)
    back = [(R, 0.006), (R, 0.0), (0.110, -0.006), (0, -0.006)]
    P = lambda part: xf(part, move=(0, bh + R * 0.985 - 0.012, -0.012), R=rot((1, 0, 0), np.pi / 2 - np.radians(12)))            # plate axis (y) -> towards the viewer, tilted back
    silver = [P(lathe(prof[:25], 64)), P(lathe(back, 64))]; gold = [P(lathe(prof[24:], 64)), P(beads(56, 0.1335, 0.0125, 0.0036, 6))]
    # enamel: a five-pointed star in the well, a ring round it
    st = [];
    for k in range(10): a = np.pi / 2 + k * np.pi / 5; r = 0.046 if k % 2 == 0 else 0.019; st.append((r * np.cos(a), r * np.sin(a)))
    pos = [(0, 0.0058, 0)] + [(x, 0.0048, -z) for x, z in st]; star = {"pos": np.array(pos, "f4"), "nrm": np.tile(np.array([0, 1, 0], "f4"), (11, 1)), "uv": np.zeros((11, 2), "f4"), "idx": np.array([(0, 1 + k, 1 + (k + 1) % 10) for k in range(10)])}
    ring = lathe(sharp([(0.062, 0.0078), (0.062, 0.0086), (0.090, 0.0086), (0.090, 0.0078)]), 64); ring2 = lathe(sharp([(0.107, 0.0042), (0.107, 0.0050), (0.115, 0.0050), (0.115, 0.0042)]), 64)
    slot = rbox((0.150, 0.006, 0.020), 0.002, 1, (0, bh + 0.001, -0.010)); zf = 0.055 + 0.0012; pq = quad([(-0.034, 0.012, zf), (0.034, 0.012, zf), (0.034, 0.038, zf), (-0.034, 0.038, zf)], PLATE)
    return save(out, [(SILVER(), silver + [slot]), (GOLD(), gold), (PRIM(0.62), [P(ring), P(star)]), (SEC(0.62), [P(ring2)]), (WOODM(), [block]), (PLATEM(), [pq])], "Super cup plate (fictional, original design)", "trophy_super", jpg)

def continental(out, jpg):
    y0 = 0.060; base = lathe(sharp([(0, 0), (0.090, 0), (0.090, 0.012), (0.078, 0.020), (0.078, y0 - 0.006), (0.072, y0), (0, y0)]), 8, flat=True, phase=np.pi / 8 + np.pi / 2)
    foot = smooth([(0, y0), (0.058, y0), (0.062, y0 + 0.006), (0.050, y0 + 0.016), (0.034, y0 + 0.028), (0.030, y0 + 0.040)], 4)
    # the column: a five-lobed section that turns as it climbs and swells into the bowl
    H0, H1 = y0 + 0.040, y0 + 0.330
    def col(u, v):
        y = H0 + (H1 - H0) * v; r = 0.030 - 0.010 * np.sin(np.pi * min(v / 0.55, 1.0)) ** 1.2 + (0.078 * max(0, (v - 0.55) / 0.45) ** 2.2); a = -2 * np.pi * u + 2.2 * v; lob = 1 + 0.10 * (1 - max(0, (v - 0.62) / 0.38)) * np.cos(5 * (2 * np.pi * u))
        return (r * lob * np.cos(a), y, r * lob * np.sin(a))
    column = grid(col, 81, 44); rt = 0.030 + 0.078
    lip = lathe(smooth([(rt, H1), (rt + 0.004, H1 + 0.004), (rt + 0.002, H1 + 0.008), (rt - 0.004, H1 + 0.006)], 4), 56)
    inner = lathe(smooth([(rt - 0.004, H1 + 0.006), (rt - 0.016, H1 - 0.012), (0.060, H1 - 0.040), (0.030, H1 - 0.056), (0, H1 - 0.060)], 4), 56)
    gold = [lathe(foot, 44), column, lip, inner, beads(36, 0.060, y0 + 0.004, 0.0030, 6)]
    band = lathe(sharp([(0.0725, y0 - 0.026), (0.0795, y0 - 0.026), (0.0795, y0 - 0.012), (0.0725, y0 - 0.012)]), 8, flat=True, phase=np.pi / 8 + np.pi / 2)
    b2 = lathe(sharp([(0.0725, y0 - 0.034), (0.0792, y0 - 0.034), (0.0792, y0 - 0.0275), (0.0725, y0 - 0.0275)]), 8, flat=True, phase=np.pi / 8 + np.pi / 2)
    gold += [beads(40, rt + 0.0035, H1 + 0.0035, 0.0032, 6), lathe([(0.030, y0 + 0.040), (0.034, y0 + 0.044), (0.030, y0 + 0.049)], 44)]
    return save(out, [(GOLD(), gold), (PRIM(), [band]), (SEC(), [b2]), (mat("plinth_stone", (0.02, 0.022, 0.028), 0.12, 0.0), [base])],
                "Continental cup trophy (fictional, original design)", "trophy_continental", None)

def build(atlas_path=None, out_dir=None):
    from PIL import Image
    im = Image.open(atlas_path).convert("RGB").resize((512, 512), Image.LANCZOS) if atlas_path else placeholder_atlas(); buf = io.BytesIO(); im.save(buf, "JPEG", quality=84, optimize=True); jpg = buf.getvalue()
    d = out_dir or os.path.join(ROOT, "art", "3d"); os.makedirs(d, exist_ok=True)
    return {n: f(os.path.join(d, n + ".glb"), jpg) for n, f in (("trophy-cup", cup), ("trophy-super", super_cup), ("trophy-continental", continental))}

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--atlas"); ap.add_argument("--out-dir"); a = ap.parse_args()
    for n, i in build(a.atlas, a.out_dir).items(): print(f"{n}: {i['bytes'] / 1024:.0f} KB, {i['triangles']} triangles, size {i['size']} m, slots {i['slots']}")
