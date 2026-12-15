#!/usr/bin/env python3
"""Builds the training and medical props in art/3d/: cones, mannequin, poles, mini-goal, ball-bag, bibs, treatment-bed, ice-bath.

    python3 tools/asset3d/build_training.py [--out-dir art/3d]

No textures; flat-colour material slots. Real sizes in metres, y up, origin at the centre of the base. Original designs, no logos or words.
The club slots: cones, bibs, the mannequin, the pole stripes, the mini-goal frame, the ball bag, the bed's upholstery and the bath's shell.
"""
import argparse, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from glb import smooth, lathe, quad, merge, sharp, xf, rot, rbox, cyl, rod, ball, pipe, grid, mat, save, net, tube_any
from build_office import soccer_ball
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PRIM = lambda r=0.45, d=False: mat("club_primary", (0.07, 0.16, 0.36), r, 0.0, d); SEC = lambda r=0.5, d=False: mat("club_secondary", (0.93, 0.94, 0.96), r, 0.0, d)
RUBBER = lambda: mat("rubber", (0.03, 0.03, 0.035), 0.8); STEEL = lambda n="steel": mat(n, (0.78, 0.80, 0.83), 0.28, 1.0)

def cones(out):
    # one tall cone with a square foot and three flat marker discs
    cx, cz = -0.10, -0.06; foot = rbox((0.27, 0.014, 0.27), 0.006, 2, (cx, 0.007, cz)); body = lathe(smooth([(0.112, 0.014), (0.104, 0.020), (0.070, 0.130), (0.036, 0.300), (0.026, 0.372), (0.021, 0.376), (0.019, 0.368)], 4), 32)
    inside = lathe([(0.019, 0.368), (0.019, 0.30)], 16); band = lathe([(0.0745, 0.120), (0.0762, 0.121), (0.0502, 0.229), (0.0485, 0.230)], 32); band2 = lathe([(0.0432, 0.262), (0.0448, 0.263), (0.0348, 0.311), (0.0332, 0.312)], 32)
    t = lambda p: xf(p, move=(cx, 0, cz)); disc = lambda: lathe(smooth([(0.100, 0.0), (0.102, 0.004), (0.088, 0.018), (0.060, 0.044), (0.036, 0.056), (0.030, 0.058), (0.028, 0.054), (0.034, 0.050), (0.058, 0.038), (0.086, 0.012), (0.096, 0.002)], 3), 28)
    spots = [(0.20, 0, 0.10), (0.02, 0, 0.26), (0.26, 0.0, -0.16)]; d = [xf(disc(), move=s) for s in spots]
    return save(out, [(PRIM(0.5), [foot, t(body), t(inside), d[1]]), (SEC(0.5), [t(band), t(band2), d[0], d[2]])], "Training cones: one tall cone and three marker discs (original design)", "cones")

def body_surface(tab, n_u=40, n_v=56, grow=1.0, v0=0.0, v1=1.0, power=2.6):
    """A standing closed shape from a table of (height, half-width, half-depth): a rounded-box section, wider than deep."""
    T = np.asarray(tab, float); ys = np.linspace(T[0, 0], T[-1, 0], 400); S = smooth(T[:, [1, 0]], 8); D = smooth(T[:, [2, 0]], 8); S = S[np.argsort(S[:, 1], kind="stable")]; D = D[np.argsort(D[:, 1], kind="stable")]; rx = np.interp(ys, S[:, 1], S[:, 0]); rz = np.interp(ys, D[:, 1], D[:, 0])
    def fn(u, v):
        y = T[0, 0] + (T[-1, 0] - T[0, 0]) * (v0 + (v1 - v0) * v); a = -2 * np.pi * u; c, s = np.cos(a), np.sin(a); e = 2 / power
        return (np.interp(y, ys, rx) * grow * np.sign(c) * abs(c) ** e, y, np.interp(y, ys, rz) * grow * np.sign(s) * abs(s) ** e)
    return grid(fn, n_u + 1, n_v)

def mannequin(out):
    tab = [(0.115, 0.150, 0.050), (0.30, 0.165, 0.055), (0.80, 0.185, 0.062), (0.98, 0.170, 0.060), (1.12, 0.150, 0.056), (1.30, 0.195, 0.064), (1.43, 0.235, 0.066), (1.49, 0.225, 0.062), (1.535, 0.100, 0.052), (1.565, 0.062, 0.050),
           (1.60, 0.066, 0.056), (1.66, 0.092, 0.078), (1.73, 0.098, 0.084), (1.79, 0.080, 0.072), (1.822, 0.046, 0.044)]
    body = body_surface(tab, 44, 72); under = rbox((0.296, 0.010, 0.096), 0.004, 1, (0, 0.119, 0)); crown = ball(0.0475, (0, 1.820, 0), 16, 7, (1, 0.42, 0.95))
    band = body_surface(tab, 44, 8, grow=1.035, v0=(1.20 - 0.115) / 1.707, v1=(1.34 - 0.115) / 1.707)
    base = lathe(smooth([(0, 0), (0.29, 0), (0.31, 0.012), (0.29, 0.030), (0.16, 0.052), (0.07, 0.066), (0.05, 0.085), (0.0, 0.085)], 4), 36); spike = cyl(0.022, 0.02, 0.30, 12)
    return save(out, [(PRIM(0.55, True), [body, under, crown]), (SEC(0.55, True), [band]), (RUBBER(), [base]), (STEEL(), [spike])], "Free-kick mannequin on a weighted base (original design)", "mannequin")

def poles(out):
    prim, sec, rub, steel = [], [], [], []
    for k, (x, z) in enumerate([(-0.42, 0.10), (0.0, -0.08), (0.42, 0.10)]):
        rub.append(xf(lathe(smooth([(0, 0), (0.105, 0), (0.115, 0.010), (0.095, 0.028), (0.040, 0.046), (0.022, 0.052), (0.0, 0.052)], 4), 24), move=(x, 0, z))); steel.append(cyl(0.011, 0.045, 0.125, 10, at=(x, 0, z)))   # the spring
        for j in range(8): steel.append(xf(lathe(sharp([(0.011, 0), (0.0155, 0), (0.0155, 0.004), (0.011, 0.004)]), 10), move=(x, 0.052 + j * 0.009, z)))
        n = 6; h0, h1 = 0.125, 1.70
        for j in range(n): (prim if (j + k) % 2 == 0 else sec).append(cyl(0.0135, h0 + (h1 - h0) * j / n, h0 + (h1 - h0) * (j + 1) / n, 12, at=(x, 0, z)))
        (prim if (n - 1 + k) % 2 == 0 else sec).append(ball(0.0135, (x, h1, z), 12, 5))
    return save(out, [(PRIM(0.4), prim), (SEC(0.4), sec), (RUBBER(), rub), (STEEL("spring_steel"), steel)], "Three slalom poles on sprung rubber bases (original design)", "poles")

def mini_goal(out):
    W, H, D, r = 1.50, 1.00, 0.70, 0.019; x = W / 2
    front = pipe([(-x, 0, 0), (-x, H - 0.06, 0), (-x + 0.025, H - 0.012, 0), (-x + 0.07, H, 0), (x - 0.07, H, 0), (x - 0.025, H - 0.012, 0), (x, H - 0.06, 0), (x, 0, 0)], r, 10, 3)
    ground = pipe([(-x, r, 0), (-x, r, -D + 0.06), (-x + 0.06, r, -D), (x - 0.06, r, -D), (x, r, -D + 0.06), (x, r, 0)], r * 0.85, 8, 3); stays = [rod((s * x, H - 0.03, 0), (s * x, r, -D), r * 0.8, 8) for s in (1, -1)]
    n = [net((-x, H, 0), (x, H, 0), (-x, r, -D), (x, r, -D), 15, 11), net((-x, H, 0), (-x, 0, 0), (-x, r, -D), (-x, r, -D), 9, 7), net((x, H, 0), (x, 0, 0), (x, r, -D), (x, r, -D), 9, 7)]
    feet = [ball(0.024, (s * x, 0.006, 0), 10, 5, (1, 0.5, 1)) for s in (1, -1)]
    return save(out, [(PRIM(0.35), [front, ground] + stays), (mat("net", (0.95, 0.96, 0.97), 0.9), n), (RUBBER(), feet)], "Mini goal, 1.5 m by 1 m, with net (original design)", "mini_goal")

def ball_bag(out):
    sack = lathe(smooth([(0, 0.004), (0.17, 0.006), (0.25, 0.05), (0.285, 0.16), (0.275, 0.30), (0.23, 0.42), (0.15, 0.52), (0.075, 0.585), (0.055, 0.61), (0.075, 0.64), (0.105, 0.70), (0.112, 0.715)], 6), 72, ripple=(9, 0.055))
    inside = lathe(smooth([(0.112, 0.715), (0.100, 0.70), (0.060, 0.64), (0.0, 0.62)], 3), 36); k = np.linspace(0, 2 * np.pi, 13)
    cord = lathe(np.column_stack([0.062 + 0.009 * np.cos(k), 0.612 + 0.009 * np.sin(k)]), 28); toggle = rbox((0.03, 0.05, 0.022), 0.006, 2, (0.074, 0.595, 0.02))
    strap = pipe([(0.058, 0.61, -0.03), (0.20, 0.60, -0.10), (0.34, 0.42, -0.12), (0.37, 0.22, -0.08), (0.30, 0.08, -0.02), (0.24, 0.05, 0.02)], 0.011, 8, 6)
    panel = lathe([(0.2905, 0.165), (0.2925, 0.166), (0.2835, 0.279), (0.2815, 0.280)], 72, ripple=None)
    hx1, px1 = soccer_ball(0.11, 3, (0.33, 0.11, 0.24)); hx2, px2 = soccer_ball(0.11, 3, (-0.36, 0.11, 0.12)); R = rot((0.3, 1, 0.5), 1.1); c2 = np.array((-0.36, 0.11, 0.12)); hx2, px2 = [xf(xf(p, move=-c2), R=R, move=c2) for p in (hx2, px2)]
    return save(out, [(PRIM(0.7), [sack]), (SEC(0.6), [cord, strap, toggle]), (mat("bag_lining", (0.05, 0.055, 0.06), 0.9, 0.0, True), [inside]), (mat("ball_white", (0.95, 0.95, 0.93), 0.42), [hx1, hx2]), (mat("ball_dark", (0.05, 0.05, 0.06), 0.42), [px1, px2])],
                "Ball bag with a drawstring and two footballs (original design)", "ball_bag")

def bibs(out):
    ya, ys, RX, RZ = 0.40, 0.66, 0.235, 0.105
    rx = lambda y: RX * (0.94 + 0.06 * min(1, y / ya)) if y <= ya else RX - 0.035 * ((y - ya) / (ys - ya)); rz = lambda y: RZ if y <= ya else RZ * (1 - (y - ya) / (ys - ya)) ** 0.62 + 0.010
    S = lambda th, y: (rx(y) * np.sin(th), y, rz(y) * np.cos(th))
    lower = grid(lambda u, v: S(2 * np.pi * u, ya * v), 49, 12)
    t_arm = lambda t: np.pi / 2 - (np.pi / 2 - 1.02) * t ** 0.45; t_neck = lambda t, front: 0.47 * t ** (0.42 if front else 1.6)
    def strap(side, front):
        def fn(u, v): th = t_neck(v, front) + (t_arm(v) - t_neck(v, front)) * u; th = th if front else np.pi - th; return S(side * th, ya + (ys - ya) * v)
        return grid(fn, 9, 18)
    cloth = [lower] + [strap(s, f) for s in (1, -1) for f in (True, False)]
    # binding along the neck and the arm holes, and round the hem
    def edge(side, which):
        tt = np.linspace(0, 1, 16); f = [S(side * (t_neck(t, True) if which == "neck" else t_arm(t)), ya + (ys - ya) * t) for t in tt]; b = [S(side * (np.pi - (t_neck(t, False) if which == "neck" else t_arm(t))), ya + (ys - ya) * t) for t in tt[::-1]]
        return tube_any(np.array(f + b[1:]), 0.0055, 6)
    trim = [edge(s, w) for s in (1, -1) for w in ("neck", "arm")] + [tube_any(np.array([S(a, 0.0) for a in np.linspace(0, 2 * np.pi, 49)]), 0.0055, 6)]
    stripe = grid(lambda u, v: tuple(np.array(S(2 * np.pi * u, 0.20 + 0.07 * v)) * (1.012, 1, 1.03)), 49, 2)
    hanger = [pipe([(-0.205, ys - 0.035, 0), (-0.10, ys + 0.012, 0), (0, ys + 0.060, 0), (0.10, ys + 0.012, 0), (0.205, ys - 0.035, 0)], 0.006, 8, 4), pipe([(0, ys + 0.060, 0), (0, ys + 0.105, 0), (0.022, ys + 0.140, 0), (0.0, ys + 0.172, 0), (-0.030, ys + 0.150, 0)], 0.0045, 8, 5), rod((-0.205, ys - 0.035, 0), (0.205, ys - 0.035, 0), 0.005, 8)]
    return save(out, [(PRIM(0.75, True), cloth), (SEC(0.7, True), trim + [stripe]), (STEEL("hanger"), hanger)], "Training bib on a hanger (original design)", "bibs")

def treatment_bed(out):
    L, W, H, t = 1.90, 0.66, 0.74, 0.075; x_split = 0.38                      # head end is +x
    main = rbox((L / 2 + x_split - 0.01, t, W), 0.022, 3, ((x_split - L / 2) / 2, H - t / 2, 0)); hl = L / 2 - x_split - 0.01; tilt = np.radians(24)
    head = xf(rbox((hl, t, W), 0.022, 3, (hl / 2, 0, 0)), R=rot((0, 0, 1), tilt), move=(x_split + 0.01, H - t / 2, 0))
    paper = rbox((L / 2 + x_split - 0.05, 0.004, W - 0.16), 0.0015, 1, ((x_split - L / 2) / 2 - 0.01, H + 0.002, 0)); drop = rbox((0.004, 0.26, W - 0.16), 0.0015, 1, (-L / 2 + 0.008, H - 0.125, 0))
    roll = xf(cyl(0.05, -(W - 0.18) / 2, (W - 0.18) / 2, 20), R=rot((1, 0, 0), np.pi / 2), move=(L / 2 - 0.10, H - t - 0.10, 0)); pillow = xf(rbox((0.30, 0.07, 0.40), 0.03, 3, (hl / 2 + 0.02, t / 2 + 0.03, 0)), R=rot((0, 0, 1), tilt), move=(x_split + 0.01, H - t / 2, 0))
    frame = []; yb = H - t - 0.012
    for sz in (1, -1):
        z = sz * (W / 2 - 0.05); frame += [rod((-L / 2 + 0.08, yb, z), (L / 2 - 0.20, yb, z), 0.016, 8), rod((-L / 2 + 0.22, yb, z), (-L / 2 + 0.12, 0.012, z), 0.018, 10), rod((L / 2 - 0.42, yb, z), (L / 2 - 0.30, 0.012, z), 0.018, 10), rod((-L / 2 + 0.165, 0.33, z), (L / 2 - 0.355, 0.33, z), 0.011, 8)]
    for x in (-L / 2 + 0.165, L / 2 - 0.355): frame.append(rod((x, 0.33, -(W / 2 - 0.05)), (x, 0.33, W / 2 - 0.05), 0.011, 8))
    frame += [rod((x_split + 0.30, yb, s * (W / 2 - 0.05)), (x_split + 0.01 + 0.32 * np.cos(tilt), H - t + 0.32 * np.sin(tilt) - 0.004, s * (W / 2 - 0.05)), 0.009, 8) for s in (1, -1)] + [rod((L / 2 - 0.10, yb, s * (W / 2 - 0.07)), (L / 2 - 0.10, H - t - 0.10, s * (W / 2 - 0.07)), 0.007, 6) for s in (1, -1)]
    shelf = rbox((L - 0.56, 0.014, W - 0.13), 0.004, 1, (-0.095, 0.345, 0)); feet = [cyl(0.026, 0, 0.022, 12, at=(x, 0, s * (W / 2 - 0.05))) for x in (-L / 2 + 0.12, L / 2 - 0.30) for s in (1, -1)]
    towel = rbox((0.30, 0.05, 0.38), 0.018, 2, (-0.50, 0.377, 0))
    return save(out, [(PRIM(0.5), [main, head]), (SEC(0.8), [paper, drop, roll, pillow]), (STEEL(), frame), (mat("shelf", (0.62, 0.64, 0.67), 0.5, 0.3), [shelf]), (mat("towel", (0.90, 0.91, 0.93), 0.95), [towel]), (RUBBER(), feet)],
                "Treatment bed with a raised head section and a paper roll (original design)", "treatment_bed")

def ice_bath(out):
    A, B, Hh = 0.78, 0.42, 0.66
    def ring(prof, nv=10, n_u=56):
        P = np.asarray(prof, float); k = np.linspace(0, 1, len(P))
        def fn(u, v): s = np.interp(v, k, P[:, 0]); y = np.interp(v, k, P[:, 1]); a = -2 * np.pi * u; c, sn = np.cos(a), np.sin(a); return (A * s * np.sign(c) * abs(c) ** 0.5, y, (B + A * (s - 1)) * np.sign(sn) * abs(sn) ** 0.5 if s > 0.3 else B * s * np.sign(sn) * abs(sn) ** 0.5)
        return grid(fn, n_u + 1, nv)
    outer = ring(smooth([(0.90, 0.0), (0.955, 0.012), (0.975, 0.06), (0.99, 0.30), (1.0, Hh - 0.05)], 4), 18); floor = ring([(0.0, 0.002), (0.90, 0.0)], 2)
    rim = ring(smooth([(1.0, Hh - 0.05), (1.025, Hh - 0.03), (1.03, Hh - 0.008), (1.01, Hh), (0.965, Hh), (0.945, Hh - 0.012)], 4), 21)
    inner = ring(smooth([(0.945, Hh - 0.012), (0.935, Hh - 0.10), (0.92, 0.20), (0.88, 0.12)], 3), 10); bottom = ring([(0.88, 0.12), (0.0, 0.11)], 2)
    def top(s, y):   # a flat lid of water: same outline as the tub
        P = np.asarray([(0.0, y), (s, y)], float); a = ring(P, 2); return {"pos": a["pos"], "nrm": np.tile(np.array([0, 1, 0], "f4"), (len(a["pos"]), 1)), "uv": a["uv"], "idx": a["idx"]}
    water = top(0.928, 0.50); r = np.random.default_rng(5); ice = []
    for i in range(26):
        a = r.uniform(0, 2 * np.pi); rr = r.uniform(0, 0.82) ** 0.6; x = A * 0.86 * rr * np.cos(a); z = (B - 0.07) * rr * np.sin(a); s = r.uniform(0.042, 0.066); ice.append(xf(rbox((s, s * 0.8, s), s * 0.2, 1), R=rot(r.normal(size=3) + 1e-3, r.uniform(0, 3)), move=(x, 0.505 + r.uniform(-0.004, 0.008), z)))
    band = ring([(0.992, 0.34), (1.0, 0.345), (1.006, 0.435), (1.0, 0.44)], 4)
    step = [rbox((0.42, 0.035, 0.30), 0.008, 2, (0, 0.215, B + 0.24)), rbox((0.42, 0.035, 0.26), 0.008, 2, (0, 0.42, B + 0.02 + 0.07))]; legs = [rod((s * 0.19, 0, B + 0.37), (s * 0.19, 0.42, B + 0.20), 0.012, 8) for s in (1, -1)] + [rod((s * 0.19, 0, B + 0.03), (s * 0.19, 0.42, B + 0.03), 0.012, 8) for s in (1, -1)]
    tap = [pipe([(-A - 0.03, 0.10, 0), (-A - 0.10, 0.10, 0), (-A - 0.12, 0.06, 0)], 0.016, 8, 4)]; therm = [rod((A * 0.80, Hh - 0.02, 0.10), (A * 0.80, Hh + 0.13, 0.10), 0.008, 8), ball(0.022, (A * 0.80, Hh + 0.14, 0.10), 12, 7)]
    return save(out, [(PRIM(0.35), [outer, floor]), (SEC(0.35), [band]), (mat("bath_liner", (0.90, 0.92, 0.94), 0.3, 0.0, True), [rim, inner, bottom]), (mat("ice", (0.92, 0.97, 1.0), 0.12), ice), (STEEL(), legs + tap + therm), (mat("step", (0.20, 0.21, 0.23), 0.7), step),
                      (mat("water", (0.30, 0.62, 0.80), 0.05, 0.0, True, 0.72), [water])], "Ice bath with a two-step stool (original design)", "ice_bath")

ASSETS = [("cones", cones), ("mannequin", mannequin), ("poles", poles), ("mini-goal", mini_goal), ("ball-bag", ball_bag), ("bibs", bibs), ("treatment-bed", treatment_bed), ("ice-bath", ice_bath)]
def build(out_dir=None):
    d = out_dir or os.path.join(ROOT, "art", "3d"); os.makedirs(d, exist_ok=True); return {n: f(os.path.join(d, n + ".glb")) for n, f in ASSETS}
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out-dir"); a = ap.parse_args()
    for n, i in build(a.out_dir).items(): print(f"{n}: {i['bytes'] / 1024:.0f} KB, {i['triangles']} triangles, size {i['size']} m, slots {i['slots']}")
