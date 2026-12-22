#!/usr/bin/env python3
"""Bakes the people of the press room (js/press-room.js) from MakeHuman's CC0 base mesh, rig, body targets and CC0 wardrobe.
   python3 -I tools/press/bake_people.py <makehuman repo> <makehuman-threejs repo> <out dir>
   Every clothes file must say CC0 in its own header, or the bake stops: some community items in the same wardrobe folder are AGPL.
   Output: people.bin (quantised vertices: position, normal, colour, part, bend weights, baked occlusion) + people.json (where each person starts)."""
import sys, os, json, math, re
import numpy as np
from PIL import Image, ImageFilter
from scipy.spatial import cKDTree
import fast_simplification
try: from numba import njit, prange
except Exception: njit = None
MH, WD, OUT = sys.argv[1], os.path.join(sys.argv[2], "data/wardrobe"), sys.argv[3]
D = os.path.join(MH, "makehuman/data")
SKIN, CLOTH, HAIR, SHOE, PROP, SCREEN, EYE, METAL = range(8); LOWER = 3      # trousers share the shoes' slot: they keep their own colour, tops are tinted per person
R3 = lambda v: v / (np.linalg.norm(v) + 1e-12)

def rot(axis, deg):
    a = R3(np.asarray(axis, float)); t = math.radians(deg); K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]]); return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K

def obj(path):
    V, T, F, G, g = [], [], [], [], ""
    for l in open(path, errors="ignore"):
        if l.startswith("v "): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith("vt "): T.append([float(x) for x in l.split()[1:3]])
        elif l.startswith("g "): g = l.split()[1]
        elif l.startswith("f "):
            c = [[int(y) - 1 if y else -1 for y in (x.split("/") + [""])[:2]] for x in l.split()[1:]]
            for i in range(1, len(c) - 1): F.append((c[0], c[i], c[i + 1])); G.append(g)
    return np.array(V), np.array(T) if T else np.zeros((1, 2)), np.array(F), np.array(G)

BV, BT, BF, BG = obj(os.path.join(D, "3dobjs/base.obj"))
SK = json.load(open(os.path.join(D, "rigs/default.mhskel"))); W = json.load(open(os.path.join(D, "rigs/default_weights.mhw")))["weights"]
BN = []
def order(b):
    if b in BN: return
    if SK["bones"][b]["parent"]: order(SK["bones"][b]["parent"])
    BN.append(b)
for b in SK["bones"]: order(b)
BI = {b: i for i, b in enumerate(BN)}; PAR = [BI[SK["bones"][b]["parent"]] if SK["bones"][b]["parent"] else -1 for b in BN]
BW = np.zeros((len(BV), len(BN)), np.float32)
for b, L in W.items():
    if b in BI:
        for v, w in L: BW[int(v), BI[b]] = w
s = BW.sum(1); BW[s > 0] /= s[s > 0][:, None]; BW[s == 0, BI["head"]] = 1

def target(name):
    I, O = [], []
    for l in open(os.path.join(D, "targets", name + ".target")):
        p = l.split()
        if len(p) == 4 and p[0] != "#": I.append(int(p[0])); O.append([float(x) for x in p[1:]])
    d = np.zeros_like(BV)
    if I: d[I] = O
    return d

def body(sex="male", eth="caucasian", old=0.0, mus="average", wt="average", tall=0.0):
    V = BV.copy(); y = 1 - old
    for age, k in (("young", y), ("old", old)):
        if k > 0:
            V += k * target(f"macrodetails/{eth}-{sex}-{age}") + k * target(f"macrodetails/universal-{sex}-{age}-{mus}muscle-{wt}weight")
            if tall:
                f = f"macrodetails/height/{sex}-{age}-averagemuscle-averageweight-{'max' if tall > 0 else 'min'}height"
                if os.path.exists(os.path.join(D, "targets", f + ".target")): V += k * abs(tall) * target(f)
    return V

def wear(path, V):
    """A mhclo item fitted to body V: vertices, triangles, uvs, skin weights, body vertices it hides."""
    p = os.path.join(WD, path); head = open(p, errors="ignore").read(); assert re.search(r"cc0", head[:900], re.I) and not re.search(r"agpl", head[:900], re.I), "not CC0: " + path
    scale = np.ones(3); refs, wts, off, dele, mode, of = [], [], [], [], "", None
    for l in head.splitlines():
        q = l.split()
        if not q or q[0].startswith("#"): continue
        if q[0] in ("x_scale", "y_scale", "z_scale"):
            k = "xyz".index(q[0][0]); scale[k] = abs(V[int(q[1])][k] - V[int(q[2])][k]) / float(q[3]); continue
        if q[0] == "obj_file": of = q[1]; continue
        if q[0] == "verts": mode = "v"; continue
        if q[0] == "delete_verts": mode = "d"; continue
        if mode == "v" and re.match(r"^-?\d", q[0]):
            if len(q) == 1: refs.append([int(q[0])] * 3); wts.append([1, 0, 0]); off.append([0, 0, 0])
            else: refs.append([int(x) for x in q[:3]]); wts.append([float(x) for x in q[3:6]]); off.append([float(x) for x in q[6:9]] if len(q) >= 9 else [0, 0, 0])
        elif mode == "d":
            i = 0
            while i < len(q):
                if i + 2 < len(q) and q[i + 1] == "-": dele += range(int(q[i]), int(q[i + 2]) + 1); i += 3
                else:
                    if q[i].isdigit(): dele.append(int(q[i]))
                    i += 1
    refs, wts, off = np.array(refs), np.array(wts), np.array(off); cv = (V[refs] * wts[..., None]).sum(1) + off * scale
    w = (BW[refs] * np.clip(wts, 0, None)[..., None]).sum(1); w /= w.sum(1, keepdims=True) + 1e-9
    OV, OT, OF, _ = obj(os.path.join(os.path.dirname(p), of)); assert len(OV) == len(cv), (path, len(OV), len(cv))
    tex = [f for f in os.listdir(os.path.dirname(p)) if re.search(r"diff", f, re.I)]; im = Image.open(os.path.join(os.path.dirname(p), tex[0])).convert("RGBA") if tex else None
    return cv, OF, OT, w, dele, im

class Pose:
    def __init__(s, V):
        s.J = np.array([V[SK["joints"][SK["bones"][b]["head"]]].mean(0) for b in BN]); s.T = np.array([V[SK["joints"][SK["bones"][b]["tail"]]].mean(0) for b in BN]); s.L = np.repeat(np.eye(3)[None], len(BN), 0); s.move = np.zeros(3); s.fk()
    def fk(s):
        n = len(BN); s.G = np.zeros((n, 3, 3)); s.P = np.zeros((n, 3))     # world rotation; where the joint ends up
        for i in range(n):
            p = PAR[i]
            if p < 0: s.G[i] = s.L[i]; s.P[i] = s.J[i] + s.move
            else: s.G[i] = s.G[p] @ s.L[i]; s.P[i] = s.P[p] + s.G[p] @ (s.J[i] - s.J[p])
    def turn(s, b, *r):
        for ax, dg in r: s.L[BI[b]] = rot(ax, dg) @ s.L[BI[b]]
        s.fk()
    def setg(s, b, Rg): i = BI[b]; p = PAR[i]; s.L[i] = (s.G[p].T if p >= 0 else np.eye(3)) @ Rg; s.fk()
    def at(s, b): return s.P[BI[b]].copy()
    def limb(s, a, b, c, to, pole, bend, tw=None):
        """two-bone reach: a (shoulder/hip), b (elbow/knee), c (wrist/ankle) go to 'to' with the joint pointing at 'pole'"""
        S = s.at(a); u0 = R3(s.J[BI[b]] - s.J[BI[a]]); f0 = R3(s.J[BI[c]] - s.J[BI[b]]); l1 = np.linalg.norm(s.J[BI[b]] - s.J[BI[a]]); l2 = np.linalg.norm(s.J[BI[c]] - s.J[BI[b]])
        d = np.asarray(to, float) - S; r = min(np.linalg.norm(d), (l1 + l2) * .995); d = R3(d); ca = (l1 * l1 + r * r - l2 * l2) / (2 * l1 * r); ca = max(-1, min(1, ca)); pl = np.asarray(pole, float); pl = R3(pl - d * (pl @ d))
        E = S + d * (l1 * ca) + pl * (l1 * math.sqrt(1 - ca * ca)); T = S + d * r; u, f = R3(E - S), R3(T - E); n = R3(np.cross(u, f)); n0 = R3(np.cross(u0, np.asarray(bend, float)))
        fr = lambda x, y: np.stack([x, R3(y - x * (x @ y)), np.cross(x, R3(y - x * (x @ y)))], 1)
        Ru = fr(u, n) @ fr(u0, n0).T
        if tw:        # share the twist of the upper limb between its two bones, so the sleeve does not wring at the shoulder
            sh = R3(np.cross(u0, u)); ang = math.degrees(math.acos(max(-1, min(1, u0 @ u)))); Rs = rot(sh, ang) if ang > .1 else np.eye(3); Q = Ru @ Rs.T; tA = math.degrees(math.atan2(np.array([Q[2, 1] - Q[1, 2], Q[0, 2] - Q[2, 0], Q[1, 0] - Q[0, 1]]) @ u, np.trace(Q) - 1)); s.setg(a, rot(u, tA * .4) @ Rs); s.setg(tw, Ru)
        else: s.setg(a, Ru)
        s.setg(b, fr(f, n) @ fr(f0, n0).T)
    def hand(s, sd, dirn, palm, curl=18, thumb=10):
        w = "wrist." + sd; J = s.J; k = lambda n: J[BI[f"finger{n}-1.{sd}"]]; d0 = R3(k(3) - J[BI[w]]); lat = R3(k(2) - k(5)); p0 = R3(np.cross(d0, lat)) * (1 if sd == "R" else -1)   # out of the palm
        if (p0 @ np.array([0, -1, 0])) < 0 and abs(p0[1]) > .3: p0 = -p0
        d = R3(np.asarray(dirn, float)); p = np.asarray(palm, float); p = R3(p - d * (p @ d)); A = np.stack([d0, R3(p0 - d0 * (p0 @ d0)), np.cross(d0, R3(p0 - d0 * (p0 @ d0)))], 1); B = np.stack([d, p, np.cross(d, p)], 1); s.setg(w, B @ A.T)
        ax = R3(np.cross(d0, p0)); cu = curl if isinstance(curl, (list, tuple)) else [curl] * 4
        for n in range(2, 6):
            for q in (1, 2, 3): s.L[BI[f"finger{n}-{q}.{sd}"]] = rot(ax, cu[n - 2] * (1.0 if q < 3 else .7))
        for q in (2, 3): s.L[BI[f"finger1-{q}.{sd}"]] = rot(ax, thumb)
        s.fk(); return s.at(w) + d * .9, d, p
    def skin(s, V, w):
        out = np.zeros_like(V);
        for i in range(len(BN)):
            m = w[:, i] > 1e-5
            if m.any(): out[m] += w[m, i][:, None] * ((V[m] - s.J[i]) @ s.G[i].T + s.P[i])
        return out

def box(c, sz, R=None, part=PROP, col=(20, 21, 24), bev=.12):
    """a box with a real chamfer, so edges catch the light"""
    h = np.array(sz) / 2; b = min(h) * bev * 2; P = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            for sz_ in (-1, 1):
                g = np.array([sx, sy, sz_]); P += [g * (h - [0, b, b]), g * (h - [b, 0, b]), g * (h - [b, b, 0])]
    P = np.array(P); from scipy.spatial import ConvexHull; H = ConvexHull(P); F = H.simplices.copy(); cen = P.mean(0)
    for i, t in enumerate(F):
        if np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]]) @ (P[t].mean(0) - cen) < 0: F[i] = t[::-1]
    V = (P @ (R.T if R is not None else np.eye(3))) + np.asarray(c); return V, F, part, col
def cyl(a, b, r0, r1=None, n=18, part=PROP, col=(18, 18, 20)):
    a, b = np.asarray(a, float), np.asarray(b, float); r1 = r0 if r1 is None else r1; d = R3(b - a); x = R3(np.cross(d, [0, 1, 0] if abs(d[1]) < .9 else [1, 0, 0])); y = np.cross(d, x); V, F = [], []
    for k, (p, r) in enumerate(((a, r0), (b, r1))):
        for i in range(n): t = 2 * math.pi * i / n; V.append(p + r * (math.cos(t) * x + math.sin(t) * y))
    V += [a, b]
    for i in range(n): j = (i + 1) % n; F += [(i, n + i, j), (j, n + i, n + j), (2 * n, i, j), (2 * n + 1, n + j, n + i)]
    V = np.array(V); F = np.array(F); c = (a + b) / 2
    for i, t in enumerate(F):
        if np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]]) @ (V[t].mean(0) - c) < 0: F[i] = t[::-1]
    return V, F, part, col
def frame(d, up):   # columns: right, up, forward(d)
    d = R3(np.asarray(d, float)); u = np.asarray(up, float); u = R3(u - d * (u @ d)); return np.stack([np.cross(u, d), u, d], 1)

# ------------------------------------------------------------------ the poses (decimetres, facing +z)
SEAT = 4.55
def sit(P, lean=8, feet=((1.35, 4.3), (-1.35, 4.2)), knees=(1.0, -1.0), cross=False, up=0):
    hip = (P.at("upperleg01.L") + P.at("upperleg01.R")) / 2; P.move = np.array([-hip[0], SEAT + .92 + up - hip[1], -hip[2]]); P.fk()
    for b in ("spine05", "spine04", "spine03"): P.turn(b, ((1, 0, 0), lean / 3))
    for sd, ft, kn in (("L", feet[0], knees[0]), ("R", feet[1], knees[1])):
        if cross and sd == "L": P.limb("upperleg01.L", "lowerleg01.L", "foot.L", (-1.9, 4.4, 6.0), (-.45, 1, .5), (0, 0, -1), "upperleg02.L"); P.setg("foot.L", rot((1, 0, 0), 35) @ rot((0, 0, 1), 12)); continue
        P.limb("upperleg01." + sd, "lowerleg01." + sd, "foot." + sd, (ft[0], .82, ft[1]), (kn * .28, 1, .55), (0, 0, -1), "upperleg02." + sd); P.setg("foot." + sd, rot((0, 1, 0), kn * 12))
def arm(P, sd, to, pole, clav=0):
    if clav: P.turn("clavicle." + sd, ((0, 0, 1), clav * (1 if sd == "L" else -1)))
    P.limb("upperarm01." + sd, "lowerarm01." + sd, "wrist." + sd, to, pole, (0, 0, 1), "upperarm02." + sd)
def nod(P, x=0, y=0, z=0):
    for b, k in (("neck01", .3), ("neck03", .3), ("head", .4)): P.turn(b, ((1, 0, 0), x * k), ((0, 1, 0), y * k), ((0, 0, 1), z * k))
X = lambda P: P.at("spine01")
def laptop(c, tilt=108, yaw=0, w=3.1):
    R = rot((0, 1, 0), yaw); c = np.asarray(c, float); S = rot((1, 0, 0), -(tilt - 90)); hinge = c + R @ np.array([0, .1, 1.05]); up = R @ S @ np.array([0, 1, 0]); cc = hinge + up * 1.05; RR = R @ S
    return [box(c, (w, .16, 2.15), R, METAL, (70, 72, 76), .2), box(cc, (w, 2.1, .1), RR, METAL, (74, 76, 80), .2), box(cc - RR @ np.array([0, 0, .06]), (w * .95, 1.95, .02), RR, SCREEN, (150, 190, 235), .1)]
def pose_type(P):
    sit(P, 12, cross=False); nod(P, 24); k = (P.at("lowerleg01.L") + P.at("lowerleg01.R")) / 2; c = k + np.array([0, 1.02, -1.75]); pr = laptop(c)
    for sd, s_ in (("L", 1), ("R", -1)): arm(P, sd, c + np.array([.62 * s_, .82, -1.35]), (s_ * .75, -1, -.5)); P.hand(sd, (-.22 * s_, -.18, 1), (0, -1, -.1), 24)
    return pr
def pose_look_laptop(P):      # laptop open, but he is looking up at the table
    pr = pose_type(P); nod(P, -26, 6); return pr
def pose_raise(P):
    sit(P, 6, ((1.6, 4.5), (-1.3, 3.6))); nod(P, -6, 0, 4); arm(P, "R", P.at("upperarm01.R") + np.array([-.75, 4.35, 1.25]), (-1, .1, .35), 14); w, d, p = P.hand("R", (.05, 1, .12), (.15, 0, 1), [6, 9, 14, 20], 6)
    kn = P.at("lowerleg01.L"); arm(P, "L", kn + np.array([-.6, .95, -1.5]), (1, -.6, -.4)); w, d, p = P.hand("L", (-.45, -.25, 1), (0, -1, 0), 14); return [box(kn + np.array([-.9, .75, -1.0]), (1.5, .12, 2.1), rot((0, 1, 0), -14), PROP, (196, 190, 176))]
def pose_raise_pen(P):
    sit(P, 16, ((1.2, 3.4), (-1.6, 4.6))); nod(P, -14, -6, -3); arm(P, "L", P.at("upperarm01.L") + np.array([.95, 3.7, 1.9]), (1, .1, .2), 14); w, d, p = P.hand("L", (-.12, 1, .22), (-.1, -.2, 1), [5, 8, 15, 24], 14); pr = []
    kn = P.at("lowerleg01.R"); arm(P, "R", kn + np.array([.5, .9, -1.4]), (-1, -.6, -.4)); P.hand("R", (.4, -.25, 1), (0, -1, 0), 16); return pr
def pose_phone(P):            # holds a phone up to film
    sit(P, 4, ((1.5, 4.6), (-1.4, 4.4))); nod(P, -3); c = P.at("head") + np.array([-.35, -.35, 3.6]); arm(P, "R", c + np.array([-.35, -1.0, -.35]), (-.8, -1, -.1)); P.hand("R", (.18, 1, .25), (.25, .1, -1), [52, 55, 58, 60], 24)
    arm(P, "L", c + np.array([.6, -1.05, -.35]), (.8, -1, -.1)); P.hand("L", (-.18, 1, .25), (-.25, .1, -1), [52, 55, 58, 60], 24); R = rot((1, 0, 0), -4); return [box(c, (.78, 1.6, .1), R, PROP, (16, 17, 19), .3), box(c + R @ np.array([0, 0, -.06]), (.72, 1.5, .02), R, SCREEN, (205, 190, 170))]
def pose_write(P, cross=True):
    sit(P, 14, ((1.35, 4.3), (-1.0, 4.4)), cross=cross); nod(P, 20, -4); k = P.at("lowerleg01.L"); c = k + np.array([-.1, .95, -1.55]); R = rot((0, 1, 0), 14) @ rot((1, 0, 0), 14)
    arm(P, "L", c + np.array([.85, .05, -1.05]), (1, -.7, -.5)); P.hand("L", (-.45, -.05, 1), (-.3, .9, 0), 32); arm(P, "R", c + np.array([-.75, .72, -.95]), (-1, -.5, -.6)); w, d, p = P.hand("R", (.45, -.25, 1), (.5, -1, 0), [46, 52, 58, 60], 24)
    return [box(c, (1.55, .12, 2.2), R, PROP, (205, 200, 188)), cyl(w + d * .55 + p * .25, w - d * .25 - p * .95 + np.array([0, .9, 0]), .04, .035, 10, PROP, (20, 20, 24))]
def pose_fold(P):             # arms folded, not convinced
    sit(P, -5, ((2.0, 5.2), (-1.7, 5.4)), (1.4, -1.4)); nod(P, 4, 8, 5); ch = X(P); arm(P, "L", ch + np.array([-1.05, -1.35, 1.75]), (1, -.75, .25)); P.hand("L", (-1, .15, -.25), (0, -.2, -1), 30); arm(P, "R", ch + np.array([1.05, -1.62, 1.95]), (-1, -.75, .25)); P.hand("R", (1, .3, -.35), (0, .1, -1), 30); return []
def pose_chin(P):             # forward, chin on hand
    sit(P, 26, ((1.7, 3.6), (-1.6, 3.9)), (1.3, -1.3)); nod(P, -18, -5, -4); h = P.at("head"); kL, kR = P.at("lowerleg01.L"), P.at("lowerleg01.R"); arm(P, "R", h + np.array([-.35, -1.75, 1.0]), (-.6, -1, .3)); P.hand("R", (.12, 1, .1), (.2, .1, -1), [62, 66, 70, 72], 20)
    arm(P, "L", kL + np.array([-1.5, .85, -1.0]), (1, -.3, .1)); P.hand("L", (-1, -.1, .3), (0, -1, 0), 26); return []
def pose_recorder(P):         # leans in and holds a recorder out
    sit(P, 20, ((1.3, 3.4), (-1.5, 4.4))); nod(P, -14, 5); s_ = P.at("upperarm01.R"); arm(P, "R", s_ + np.array([.35, -.35, 4.6]), (-1, -.7, 0)); w, d, p = P.hand("R", (.05, .3, 1), (.9, -.1, 0), [58, 62, 66, 66], 26)
    arm(P, "L", P.at("lowerleg01.L") + np.array([-.4, .9, -1.3]), (1, -.6, -.2)); P.hand("L", (-.3, -.25, 1), (0, -1, 0), 18); return [box(w + d * .35 + p * .3, (.34, .22, 1.35), frame(d, (0, 1, 0)), PROP, (24, 25, 28), .3), cyl(w + d * 1.0 + p * .3, w + d * 1.35 + p * .3, .17, .15, 12, METAL, (90, 92, 96))]
def stand(P, lean=0, wide=1.0, knees=0):
    P.move = np.array([0, -knees, 0]); P.fk(); fl = {sd: P.at("foot." + sd) for sd in "LR"}
    for b in ("spine05", "spine04", "spine03"): P.turn(b, ((1, 0, 0), lean / 3))
    for sd, k in (("L", 1), ("R", -1)): P.limb("upperleg01." + sd, "lowerleg01." + sd, "foot." + sd, (fl[sd][0] * wide, fl[sd][1] + knees, fl[sd][2] + .5 * k), (k * .15, 0, 1), (0, 0, -1), "upperleg02." + sd); P.setg("foot." + sd, rot((0, 1, 0), k * 14))
def base_y(P): return P.J[BI["foot.L"]][1]
def pose_operator(P):         # at the TV camera: one hand on the pan bar, eye to the finder
    stand(P, 10, 1.5, .25); nod(P, 6, -10, -6); h = P.at("head"); arm(P, "R", h + np.array([-1.7, -4.3, 3.4]), (-1, -.6, -.2)); P.hand("R", (.15, -.3, 1), (.6, -.8, 0), [60, 62, 64, 64], 30); arm(P, "L", h + np.array([1.2, -.9, 3.6]), (1, -1, 0)); P.hand("L", (-.3, .25, 1), (-.9, -.2, 0), [40, 44, 48, 50], 20); return []
def dslr(c, d=(0, 0, 1)):
    F = frame(d, (0, 1, 0)); c = np.asarray(c, float); f = F[:, 2]; u = F[:, 1]; return [box(c, (1.45, 1.0, .7), F, PROP, (17, 17, 19), .3), box(c + u * .62, (.62, .42, .62), F, PROP, (17, 17, 19), .35), cyl(c + f * .3, c + f * 1.35, .42, .45, 22, PROP, (15, 15, 17)), cyl(c + f * 1.35, c + f * 2.3, .5, .55, 22, PROP, (15, 15, 17)), box(c + u * 1.12 + f * .1, (.75, .55, .7), F, PROP, (22, 22, 25), .3)]
def cam_hands(P, c, up=0):
    arm(P, "R", c + np.array([-1.05, -.55, -.55]), (-.7, -1, 0)); P.hand("R", (.35, .75, .7), (.9, 0, .1), [46, 50, 54, 56], 20); arm(P, "L", c + np.array([.35, -1.05, .35]), (.7, -1, 0)); P.hand("L", (-.2, .35, 1), (-.1, 1, 0), [40, 44, 48, 50], 20)
def pose_photo_kneel(P):
    hip = (P.at("upperleg01.L") + P.at("upperleg01.R")) / 2; P.move = np.array([-hip[0], 4.0 - hip[1], -hip[2]]); P.fk()
    for b in ("spine05", "spine04", "spine03"): P.turn(b, ((1, 0, 0), 5))
    P.limb("upperleg01.L", "lowerleg01.L", "foot.L", (1.3, .82, 3.4), (.2, 1, .7), (0, 0, -1), "upperleg02.L"); P.limb("upperleg01.R", "lowerleg01.R", "foot.R", (-1.1, .95, -3.2), (-.15, -.45, 1), (0, 0, -1), "upperleg02.R"); P.setg("foot.R", rot((1, 0, 0), 62)); nod(P, -8, 0, -5); h = P.at("head"); c = h + np.array([-.18, .62, 2.35]); cam_hands(P, c); return dslr(c, (0, .12, 1))
def pose_photo_stand(P):
    stand(P, 6, 1.35, .15); nod(P, 3, 0, 5); h = P.at("head"); c = h + np.array([.12, .62, 2.35]); cam_hands(P, c); return dslr(c, (0, -.03, 1))
def pose_officer(P):          # press officer by the wall, folder held in front
    stand(P, -2, 1.05); nod(P, 3, 10); ch = X(P); arm(P, "L", ch + np.array([.15, -2.5, 1.75]), (1, -.6, -.3)); P.hand("L", (-1, -.15, .1), (0, .2, -1), 34); arm(P, "R", ch + np.array([-.05, -2.05, 1.95]), (-1, -.6, -.3)); P.hand("R", (1, -.1, .05), (0, .2, -1), 34); return [box(ch + np.array([0, -1.9, 1.62]), (2.2, 3.0, .16), rot((1, 0, 0), -6), PROP, (32, 34, 40))]
def pose_manager(P):          # forearms on the table, hands together, leaning into the microphones
    sit(P, 15, ((1.2, 3.3), (-1.3, 3.0))); nod(P, -9, 0, 0); ch = X(P); y = 7.95; arm(P, "L", (.72, y, 4.0), (1, -.35, -.15), 3); P.hand("L", (-.92, .05, .5), (-.1, -.65, -.6), [26, 30, 34, 36], 10); arm(P, "R", (-.72, y + .06, 4.05), (-1, -.35, -.15), 3); P.hand("R", (.92, .08, .42), (.1, -.55, -.7), [32, 36, 40, 42], 10); return []
def pose_manager2(P):         # one hand open, making a point
    sit(P, 10, ((1.2, 3.3), (-1.3, 3.0))); nod(P, -6, -14, 3); y = 7.95; arm(P, "L", (1.15, y, 4.1), (1, -.35, -.15), 3); P.hand("L", (-.85, .02, .5), (0, -1, 0), 14); arm(P, "R", (-2.0, y + 1.55, 4.3), (-1, -.7, -.1), 3); P.hand("R", (-.15, .75, .75), (.85, .45, .1), [10, 14, 20, 26], 4); return []

SUIT, SHIRT, STRIPE, JACK, TIE = "outfit/male_elegantsuit01/male_elegantsuit01.mhclo", "outfit/male_casualsuit01/male_casualsuit01.mhclo", "outfit/male_casualsuit03/male_casualsuit03.mhclo", "outfit/male_casualsuit05/male_casualsuit05.mhclo", "outfit/toigo_male_suit_tie_and_jacket/toigo_male_suit_tie_and_jacket.mhclo"
LS, FSKIRT, FTEE = "outfit/male_casualsuit02/male_casualsuit02.mhclo", "dress/female_elegantsuit01/female_elegantsuit01.mhclo", "outfit/female_casualsuit01/female_casualsuit01.mhclo"
H = lambda n: f"hair/{n}/{n}.mhclo"; S_ = lambda n: f"shoes/shoes0{n}/shoes0{n}.mhclo"
#      name          body                                                             clothes            hair          pose               triangles
CAST = [("type_m", dict(eth="caucasian", old=.35), [JACK, S_(2)], H("short02"), pose_type, 5200), ("raise_f", dict(sex="female", eth="african"), [JACK, S_(2)], H("bob02"), pose_raise, 5200), ("phone_m", dict(eth="asian", wt="average"), [SHIRT, S_(2)], H("short01"), pose_phone, 5200),
        ("write_f", dict(sex="female", old=.3), [SUIT, S_(2)], H("ponytail01"), pose_write, 5200), ("fold_m", dict(old=.75, wt="max", mus="average"), [TIE, S_(2)], H("short04"), pose_fold, 5200), ("chin_m", dict(eth="african", old=.2), [SHIRT, S_(2)], H("short04"), pose_chin, 5000), ("look_f", dict(sex="female", eth="asian"), [FTEE, S_(2)], H("long01"), pose_look_laptop, 5200),
        ("rec_m", dict(old=.55, wt="average"), [SUIT, S_(2)], H("short03"), pose_recorder, 5200), ("raise_m", dict(old=.8, wt="average"), [JACK, S_(2)], H("short02"), pose_raise_pen, 5200), ("operator", dict(tall=.3), [LS, S_(2)], H("short01"), pose_operator, 5000), ("kneel", dict(eth="caucasian"), [JACK, S_(2)], H("short01"), pose_photo_kneel, 5400),
        ("photo_f", dict(sex="female"), [LS, S_(2)], H("ponytail01"), pose_photo_stand, 5200), ("officer", dict(sex="female", old=.2), [SUIT, S_(2)], H("bob01"), pose_officer, 5200), ("manager", dict(old=.45), [SUIT, S_(2)], H("short02"), pose_manager, 15000), ("manager2", dict(old=.45), [SUIT, S_(2)], H("short02"), pose_manager2, 15000)]

def texcol(im, uv, blur, cut):
    A = np.asarray(im.resize((512, 512), Image.LANCZOS).filter(ImageFilter.GaussianBlur(blur)), float); x = np.clip((uv[:, 0] % 1) * 511, 0, 511).astype(int); y = np.clip((1 - uv[:, 1] % 1) * 511, 0, 511).astype(int); return A[y, x]
def weld(V, F, *att):
    k = np.round(V * 2000).astype(np.int64); _, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); inv = inv.reshape(-1); F = inv[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; return (V[i], F) + tuple(a[i] for a in att)
def normals(V, F):
    n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); N = np.zeros_like(V)
    for k in range(3): np.add.at(N, F[:, k], n)
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-12)

if njit:
    @njit(cache=False)
    def zbuf(P, F, res):
        Z = np.full((res, res), -1e9)
        for t in range(F.shape[0]):
            a, b, c = P[F[t, 0]], P[F[t, 1]], P[F[t, 2]]; x0 = max(0, int(min(a[0], b[0], c[0]))); x1 = min(res - 1, int(max(a[0], b[0], c[0])) + 1); y0 = max(0, int(min(a[1], b[1], c[1]))); y1 = min(res - 1, int(max(a[1], b[1], c[1])) + 1); A = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
            if abs(A) < 1e-9: continue
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    u = ((b[0] - x) * (c[1] - y) - (c[0] - x) * (b[1] - y)) / A; v = ((c[0] - x) * (a[1] - y) - (a[0] - x) * (c[1] - y)) / A; w = 1 - u - v
                    if u >= -.001 and v >= -.001 and w >= -.001:
                        z = u * a[2] + v * b[2] + w * c[2]
                        if z > Z[y, x]: Z[y, x] = z
        return Z
def occl(V, N, F, dirs=72, res=256):
    if not njit: return np.ones(len(V))
    A, W_ = np.zeros(len(V)), np.zeros(len(V)) + 1e-6; g = (1 + 5 ** .5) / 2; r = np.linalg.norm(V - V.mean(0), axis=1).max() * 1.02; c = V.mean(0)
    for i in range(dirs):
        z = 1 - (i + .5) / dirs * 1.5; t = 2 * math.pi * i / g; q = math.sqrt(max(0, 1 - z * z)); d = np.array([q * math.cos(t), z, q * math.sin(t)]); x = R3(np.cross([0, 1, 0] if abs(d[1]) < .95 else [1, 0, 0], d)); y = np.cross(d, x); P = np.stack([(V - c) @ x, (V - c) @ y, (V - c) @ d], 1); P[:, :2] = (P[:, :2] / r * .5 + .5) * (res - 1); Z = zbuf(P, F.astype(np.int64), res)
        nd = np.clip(N @ d, 0, 1); px = np.clip(P[:, 0].round().astype(int), 0, res - 1); py = np.clip(P[:, 1].round().astype(int), 0, res - 1); vis = P[:, 2] > Z[py, px] - .16; A += nd * vis; W_ += nd
    return A / W_

os.makedirs(OUT, exist_ok=True); blob = bytearray(); META = []; only = set(sys.argv[4].split(",")) if len(sys.argv) > 4 else None
for name, bd, clothes, hair, pose, tris in CAST:
    if only and name not in only: continue
    V = body(**bd); hide, parts = set(), []          # parts: V, F, colour, part id, weights
    for path in clothes + [hair]:
        cv, cf, uv, w, dele, im = wear(path, V); hide |= set(dele); isH, isS = path.startswith("hair"), path.startswith("shoes"); vi = np.zeros(len(cv), int); vi[cf[..., 0].reshape(-1)] = cf[..., 1].reshape(-1)
        col = texcol(im, uv[vi], 9 if "casual" in path else 1.2, isH) if im is not None else np.full((len(cv), 4), 128.)
        F = cf[..., 0]
        if isH and im is not None: a = texcol(im, uv[vi], .8, True)[:, 3]; F = F[(a[F].mean(1) > 95)]
        c3 = col[:, :3].copy()
        if isS: c3 = np.clip(c3.mean(1), 20, 70)[:, None] * np.array([[.62, .56, .52]])      # plain dark leather
        if not isH and not isS:      # tops become a grey with their folds and stripes, tinted later; jeans keep their denim; the shirt print goes
            r_, b_ = c3[:, 0] + 1, c3[:, 2] + 1; waist = cv[:, 1] < V[SK["joints"][SK["bones"]["spine04"]["head"]]].mean(0)[1]; jk, tee, sh = "suit05" in path, "suit02" in path or "female_casualsuit01" in path, "male_casualsuit01/" in path
            low = (b_ / r_ > 1.2) & waist if jk else waist & (b_ / r_ < 2.7) & (r_ > 40) if tee else waist & (cv[:, 1] < np.median(cv[waist][:, 1]) + 3.2) if sh else np.zeros(len(c3), bool); up_ = ~low; lum = c3 @ np.array([.3, .55, .15])
            if tee: lum[up_] = np.clip(lum[up_], np.percentile(lum[up_], 5), np.percentile(lum[up_], 45))
            if jk or tee or sh: c3[up_] = np.clip(lum[up_] / (np.median(lum[up_]) + 1e-6) * 165, 40, 235)[:, None]
            c3 = np.concatenate([c3, low[:, None] * 1.], 1)
        parts.append((cv, F, c3, HAIR if isH else SHOE if isS else CLOTH, w))
    bf = BF[..., 0]; keep = np.array([g == "body" for g in BG]) & ~np.isin(bf, list(hide)).any(1); parts.insert(0, (V, bf[keep], np.tile([205., 160., 135.], (len(V), 1)), SKIN, BW)); ey = np.array([g in ("helper-l-eye", "helper-r-eye") for g in BG]); parts.append((V, bf[ey], np.tile([60., 48., 42.], (len(V), 1)), EYE, BW))
    P = Pose(V); props = pose(P); aV, aF, aC, aP, aW, n = [], [], [], [], [], 0; total = sum(len(F) for _, F, _, _, _ in parts); budget = tris - sum(len(q[1]) for q in props)
    for pv, F, col, pid, w in parts:
        sv = P.skin(pv, w); used = np.unique(F); mp = np.zeros(len(sv), int); mp[used] = np.arange(len(used)); sv, F, col, w = sv[used], mp[F], col[used], w[used]; sv, F, col, w = weld(sv, F, col, w)
        share = max(120, int(budget * len(F) / total * (1.25 if pid == HAIR else .8 if pid == SKIN else 1)))
        if len(F) > share:
            nv, nf = fast_simplification.simplify(sv.astype(np.float32), F.astype(np.int32), target_count=share, agg=4); i = cKDTree(sv).query(nv)[1]; N0 = normals(sv, F)[i]; sv, F, col, w = nv.astype(float), nf, col[i], w[i]
        aV.append(sv); aF.append(F + n); aC.append(col[:, :3]); aP.append(np.where(col[:, 3] > .5, LOWER, pid) if col.shape[1] > 3 else np.full(len(sv), pid)); aW.append(w); n += len(sv)
    hd = np.zeros(len(BN)); hd[[i for i, b in enumerate(BN) if b == "head" or b.startswith("neck0")]] = 1
    for i in range(len(BN)):
        q = i
        while q >= 0:
            if BN[q] == "head": hd[i] = 1; break
            q = PAR[q]
    hd[BI["neck01"]] = .3; hd[BI["neck02"]] = .6; up = np.zeros(len(BN))
    for i in range(len(BN)):
        q = i
        while q >= 0:
            if BN[q] == "spine03": up[i] = 1; break
            q = PAR[q]
    up[BI["spine04"]] = .5; ar = {sd: np.array([1. if any(BN[i].startswith(k) and BN[i].endswith("." + sd) for k in ("lowerarm", "wrist", "finger", "metacarpal")) else .4 if BN[i].startswith("upperarm02." + sd) else 0. for i in range(len(BN))]) for sd in "LR"}
    raised = "R" if P.at("wrist.R")[1] > P.at("wrist.L")[1] else "L"
    aH = [w @ hd for w in aW]; aU = [w @ up for w in aW]; aA = [w @ ar[raised] for w in aW]
    for pv, pf, pid, col in props:
        near = min(np.linalg.norm(pv.mean(0) - P.at("wrist." + raised)), 9); aV.append(pv); aF.append(pf + n); aC.append(np.tile(np.array(col, float), (len(pv), 1))); aP.append(np.full(len(pv), pid)); up_ = pv.mean(0)[1] > 7.2; aH.append(np.zeros(len(pv))); aU.append(np.full(len(pv), 1. if up_ else 0.)); aA.append(np.full(len(pv), 1. if near < 1.9 and up_ else 0.)); n += len(pv)
    V_, F_ = np.concatenate(aV), np.concatenate(aF); C_, P_ = np.concatenate(aC), np.concatenate(aP); fl = V_[:, 1].min(); V_[:, 1] -= fl if name in ("operator", "photo_f", "officer", "kneel") else 0
    N_ = normals(V_, F_); isp = P_ >= PROP                        # props are flat-shaded: split their corners
    keepT = ~isp[F_].all(1); pF = F_[~keepT]; base = len(V_); fv = V_[pF].reshape(-1, 3); fn = np.repeat(np.cross(V_[pF[:, 1]] - V_[pF[:, 0]], V_[pF[:, 2]] - V_[pF[:, 0]]), 3, 0) if len(pF) else np.zeros((0, 3)); fn = fn / (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12)
    H_, U_, A_ = map(np.concatenate, (aH, aU, aA)); idx = pF.reshape(-1); V2 = np.concatenate([V_, fv]); N2 = np.concatenate([N_, fn]); C2 = np.concatenate([C_, C_[idx]]); P2 = np.concatenate([P_, P_[idx]]); H2, U2, A2 = (np.concatenate([q, q[idx]]) for q in (H_, U_, A_)); F2 = np.concatenate([F_[keepT], np.arange(len(fv)).reshape(-1, 3) + base])
    u = np.unique(F2); mp = np.zeros(len(V2), int); mp[u] = np.arange(len(u)); V2, N2, C2, P2, H2, U2, A2 = (q[u] for q in (V2, N2, C2, P2, H2, U2, A2)); F2 = mp[F2]
    AO = occl(V2, N2, F2); V2 = V2 * .1; lo, hi = V2.min(0), V2.max(0); q = np.round((V2 - lo) / (hi - lo) * 65535).astype("<u2"); nb = np.round(N2 * 127).astype(np.int8); off = len(blob)
    rec = np.zeros(len(V2), dtype=[("p", "<u2", 4), ("n", "i1", 4), ("c", "u1", 4), ("w", "u1", 4)]); rec["p"][:, :3] = q; rec["n"][:, :3] = nb; rec["c"][:, :3] = np.clip(C2, 0, 255).astype(np.uint8); rec["c"][:, 3] = P2 * 32; rec["w"][:, 0] = np.clip(H2 * 255, 0, 255); rec["w"][:, 1] = np.clip(U2 * 255, 0, 255); rec["w"][:, 2] = np.clip(A2 * 255, 0, 255); rec["w"][:, 3] = np.clip(AO * 255, 0, 255)
    blob += b"".join(rec[k].tobytes() for k in "pncw"); io = len(blob); ib = F2.astype("<u2").reshape(-1).tobytes(); blob += ib + b"\0" * (-len(ib) % 4)
    J = lambda b: [round(float(x) * .1, 4) for x in P.at(b) - (np.array([0, fl, 0]) if name in ("operator", "photo_f", "officer", "kneel") else 0)]
    META.append(dict(name=name, v=len(V2), i=int(F2.size), off=off, ioff=io, lo=[round(float(x), 5) for x in lo], hi=[round(float(x), 5) for x in hi], neck=J("neck02"), hip=J("spine04"), arm=J("lowerarm01." + raised), head=J("head"), side=raised, scr=[round(float(x) * .1, 4) for x in (scrs[0] - np.array([0, fl if name in ("operator", "photo_f", "officer", "kneel") else 0, 0]))] if (scrs := [q[0].mean(0) for q in props if q[2] == SCREEN]) else None)); print(name, len(V2), "verts", len(F2), "tris", "AO %.2f" % AO.mean(), flush=True)
    if os.environ.get("NPZ"): np.savez(os.path.join(os.environ["NPZ"], name + ".npz"), V=V2, N=N2, C=C2, P=P2, F=F2, AO=AO)
if not only:
    open(os.path.join(OUT, "people.bin"), "wb").write(blob); json.dump(dict(stride=20, people=META), open(os.path.join(OUT, "people.json"), "w"), separators=(",", ":")); print("people.bin", len(blob) // 1024, "KB")
