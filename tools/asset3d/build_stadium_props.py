#!/usr/bin/env python3
"""Builds the stadium props in art/3d/: corner-flag, dugout, adboard-frame, floodlight-head, goal.

    python3 tools/asset3d/build_stadium_props.py [--out-dir art/3d]

Real sizes in metres, y up, origin on the ground. Built to be dropped into the 3D stadium (see docs/research/3d-assets.md for how):
    goal            7.32 m by 2.44 m inside the frame; the goal line is z = 0 and the net runs back to z = -2.0, so the mouth faces +z
    corner-flag     1.5 m pole at the origin; the flag flies towards +x
    dugout          5 m wide, open towards +z, eight seats
    adboard-frame   6 m by 0.9 m, face towards +z; slot `board_face` has 0..1 UVs so the game can lay a canvas texture on it
    floodlight-head a 4 by 3 lamp bank on a short mast stub, lamps aimed towards +z and 24 degrees down; mount the origin on top of a mast
"""
import argparse, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb import smooth, lathe, quad, merge, sharp, xf, rot, rbox, cyl, rod, ball, pipe, grid, mat, save, net
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PRIM = lambda r=0.45, d=False: mat("club_primary", (0.07, 0.16, 0.36), r, 0.0, d); SEC = lambda r=0.5, d=False: mat("club_secondary", (0.93, 0.94, 0.96), r, 0.0, d)
def glow(name, rgb, k=1.0): m = mat(name, (0.02, 0.02, 0.02), 0.4); m["emissiveFactor"] = [round(c * k, 4) for c in rgb]; return m

def goal(out):
    r = 0.06; x = 3.66 + r; H = 2.44 + r; D, Dt = 2.0, 0.8
    frame = [rod((s * x, 0, 0), (s * x, H, 0), r, 14) for s in (1, -1)] + [rod((-x, H, 0), (x, H, 0), r, 14)] + [ball(r, (s * x, H, 0), 14, 7) for s in (1, -1)]
    rb = 0.028; back = []
    for s in (1, -1): back += [rod((s * x, H, 0), (s * x, H - 0.05, -Dt), rb, 8), rod((s * x, H - 0.05, -Dt), (s * x, rb, -D), rb, 8), ball(rb, (s * x, H - 0.05, -Dt), 8, 5), ball(rb, (s * x, rb, -D), 8, 5), rod((s * x, rb, 0), (s * x, rb, -D), rb, 8)]
    back += [rod((-x, rb, -D), (x, rb, -D), rb, 8), rod((-x, H - 0.05, -Dt), (x, H - 0.05, -Dt), rb * 0.8, 8)]
    n = [net((-x, H, 0), (x, H, 0), (-x, H - 0.05, -Dt), (x, H - 0.05, -Dt), 30, 3), net((-x, H - 0.05, -Dt), (x, H - 0.05, -Dt), (-x, rb, -D), (x, rb, -D), 30, 11)]
    for s in (1, -1): n += [net((s * x, 0, 0), (s * x, H, 0), (s * x, rb, -D), (s * x, H - 0.05, -Dt), 10, 8)]
    return save(out, [(mat("goal_frame", (0.96, 0.96, 0.95), 0.35), frame), (mat("goal_stays", (0.70, 0.72, 0.74), 0.4, 0.6), back), (mat("net", (0.95, 0.96, 0.97), 0.9), n)], "Full-size goal frame with net, 7.32 m by 2.44 m (original model)", "goal")

def corner_flag(out):
    pole = [cyl(0.0125, 0.03, 1.50, 12), ball(0.0125, (0, 1.50, 0), 12, 5)]; base = [lathe(smooth([(0, 0), (0.075, 0), (0.082, 0.008), (0.060, 0.020), (0.022, 0.032), (0.018, 0.060), (0.0, 0.060)], 4), 20)]
    W, Hf, y1 = 0.42, 0.30, 1.485
    def cloth(v0, v1): return grid(lambda u, v: (0.012 + W * u, y1 - Hf * (v0 + (v1 - v0) * v) - 0.035 * u * u + 0.010 * np.sin(u * 7.0 + 1.0) * u, 0.055 * np.sin(u * 5.2) * (0.25 + 0.75 * u) + 0.02 * u * np.sin((v0 + (v1 - v0) * v) * 3.0)), 22, 6)
    sleeve = [cyl(0.0155, y1 - Hf, y1, 10)]
    return save(out, [(PRIM(0.7, True), [cloth(0, 0.5)]), (SEC(0.7, True), [cloth(0.5, 1.0)] + sleeve), (mat("pole", (0.96, 0.90, 0.30), 0.4), pole), (mat("rubber", (0.03, 0.03, 0.035), 0.8), base)], "Corner flag, 1.5 m, flag halved in club colours (original model)", "corner_flag")

def dugout(out):
    W, zb, zf, yt = 5.0, -0.80, 0.55, 2.10; slab = [rbox((W + 0.3, 0.08, 1.9), 0.01, 1, (0, 0.04, -0.05))]
    prof = smooth(np.array([(zb, 0.08), (zb, 1.10), (zb + 0.06, 1.62), (zb + 0.34, 1.96), (-0.10, 2.08), (zf, yt)]), 6); k = np.linspace(0, 1, len(prof)); C = lambda v: (np.interp(v, k, prof[:, 0]), np.interp(v, k, prof[:, 1]))
    ribs = [pipe([(x, yy, zz) for zz, yy in prof[::2]], 0.032, 8, 1) for x in np.linspace(-W / 2, W / 2, 5)]; rails = [rod((-W / 2, yy, zz), (W / 2, yy, zz), 0.022, 8) for zz, yy in (prof[0] + (0, 0.02), C(0.42), prof[-1])]
    shell = grid(lambda u, v: (W * (u - 0.5), C(v)[1], C(v)[0] - 0.012), 11, len(prof))
    sides = [grid(lambda u, v, x=x: (x, 0.08 + (C(v)[1] - 0.08) * u, C(v)[0] if u > 0 else C(v)[0]), 2, len(prof)) for x in (-W / 2 - 0.004, W / 2 + 0.004)]
    seats, legs = [], [rod((-W / 2 + 0.2, 0.42, -0.28), (W / 2 - 0.2, 0.42, -0.28), 0.03, 8)]
    for i in range(8):
        x = -W / 2 + 0.36 + i * (W - 0.72) / 7; seats += [rbox((0.50, 0.07, 0.46), 0.03, 2, (x, 0.50, -0.20)), xf(rbox((0.50, 0.52, 0.07), 0.03, 2, (0, 0.26, 0)), R=rot((1, 0, 0), -0.22), move=(x, 0.53, -0.44))]
    for x in np.linspace(-W / 2 + 0.3, W / 2 - 0.3, 4): legs += [rod((x, 0.08, -0.28), (x, 0.42, -0.28), 0.03, 8), rbox((0.08, 0.02, 0.5), 0.005, 1, (x, 0.09, -0.24))]
    trim = [rod((-W / 2 - 0.02, yt + 0.004, zf + 0.004), (W / 2 + 0.02, yt + 0.004, zf + 0.004), 0.042, 10)] + [ball(0.042, (s * (W / 2 + 0.02), yt + 0.004, zf + 0.004), 10, 5) for s in (1, -1)]
    return save(out, [(PRIM(0.5), seats), (SEC(0.45), trim), (mat("dugout_frame", (0.10, 0.11, 0.13), 0.45, 0.6), ribs + rails + legs), (mat("concrete", (0.42, 0.43, 0.44), 0.9), slab), (mat("perspex", (0.55, 0.70, 0.80), 0.08, 0.0, True, 0.30), [shell] + sides)],
                "Dugout: eight seats under a curved clear roof, 5 m wide (original model)", "dugout")

def adboard(out):
    W, H, y0, t = 6.0, 0.90, 0.08, 0.05; face = quad([(-W / 2 + 0.04, y0 + 0.04, t / 2 + 0.002), (W / 2 - 0.04, y0 + 0.04, t / 2 + 0.002), (W / 2 - 0.04, y0 + H - 0.10, t / 2 + 0.002), (-W / 2 + 0.04, y0 + H - 0.10, t / 2 + 0.002)], (0, 0, 1, 1))
    body = [rbox((W, H, t), 0.012, 2, (0, y0 + H / 2, 0))]; top = [rbox((W - 0.08, 0.05, 0.006), 0.002, 1, (0, y0 + H - 0.06, t / 2 + 0.003))]; legs = []
    for x in np.linspace(-W / 2 + 0.35, W / 2 - 0.35, 5):
        legs += [rod((x, y0 + H - 0.12, -t / 2), (x, 0.03, -0.55), 0.022, 8), rod((x, 0.03, -0.60), (x, 0.03, 0.14), 0.024, 8), rod((x, y0 + 0.30, -t / 2), (x, 0.03, -0.30), 0.016, 8)]
    feet = [rbox((0.10, 0.016, 0.10), 0.004, 1, (x, 0.008, z)) for x in np.linspace(-W / 2 + 0.35, W / 2 - 0.35, 5) for z in (-0.58, 0.12)]
    bf = mat("board_face", (0.05, 0.08, 0.16), 0.55); bf["extras"] = {"uv": True, "note": "0..1 UVs, u left to right, v top to bottom: lay the sponsor canvas on this slot"}
    return save(out, [(bf, [face]), (PRIM(0.5), top), (mat("board_frame", (0.12, 0.13, 0.15), 0.4, 0.7), body + legs), (mat("rubber", (0.03, 0.03, 0.035), 0.8), feet)], "Pitch-side advertising board frame, 6 m by 0.9 m (original model)", "adboard_frame")

def floodlight(out):
    cols, rows, sx, sy = 4, 3, 0.62, 0.58; Wb, Hb = cols * sx + 0.14, rows * sy + 0.14; tilt = np.radians(24); cy = 1.25
    Bk = lambda part: xf(part, R=rot((1, 0, 0), tilt), move=(0, cy, 0.10))    # bank space: x right, y up, z out of the lenses
    frame, cans, lens = [], [], []
    for s in (1, -1): frame += [Bk(rbox((Wb, 0.07, 0.10), 0.012, 1, (0, s * (Hb - 0.07) / 2, 0))), Bk(rbox((0.07, Hb, 0.10), 0.012, 1, (s * (Wb - 0.07) / 2, 0, 0)))]
    for j in range(1, rows): frame.append(Bk(rbox((Wb - 0.08, 0.035, 0.05), 0.008, 1, (0, -Hb / 2 + 0.07 + j * sy, -0.02))))
    can = lathe(smooth([(0.0, -0.34), (0.11, -0.335), (0.15, -0.30), (0.17, -0.20), (0.245, -0.03), (0.262, 0.0), (0.268, 0.04), (0.252, 0.045)], 3), 20); glass = lathe([(0.252, 0.024), (0.0, 0.028)], 20); toZ = rot((1, 0, 0), np.pi / 2)
    for i in range(cols):
        for j in range(rows):
            p = ((i - (cols - 1) / 2) * sx, (j - (rows - 1) / 2) * sy, 0.02); cans.append(Bk(xf(can, R=toZ, move=p))); lens.append(Bk(xf(glass, R=toZ, move=p)))
            frame.append(Bk(rbox((0.50, 0.012, 0.20), 0.004, 1, (p[0], p[1] + 0.262, 0.16))))     # a small visor over each lamp
    mast = [cyl(0.13, 0, 0.95, 20, r1=0.11), cyl(0.17, 0.0, 0.05, 20), rbox((1.5, 0.10, 0.10), 0.012, 1, (0, 0.98, -0.02)), rbox((0.42, 0.34, 0.26), 0.02, 2, (0, 0.62, -0.22))]
    yoke = [rod((s * 0.70, 0.98, -0.02), (s * 0.70, cy, 0.04), 0.045, 8) for s in (1, -1)] + [rod((s * 0.70, 0.98, -0.02), (s * 1.05, cy + 0.55, -0.02), 0.03, 8) for s in (1, -1)]
    return save(out, [(mat("flood_frame", (0.10, 0.11, 0.125), 0.5, 0.3), frame + mast + yoke), (mat("flood_can", (0.62, 0.64, 0.67), 0.3, 1.0), cans), (glow("flood_lens", (1.0, 0.96, 0.84), 2.2), lens)],
                "Floodlight head: twelve lamps on a mast stub (original model)", "floodlight_head")

ASSETS = [("goal", goal), ("corner-flag", corner_flag), ("dugout", dugout), ("adboard-frame", adboard), ("floodlight-head", floodlight)]
def build(out_dir=None):
    d = out_dir or os.path.join(ROOT, "art", "3d"); os.makedirs(d, exist_ok=True); return {n: f(os.path.join(d, n + ".glb")) for n, f in ASSETS}
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out-dir"); a = ap.parse_args()
    for n, i in build(a.out_dir).items(): print(f"{n}: {i['bytes'] / 1024:.0f} KB, {i['triangles']} triangles, size {i['size']} m, slots {i['slots']}")
