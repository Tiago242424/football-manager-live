#!/usr/bin/env python3
"""Builds the seven office props in art/3d/: desk-lamp, tactics-board, football, laptop, phone, coffee-mug, filing-cabinet.

    python3 tools/asset3d/build_office.py [--out-dir art/3d]

No textures: every surface is a named material slot with a flat colour, so each file is small and the club slots can be re-coloured.
Real sizes in metres, y up, origin at the centre of the base. All designs are our own; nothing carries a logo or a word.
"""
import argparse, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb import smooth, lathe, quad, merge, sharp, xf, rot, rbox, cyl, rod, ball, pipe, grid, mat, save, _fix
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PRIM = lambda r=0.45, d=False: mat("club_primary", (0.07, 0.16, 0.36), r, 0.0, d); SEC = lambda r=0.5, d=False: mat("club_secondary", (0.93, 0.94, 0.96), r, 0.0, d)
def glow(name, rgb, k=1.0): m = mat(name, (0.02, 0.02, 0.02), 0.5); m["emissiveFactor"] = [round(c * k, 4) for c in rgb]; return m
def flat(x0, x1, z0, z1, y): return quad([(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)])     # a rectangle lying flat, facing up

def soccer_ball(r=0.11, K=4, at=(0, 0, 0), groove=0.022):
    """A 32-panel ball: returns (hexagons, pentagons). Panels are our own tessellation of a truncated icosahedron, with a shallow seam round each."""
    ph = (1 + 5 ** 0.5) / 2; V = np.array([(0, s1, s2 * ph) for s1 in (1, -1) for s2 in (1, -1)] + [(s1, s2 * ph, 0) for s1 in (1, -1) for s2 in (1, -1)] + [(s1 * ph, 0, s2) for s1 in (1, -1) for s2 in (1, -1)], float)
    nb = [[j for j in range(12) if j != i and abs(np.linalg.norm(V[i] - V[j]) - 2) < 1e-6] for i in range(12)]; P = lambda i, j: V[i] * 2 / 3 + V[j] / 3; polys = [[], []]
    for i in range(12):
        n = V[i] / np.linalg.norm(V[i]); a = np.cross(n, (0.3, 1, 0.2)); a /= np.linalg.norm(a); b = np.cross(n, a); polys[1].append(sorted([P(i, j) for j in nb[i]], key=lambda q: np.arctan2(np.dot(q, b), np.dot(q, a))))
    for a in range(12):
        for b in nb[a]:
            for c in nb[b]:
                if a < b < c and c in nb[a]: polys[0].append([P(a, b), P(b, a), P(b, c), P(c, b), P(c, a), P(a, c)])
    out = []
    for group in polys:
        pos, idx = [], []
        for poly in group:
            c = np.mean(poly, axis=0); n = len(poly)
            for s in range(n):
                A, B = poly[s], poly[(s + 1) % n]; base = len(pos); row = []
                for i in range(K + 1):
                    r_ = []
                    for j in range(i + 1):
                        q = c + (A - c) * (i - j) / K + (B - c) * j / K; edge = 1 - i / K; q = q / np.linalg.norm(q) * r * (1 - groove * max(0.0, 1 - edge * K / 1.0) ** 2); r_.append(len(pos)); pos.append(q)
                    row.append(r_)
                for i in range(K):
                    for j in range(i + 1):
                        idx.append((row[i][j], row[i + 1][j], row[i + 1][j + 1]))
                        if j < i: idx.append((row[i][j], row[i + 1][j + 1], row[i][j + 1]))
        out.append((np.array(pos), np.array(idx)))
    # normals from the surface, shared by every vertex at the same place (so the ball is smooth across panels and the seams shade)
    acc = {}
    for pos, idx in out:
        fn = np.cross(pos[idx[:, 1]] - pos[idx[:, 0]], pos[idx[:, 2]] - pos[idx[:, 0]]); fn *= np.sign(np.einsum("ij,ij->i", fn, pos[idx[:, 0]]))[:, None]
        for t, f in zip(idx, fn):
            for v in t: k = tuple(np.round(pos[v] / r, 4)); acc[k] = acc.get(k, 0) + f
    res = []
    for pos, idx in out:
        nrm = np.array([acc[tuple(np.round(q / r, 4))] for q in pos]); nrm /= np.linalg.norm(nrm, axis=1, keepdims=True); nrm = nrm * 0.55 + pos / np.linalg.norm(pos, axis=1, keepdims=True) * 0.45; nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
        res.append(xf(_fix(pos.astype("f4"), nrm.astype("f4"), np.zeros((len(pos), 2), "f4"), idx), move=at))
    return res[0], res[1]

def football(out):
    r = 0.11; hexes, pents = soccer_ball(r, 5, (0, r, 0)); R = rot((1, 0.2, 0.3), 0.5); c = np.array([0, r, 0]); t = lambda p: xf(xf(p, move=-c), R=R, move=c)
    return save(out, [(mat("ball_white", (0.95, 0.95, 0.93), 0.42), [t(hexes)]), (PRIM(0.4), [t(pents)])], "Match football, 32 panels (original design)", "football")

def desk_lamp(out):
    dark = [cyl(0.085, 0, 0.012, 40), lathe(smooth([(0.085, 0.012), (0.080, 0.018), (0.030, 0.022), (0.016, 0.030), (0.014, 0.045)], 4), 40)]
    j0, j1, j2 = np.array([0, 0.045, 0]), np.array([-0.130, 0.300, 0]), np.array([0.075, 0.470, 0])
    arm = [rod(j0 + (0, 0, s * 0.009), j1 + (0, 0, s * 0.009), 0.0048, 8) for s in (1, -1)] + [rod(j1 + (0, 0, s * 0.009), j2 + (0, 0, s * 0.009), 0.0048, 8) for s in (1, -1)]
    knuckle = [xf(cyl(0.015, -0.016, 0.016, 16), R=rot((1, 0, 0), np.pi / 2), move=j) for j in (j0, j1, j2)]
    # shade: a cone pointing down and forward, open at the mouth
    ax = np.array([0.55, -0.83, 0]); ax /= np.linalg.norm(ax); Rs = rot((0, 0, 1), np.arctan2(-ax[0], ax[1])); tip = j2
    S = lambda part: xf(part, R=Rs, move=tip)
    shade = S(lathe(smooth([(0.0, -0.030), (0.024, -0.028), (0.034, 0.0), (0.052, 0.060), (0.082, 0.120), (0.088, 0.135)], 5), 40)); inner = S(lathe([(0.086, 0.134), (0.080, 0.119), (0.050, 0.060), (0.032, 0.004), (0.0, 0.002)], 40))
    bulb = S(ball(0.026, (0, 0.070, 0), 16, 9, (1, 1.25, 1))); neck = S(cyl(0.014, 0.0, 0.048, 14)); cap = S(cyl(0.012, -0.040, -0.028, 12)); switch = rbox((0.016, 0.006, 0.010), 0.002, 1, (0.045, 0.024, 0.030))
    return save(out, [(mat("lamp_metal", (0.05, 0.055, 0.065), 0.38, 0.6), dark + knuckle + [cap, switch]), (mat("lamp_arm", (0.80, 0.82, 0.85), 0.25, 1.0), arm + [neck]), (PRIM(0.35), [shade]), (mat("lamp_inner", (0.95, 0.94, 0.90), 0.6, 0.0, True), [inner]), (glow("lamp_bulb", (1.0, 0.86, 0.60), 3.0), [bulb])],
                "Desk lamp with a jointed arm (original design)", "desk_lamp")

def tactics_board(out):
    W, H, t = 0.90, 0.60, 0.018; tilt = np.radians(12); cy = 0.30 + 0.62; B = lambda part: xf(part, R=rot((1, 0, 0), -tilt), move=(0, cy, 0))     # board space: x right, y up, z out of the face
    board = B(rbox((W - 0.02, H - 0.02, t * 0.6), 0.002, 1)); z = t * 0.3 + 0.0012
    fr = 0.022; frame = [B(rbox((W, fr, t), 0.005, 2, (0, s * (H - fr) / 2, 0))) for s in (1, -1)] + [B(rbox((fr, H, t), 0.005, 2, (s * (W - fr) / 2, 0, 0))) for s in (1, -1)]
    tray = B(rbox((0.50, 0.012, 0.050), 0.004, 2, (0, -H / 2 - 0.004, 0.030))); pen = [B(xf(cyl(0.007, -0.06, 0.06, 10), R=rot((0, 0, 1), np.pi / 2), move=(x, -H / 2 + 0.009, 0.036))) for x in (-0.12, 0.10)]
    # the pitch markings: thin strips lying on the face
    lw = 0.005; L = []
    def hl(x0, x1, y): L.append(quad([(x0, y - lw / 2, z), (x1, y - lw / 2, z), (x1, y + lw / 2, z), (x0, y + lw / 2, z)]))
    def vl(x, y0, y1): L.append(quad([(x - lw / 2, y0, z), (x + lw / 2, y0, z), (x + lw / 2, y1, z), (x - lw / 2, y1, z)]))
    pw, phh = 0.78, 0.48; hl(-pw / 2, pw / 2, phh / 2); hl(-pw / 2, pw / 2, -phh / 2); vl(-pw / 2, -phh / 2, phh / 2); vl(pw / 2, -phh / 2, phh / 2); vl(0, -phh / 2, phh / 2)
    for s in (1, -1):
        x0, x1 = sorted((s * pw / 2, s * (pw / 2 - 0.125))); hl(x0, x1, 0.145); hl(x0, x1, -0.145); vl(s * (pw / 2 - 0.125), -0.145, 0.145); x0, x1 = sorted((s * pw / 2, s * (pw / 2 - 0.045))); hl(x0, x1, 0.066); hl(x0, x1, -0.066); vl(s * (pw / 2 - 0.045), -0.066, 0.066)
    ring = xf(lathe(sharp([(0.066, 0), (0.066, 0.0004), (0.071, 0.0004), (0.071, 0)]), 40), R=rot((1, 0, 0), np.pi / 2), move=(0, 0, z - 0.0002)); lines_ = [B(q) for q in L] + [B(ring)]
    mag = lambda x, y: B(xf(lathe(sharp([(0, 0), (0.017, 0), (0.017, 0.006), (0.013, 0.009), (0, 0.009)]), 16), R=rot((1, 0, 0), np.pi / 2), move=(x, y, z)))
    home = [(-0.36, 0), (-0.27, 0.15), (-0.28, 0.05), (-0.28, -0.05), (-0.27, -0.15), (-0.15, 0.09), (-0.17, 0), (-0.15, -0.09), (-0.04, 0.16), (-0.02, 0), (-0.04, -0.16)]
    away = [(0.36, 0), (0.27, 0.16), (0.28, 0.055), (0.28, -0.055), (0.27, -0.16), (0.17, 0.17), (0.16, 0.05), (0.16, -0.05), (0.17, -0.17), (0.07, 0.07), (0.07, -0.07)]
    # easel: two front legs, one back leg, a cross bar
    top = np.array([0, 1.36, -0.085]); legs = [rod((s * 0.40, 0, 0.14), top + (s * 0.05, 0, 0), 0.011, 10) for s in (1, -1)] + [rod((0, 0, -0.42), top, 0.011, 10), rod((-0.345, 0.185, 0.110), (0.345, 0.185, 0.110), 0.008, 8), rod((-0.20, 0.62, 0.012), (0.20, 0.62, 0.012), 0.008, 8)]
    feet = [cyl(0.016, 0, 0.012, 10, at=(s * 0.40, 0, 0.14)) for s in (1, -1)] + [cyl(0.016, 0, 0.012, 10, at=(0, 0, -0.42))]
    return save(out, [(mat("board_pitch", (0.10, 0.36, 0.17), 0.55), [board]), (mat("board_lines", (0.96, 0.97, 0.96), 0.6, 0.0, True), lines_), (mat("board_frame", (0.78, 0.80, 0.83), 0.3, 1.0), frame + [tray] + legs),
                      (PRIM(0.35), [mag(*p) for p in home]), (SEC(0.35), [mag(*p) for p in away]), (mat("rubber", (0.03, 0.03, 0.035), 0.8), feet + pen)], "Tactics board on an easel, 22 magnets (original design)", "tactics_board")

def laptop(out):
    w, d, h = 0.325, 0.225, 0.012; base = rbox((w, h, d), 0.005, 2, (0, h / 2, 0)); ang = np.radians(108); hinge = np.array([0, h, -d / 2 + 0.006])
    Lid = lambda part: xf(part, R=rot((1, 0, 0), -(ang - np.pi / 2)), move=hinge)     # lid space: x right, y up the lid, z towards the user
    lid = Lid(rbox((w, d, 0.006), 0.003, 2, (0, d / 2, 0))); scr = Lid(quad([(-w / 2 + 0.010, 0.014, 0.0033), (w / 2 - 0.010, 0.014, 0.0033), (w / 2 - 0.010, d - 0.010, 0.0033), (-w / 2 + 0.010, d - 0.010, 0.0033)]))
    # on the screen: a few glowing blocks, like a dashboard seen from across the room (no words)
    blocks = []; r = np.random.default_rng(11)
    for (x0, x1, y0, y1) in [(-0.14, -0.02, 0.150, 0.195), (-0.005, 0.14, 0.150, 0.195), (-0.14, -0.065, 0.085, 0.135), (-0.05, 0.045, 0.085, 0.135), (0.06, 0.14, 0.085, 0.135), (-0.14, 0.14, 0.030, 0.070)]:
        blocks.append(Lid(quad([(x0, y0, 0.0037), (x1, y0, 0.0037), (x1, y1, 0.0037), (x0, y1, 0.0037)])))
    keys = [flat(-w / 2 + 0.022, w / 2 - 0.022, -d / 2 + 0.030, 0.010, h + 0.0004)]; caps = []
    for rr in range(5):
        for cc in range(13): x = -w / 2 + 0.030 + cc * 0.0212; zz = -d / 2 + 0.036 + rr * 0.0185; caps.append(rbox((0.017, 0.0022, 0.0145), 0.0008, 1, (x + 0.0085, h + 0.0012, zz + 0.007)))
    pad = flat(-0.050, 0.050, 0.028, 0.094, h + 0.0004); sticker = Lid(xf(cyl(0.030, 0, 0.0006, 28), R=rot((1, 0, 0), -np.pi / 2), move=(0, d / 2, -0.0032))); feet = [cyl(0.006, -0.0015, 0.001, 8, at=(sx * 0.13, 0, sz * 0.085)) for sx in (1, -1) for sz in (1, -1)]
    return save(out, [(mat("laptop_shell", (0.70, 0.72, 0.75), 0.32, 1.0), [base, lid]), (mat("laptop_keys", (0.04, 0.045, 0.05), 0.6), keys + caps + feet), (mat("laptop_pad", (0.58, 0.60, 0.63), 0.25, 1.0), [pad]),
                      (glow("screen", (0.05, 0.09, 0.16), 1.0), [scr]), (glow("screen_blocks", (0.10, 0.30, 0.75), 1.0), blocks), (PRIM(0.4), [sticker])], "Laptop, open, with a club-colour sticker on the lid (original design)", "laptop")

def phone(out):
    # lying on a small charging stand so it reads from the front
    w, hh, t = 0.074, 0.156, 0.0085; tilt = np.radians(62); P = lambda part: xf(part, R=rot((1, 0, 0), -(np.pi / 2 - tilt)), move=(0, 0.012, 0.012))     # phone space: x right, y up the phone, z out of the screen
    case = P(rbox((w + 0.004, hh + 0.004, t), 0.004, 3, (0, hh / 2, 0))); glass = P(rbox((w - 0.002, hh - 0.002, 0.002), 0.001, 1, (0, hh / 2, t / 2)))
    scr = P(quad([(-w / 2 + 0.004, 0.006, t / 2 + 0.0012), (w / 2 - 0.004, 0.006, t / 2 + 0.0012), (w / 2 - 0.004, hh - 0.006, t / 2 + 0.0012), (-w / 2 + 0.004, hh - 0.006, t / 2 + 0.0012)]))
    tiles = [P(quad([(x, y, t / 2 + 0.0016), (x + 0.028, y, t / 2 + 0.0016), (x + 0.028, y + hgt, t / 2 + 0.0016), (x, y + hgt, t / 2 + 0.0016)])) for (x, y, hgt) in [(-0.031, 0.100, 0.040), (0.003, 0.100, 0.040), (-0.031, 0.066, 0.028), (0.003, 0.066, 0.028), (-0.031, 0.020, 0.040), (0.003, 0.020, 0.040)]]
    cam = [P(xf(cyl(0.007, 0, 0.002, 14), R=rot((1, 0, 0), -np.pi / 2), move=(-0.018 + 0.018 * k, hh - 0.022, -t / 2))) for k in (0, 1)]
    stand = [rbox((0.090, 0.012, 0.085), 0.005, 2, (0, 0.006, 0.0)), rbox((0.080, 0.050, 0.010), 0.004, 2, (0, 0.034, -0.030)), rbox((0.080, 0.010, 0.014), 0.004, 2, (0, 0.016, 0.034))]
    return save(out, [(PRIM(0.5), [case]), (mat("phone_glass", (0.02, 0.02, 0.025), 0.08), [glass] + cam), (glow("screen", (0.04, 0.07, 0.13), 1.0), [scr]), (glow("screen_blocks", (0.10, 0.30, 0.75), 1.0), tiles), (mat("stand", (0.16, 0.17, 0.19), 0.5, 0.2), stand)],
                "Phone in a club-colour case, on a desk stand (original design)", "phone")

def coffee_mug(out):
    body = lathe(smooth([(0, 0), (0.034, 0), (0.038, 0.003), (0.0395, 0.020), (0.041, 0.060), (0.0415, 0.092), (0.0405, 0.096)], 4), 40)
    inner = lathe(smooth([(0.0405, 0.096), (0.0385, 0.094), (0.0375, 0.060), (0.035, 0.010), (0.0, 0.006)], 4), 40); coffee = lathe([(0.0, 0.080), (0.0378, 0.080)], 32)
    hp = np.array([(0.039, 0.078, 0), (0.060, 0.080, 0), (0.073, 0.060, 0), (0.068, 0.034, 0), (0.050, 0.020, 0), (0.038, 0.022, 0)]); handle = pipe(hp, 0.0058, 10, 6); band = lathe([(0.0400, 0.030), (0.0412, 0.031), (0.0418, 0.039), (0.0408, 0.040)], 40)
    saucer = lathe(smooth([(0, 0.0), (0.045, 0.0), (0.062, 0.004), (0.074, 0.010), (0.076, 0.012), (0.072, 0.012), (0.060, 0.007), (0.040, 0.004), (0, 0.004)], 3), 40); up = lambda p: xf(p, move=(0, 0.004, 0))
    return save(out, [(PRIM(0.25), [up(body), up(handle)]), (SEC(0.25), [up(inner), up(band), saucer]), (mat("coffee", (0.11, 0.05, 0.02), 0.15), [up(coffee)])], "Coffee mug in club colours, on a saucer (original design)", "coffee_mug")

def filing_cabinet(out):
    w, d, H = 0.46, 0.60, 1.02; body = rbox((w, H, d), 0.008, 2, (0, H / 2 + 0.03, 0)); plinth = rbox((w - 0.02, 0.03, d - 0.03), 0.003, 1, (0, 0.015, 0)); fronts, handles, labels, cards = [], [], [], []
    dh = (H - 0.05) / 3
    for k in range(3):
        y = 0.03 + 0.025 + dh * (k + 0.5); pull = 0.16 if k == 1 else 0.0     # the middle drawer stands open
        fronts.append(rbox((w - 0.022, dh - 0.014, 0.020), 0.005, 2, (0, y, d / 2 + 0.006 + pull)))
        if pull: fronts += [rbox((0.012, dh - 0.060, pull), 0.002, 1, (s * (w / 2 - 0.030), y - 0.015, d / 2 + pull / 2)) for s in (1, -1)] + [rbox((w - 0.060, 0.008, pull), 0.002, 1, (0, y - dh / 2 + 0.045, d / 2 + pull / 2))]
        handles.append(pipe([(-0.070, y + 0.06, d / 2 + 0.016 + pull), (-0.062, y + 0.06, d / 2 + 0.040 + pull), (0.062, y + 0.06, d / 2 + 0.040 + pull), (0.070, y + 0.06, d / 2 + 0.016 + pull)], 0.0055, 8, 3))
        labels.append(rbox((0.110, 0.045, 0.004), 0.001, 1, (0, y - 0.045, d / 2 + 0.017 + pull))); cards.append(quad([(-0.048, y - 0.062, d / 2 + 0.0195 + pull), (0.048, y - 0.062, d / 2 + 0.0195 + pull), (0.048, y - 0.028, d / 2 + 0.0195 + pull), (-0.048, y - 0.028, d / 2 + 0.0195 + pull)]))
        if pull:   # folders in the open drawer: tabs in the two club colours
            for j in range(9): x0 = -0.17; zz = d / 2 + 0.012 + j * 0.015; (cards if j % 3 == 0 else labels if False else fronts).append(rbox((w - 0.11, dh - 0.11, 0.004), 0.001, 1, (0, y - 0.01 + 0.004 * (j % 2), zz)))
    lock = xf(cyl(0.011, 0, 0.006, 14), R=rot((1, 0, 0), np.pi / 2), move=(w / 2 - 0.045, H - 0.02, d / 2 + 0.004))
    tabs = [rbox((0.050, 0.020, 0.003), 0.001, 1, (-0.13 + 0.035 * (j % 7), 0.03 + 0.025 + dh * 1.5 + dh / 2 - 0.058 + 0.004 * (j % 2), d / 2 + 0.012 + j * 0.015)) for j in range(9)]
    return save(out, [(mat("cabinet_body", (0.33, 0.36, 0.40), 0.42, 0.7), [body]), (mat("cabinet_front", (0.42, 0.45, 0.49), 0.36, 0.7), fronts), (mat("cabinet_handle", (0.85, 0.86, 0.88), 0.2, 1.0), handles + labels + [lock]),
                      (SEC(0.7), cards), (PRIM(0.6), tabs[::2]), (mat("paper_tabs", (0.93, 0.80, 0.45), 0.7), tabs[1::2]), (mat("rubber", (0.03, 0.03, 0.035), 0.8), [plinth])], "Three-drawer filing cabinet, middle drawer open (original design)", "filing_cabinet")

ASSETS = [("football", football), ("desk-lamp", desk_lamp), ("tactics-board", tactics_board), ("laptop", laptop), ("phone", phone), ("coffee-mug", coffee_mug), ("filing-cabinet", filing_cabinet)]
def build(out_dir=None):
    d = out_dir or os.path.join(ROOT, "art", "3d"); os.makedirs(d, exist_ok=True); return {n: f(os.path.join(d, n + ".glb")) for n, f in ASSETS}
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out-dir"); a = ap.parse_args()
    for n, i in build(a.out_dir).items(): print(f"{n}: {i['bytes'] / 1024:.0f} KB, {i['triangles']} triangles, size {i['size']} m, slots {i['slots']}")
