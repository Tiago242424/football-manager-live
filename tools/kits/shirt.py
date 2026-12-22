"""Cut, sew and drape the shirt (crew, V and wrap necklines). Lengths in metres; the pattern is a men's M/L match shirt."""
import sys, os, pickle, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import Body, sdf
from cloth import *
H = float(os.environ.get("EDGE", ".0095")); OUT = os.environ.get("KOUT", "/home/claude/ui-library/kits/bake"); os.makedirs(OUT, exist_ok=True); HPS = 1.545; ZC = .030
cm = lambda *p: np.array(p, float) / 100

def halfshape(front, neck):
    """right half (x >= 0) as named boundary runs, going round: neckline from the centre up to the shoulder, shoulder, armhole, side, hem back to the centre"""
    nw, sh = 8.9, (22.6, -4.4); ua = (26.6, -25.5)
    if not front: nl = bez((0, -2.4), (4.6, -2.4), (7.6, -1.7), (nw, 0))
    elif neck == "crew": nl = bez((0, -9.2), (4.9, -9.2), (8.3, -5.6), (nw, 0))
    else: d = -15.2 if neck == "v" else -16.4; nl = np.r_[bez((0, d), (3.0, d + 4.6), (7.0, -7.4), (nw, 0))]
    ins = 19.6 if front else 20.6; ah = bez(sh, (ins + .4, -11), (ins - .2, -21.5), ua)
    side = bez(ua, (25.9, -36), (24.6, -48), (25.1, -72.0)); hem = bez((25.1, -72.0), (18, -72.9 if front else -73.9), (9, -73.4 if front else -75.4), (0, -73.4 if front else -75.4))
    return dict(neck=nl / 100, shoulder=np.array([(nw, 0), sh]) / 100, armhole=ah / 100, side=side / 100, hem=hem / 100)

def panel(front, neck, N):
    R = halfshape(front, neck); runs = [(k, resample(R[k], N[k])) for k in ("neck", "shoulder", "armhole", "side", "hem")]; right = np.concatenate([p[:-1] for _, p in runs])   # centre neck ... hem centre (exclusive)
    last = runs[-1][1][-1:]; left = right[1:][::-1] * [-1, 1]; poly = np.r_[right, last, left]; P, T = triangulate(poly[::-1], H); n = len(poly); ix = {}; o = 0; back = lambda i: n - 1 - i   # the outline is stored turned round
    for k, p in runs: m = len(p); ix[k + "R"] = np.array([back(o + i) for i in range(m)]); ix[k + "L"] = np.array([back((n - (o + i)) % n) for i in range(m)]); o += m - 1
    return P, T, ix

def sleeve(la, lb, N):
    """la, lb: armhole lengths front and back. The cap is a bell whose half length matches the armhole; the front half is +x"""
    wb, wh, L = 20.2, 17.4, 23.5; tot = (la + lb) * 50
    def cap(h): return np.r_[bez((-wb, -h), (-wb + 7.4, -h + .6), (-8.8, 0), (0, 0)), bez((0, 0), (8.8, 0), (wb - 7.4, -h + .6), (wb, -h))[1:]]
    lo, hi = 4, 22
    for _ in range(40): h = (lo + hi) / 2; lo, hi = (h, hi) if arc(cap(h))[-1] / 2 < tot else (lo, h)
    C = cap(h); k = len(C) // 2; Cb = resample(C[:k + 1] / 100, N["armhole"]); Cf = resample(C[k:] / 100, N["armhole"]); under = resample(np.array([(wb, -h), (wh, -L)]) / 100, N["under"]); hem = resample(bez((wh, -L), (wh / 3, -L + .5), (-wh / 3, -L + .5), (-wh, -L)) / 100, N["cuff"])
    poly = np.r_[Cb[:-1], Cf[:-1], under[:-1], hem[:-1], (under * [-1, 1])[::-1][:-1]]; P, T = triangulate(poly[::-1], H); n = len(poly); a = N["armhole"]; bk = lambda i: n - 1 - (i % n); o = 2 * a
    ix = dict(capB=np.array([bk(a - i) for i in range(a + 1)]), capF=np.array([bk(a + i) for i in range(a + 1)]), underF=np.array([bk(o + i) for i in range(N["under"] + 1)]), underB=np.array([bk(n - i) for i in range(N["under"] + 1)]), hem=np.array([bk(o + N["under"] + i) for i in range(N["cuff"] + 1)])); return P, T, ix, h / 100

def sew(neck):
    F0, B0 = halfshape(True, neck), halfshape(False, neck); n = lambda L: max(2, int(round(L / H))); la, lb = arc(F0["armhole"])[-1], arc(B0["armhole"])[-1]
    N = dict(neck=n(arc(F0["neck"])[-1]), shoulder=n(arc(F0["shoulder"])[-1]), armhole=n((la + lb) / 2), side=n(arc(F0["side"])[-1]), hem=n(arc(F0["hem"])[-1]), under=n(.115), cuff=n(.34)); Nb = dict(N, neck=n(arc(B0["neck"])[-1]))
    G = Garment(); fP, fT, fi = panel(True, neck, N); bP, bT, bi = panel(False, neck, Nb)
    def place(P, z): X = np.c_[P[:, 0], P[:, 1] + HPS + .03, np.full(len(P), z)]; X[:, 2] += -np.sign(z) * .035 * np.clip(abs(P[:, 0]) / .26, 0, 1) ** 2; return X
    of = G.add("front", fP, fT, place(fP, ZC + .150)); ob = G.add("back", bP * [1, 1], bT[:, ::-1], place(bP, ZC - .150))
    for sd in "RL":
        for k in ("shoulder", "side"): G.weld(fi[k + sd] + of, bi[k + sd] + ob)
    sP, sT, si, ch = sleeve(la, lb, N)
    for sd, sx in (("R", 1), ("L", -1)):       # R here is +x, the wearer's left arm
        ang = np.radians(45); ax = np.array([np.sin(ang) * sx, -np.cos(ang), 0]); top = np.array([.215 * sx, 1.505, ZC - .01]); up = np.array([np.cos(ang) * sx, np.sin(ang), 0]); r = .074
        ph = sP[:, 0] / .202 * np.pi * .98; X = top[None] - up * r + ax[None] * (-sP[:, 1] - .02)[:, None] + up[None] * (np.cos(ph) * r)[:, None] + np.array([0, 0, 1.])[None] * (np.sin(ph) * r)[:, None]
        os_ = G.add("sleeve" + sd, sP, sT[:, ::-1] if sx > 0 else sT, X); G.weld(fi["armhole" + sd] + of, si["capF"] + os_); G.weld(bi["armhole" + sd] + ob, si["capB"] + os_); G.weld(si["underF"] + os_, si["underB"] + os_)
    # rib collar: a ring sewn to the neckline, a little shorter than it, so that it stands and hugs the neck
    ring = np.r_[fi["neckR"][:-1] + of, bi["neckR"][::-1][:-1] + ob, bi["neckL"][:-1] + ob, fi["neckL"][::-1][:-1] + of]; m = len(ring); U = np.concatenate([fP, bP]); seg = []
    allP = {**{i + of: fP[i] for i in range(len(fP))}, **{i + ob: bP[i] for i in range(len(bP))}}; pt = np.array([allP[i] for i in ring]); sl = np.linalg.norm(np.roll(pt, -1, 0) - pt, axis=1); sl[sl > 3 * H] = H; s0 = np.r_[0, np.cumsum(sl)]
    rows, wid = 3, (.021 if neck != "wrap" else .024); P = np.array([[s0[i] * (.93 - .05 * j / rows), wid * j / rows] for j in range(rows + 1) for i in range(m + 1)]); T = []
    for j in range(rows):
        for i in range(m): a, b, c, d = j * (m + 1) + i, j * (m + 1) + i + 1, (j + 1) * (m + 1) + i, (j + 1) * (m + 1) + i + 1; T += [(a, b, d), (a, d, c)]
    base = np.concatenate(G.X)[ring]; base = np.r_[base, base[:1]]; X = np.concatenate([base + [0, .006 * j, 0] for j in range(rows + 1)]); X[:, 0] *= np.repeat(1 - .05 * np.arange(rows + 1), m + 1)
    oc = G.add("collar", P, np.array(T), X, soft=9.0); G.weld(np.arange(m) + oc, ring)
    for j in range(rows + 1): G.weld([oc + j * (m + 1)], [oc + j * (m + 1) + m])
    G.build(); G.meta = dict(of=of, ob=ob, oc=oc, m=m, rows=rows, fi=fi, bi=bi, si=si, ns=len(sP), nf=len(fP), nb=len(bP), cap=ch, neck=neck); return G

def bodies(arms):
    b = Body(); T = b.tris(); lo, hi = np.array([-.50, .70, -.20]), np.array([.50, 1.66, .26]); D = []
    for a in arms:
        f = f"{OUT}/sdf_{a}.npy"
        if not os.path.exists(f): V = b.posed(a, elbow=0); np.save(f, sdf(V, T, lo, hi, .005))
        D.append(np.load(f))
    return D, lo

def drape(neck, arm=17):
    t = time.time(); G = sew(neck); print(neck, "verts", len(G.Y), "tris", len(G.Tw)); D, lo = bodies([45, 36, 27, arm]); S = Sim(G, lo=lo, thick=.0042, bend=float(os.environ.get('BEND', '.25')))
    # the distance between two points of the flat piece, for self collision: pieces far apart in the pattern get far-apart rest places
    R = np.zeros((len(G.Y), 3)); R[G.inv] = np.c_[G.uvc, np.array(G.pid) * .5]; S.rest = R
    ce = S.ce.copy(); S.run(D[0], D[0], 40, g=0, vmax=.8, damp=.95, selfc=False, log="sew"); S.run(D[0], D[0], 50, g=-4, vmax=1.5, damp=.985, log="settle")
    for k in range(3): S.run(D[k], D[k + 1], 34, vmax=2, damp=.992, fric=.3, log=f"arm {k}")
    S.run(D[3], D[3], 45, g=-3, damp=.994, fric=.3, force=gust(11, 34, .17), log="shake"); S.run(D[3], D[3], 16, g=5, damp=.99, fric=.5, vmax=.6, log="ride up")
    S.run(D[3], D[3], 60, g=-4.5, damp=.985, fric=.75, sub=16, log="rest"); S.run(D[3], D[3], 40, g=-4.5, damp=.96, fric=.9, sub=20, log="still"); print("time %.1f" % (time.time() - t)); G.X1 = S.x.copy(); pickle.dump(G, open(f"{OUT}/shirt_{neck}{os.environ.get('TAG', '')}.pkl", "wb")); return G
def hang(neck):
    """the same shirt on a wooden hanger: the body is gone, only the hanger's bar holds it"""
    G = pickle.load(open(f"{OUT}/shirt_{neck}.pkl", "rb")); lo, h = np.array([-.50, .60, -.20]), .005; dim = (201, 213, 93); g = np.stack(np.meshgrid(*[lo[i] + h * np.arange(dim[i]) for i in range(3)], indexing="ij"), -1); D = np.full(dim, 9., np.float32); top = G.X1[:, 1].max() - .032
    P = [np.array([x, top - .012 - .062 * (abs(x) / .205) ** 1.35, ZC + .006 - .012 * (abs(x) / .205) ** 2]) for x in np.linspace(-.205, .205, 25)]
    for a, b in zip(P[:-1], P[1:]): ab = b - a; t = np.clip(((g - a) @ ab) / (ab @ ab), 0, 1); D = np.minimum(D, np.linalg.norm(g - a - t[..., None] * ab, axis=-1).astype(np.float32) - (.010 + .008 * min(1, (abs(a[0]) / .205) ** 3)))
    S = Sim(G, lo=lo, thick=.003, bend=.12); S.x = G.X1.copy(); R = np.zeros((len(G.Y), 3)); R[G.inv] = np.c_[G.uvc, np.array(G.pid) * .5]; S.rest = R; W = np.array([0, 0, 1.])
    press = lambda x, t: -(x - [0, 0, ZC]) * W * 60 * (1 - t) + 0
    S.run(D, D, 40, g=-5, damp=.985, fric=.6, vmax=1.2, force=press, sub=16, th=.0085, log="fall"); S.run(D, D, 60, g=-6, damp=.99, fric=.7, sub=16, th=.0085, log="hang"); S.run(D, D, 50, g=-6, damp=.96, fric=.9, sub=16, th=.0085, log="still"); G.X1 = S.x.copy(); G.meta = dict(G.meta, hang=[p.tolist() for p in P]); pickle.dump(G, open(f"{OUT}/shirt_{neck}_hang.pkl", "wb"))
if __name__ == "__main__":
    if sys.argv[1:2] == ["hang"]:
        for n in sys.argv[2:]: hang(n)
        sys.exit()
    for n in (sys.argv[1:] or ["crew"]): drape(n)
