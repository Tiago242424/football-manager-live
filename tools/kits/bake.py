"""Turn the draped garments into small binary files for js/kits3d.js:  python bake.py crew v wrap crew-hang v-hang wrap-hang
File: "KIT1", uint32 header length, JSON header, then the arrays (positions int16, uv uint16, normal + occlusion int8, part uint8, index)."""
import sys, os, json, struct, pickle
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cloth import arc, resample, bez
import bpy   # brings mathutils
from mathutils.bvhtree import BVHTree
from mathutils import Vector
BK = os.environ.get("KOUT", "/home/claude/ui-library/kits/bake"); ART = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../art/3d/kit")); os.makedirs(ART, exist_ok=True); AT = 112.0

def vnorm(X, T, inv=None):
    n = np.cross(X[T[:, 1]] - X[T[:, 0]], X[T[:, 2]] - X[T[:, 0]]); N = np.zeros_like(X)
    for k in range(3): np.add.at(N, T[:, k], n)
    return N / np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
def smooth(X, T, it, a=.33, b=-.34, fix=None):
    n = len(X); E = np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0); c = np.zeros(n); np.add.at(c, E[:, 0], 1); np.add.at(c, E[:, 1], 1)
    X = X.copy()
    for k in range(it * 2):
        A = np.zeros_like(X); np.add.at(A, E[:, 0], X[E[:, 1]]); np.add.at(A, E[:, 1], X[E[:, 0]]); d = A / c[:, None] - X
        if fix is not None: d[fix] = 0
        X += (a if k % 2 == 0 else b) * d
    return X
def occlusion(X, N, tris, rays=56, dist=.35, power=1.0, solid=None):
    bvh = BVHTree.FromPolygons([tuple(p) for p in X], [tuple(int(i) for i in t) for t in tris]); rng = np.random.default_rng(5); k = np.arange(rays) + .5; ph = np.arccos(1 - k / rays); th = np.pi * (1 + 5 ** .5) * k; D = np.c_[np.sin(ph) * np.cos(th), np.sin(ph) * np.sin(th), np.cos(ph)]; out = np.ones(len(X))
    for i in range(len(X)):
        n = N[i]
        if n @ n < .1: continue
        t = np.cross(n, [0, 1, 0] if abs(n[1]) < .9 else [1, 0, 0]); t /= np.linalg.norm(t); b = np.cross(n, t); W = D @ np.stack([t, b, n]); o = Vector(X[i] + n * .0016); s = 0; w = 0
        for r, d in zip(W, D):
            w += d[2]; h = bvh.ray_cast(o, Vector(r), dist)
            if h[0] is None: s += d[2]
            else: s += d[2] * min(1, h[3] / dist) ** 1.5
        out[i] = s / w
    return out ** power

class Out:
    def __init__(s): s.X, s.N, s.uv, s.part, s.T, s.ao, s.n = [], [], [], [], [], [], 0
    def add(s, X, N, uv, part, T, ao=None): s.X.append(X); s.N.append(N); s.uv.append(uv); s.part.append(np.full(len(X), part) if np.isscalar(part) else part); s.T.append(T + s.n); s.ao.append(np.ones(len(X)) if ao is None else ao); s.n += len(X)
    def write(s, name, meta):
        X, N, uv, part, T, ao = [np.concatenate(q) for q in (s.X, s.N, s.uv, s.part, s.T, s.ao)]; lo, hi = X.min(0), X.max(0); q = np.round((X - lo) / (hi - lo) * 65535 - 32768).astype("<i2"); q = np.c_[q, np.zeros(len(q), "<i2")].astype("<i2")
        nn = np.c_[np.round(N * 127), np.round(ao * 127)].astype("i1"); u = np.round(np.clip(uv, 0, 1) * 65535).astype("<u2"); ix = T.astype("<u2" if len(X) < 65536 else "<u4"); arr = [q.tobytes(), u.tobytes(), nn.tobytes(), part.astype("u1").tobytes(), ix.tobytes()]
        head = dict(v=len(X), t=len(T), lo=lo.round(5).tolist(), hi=hi.round(5).tolist(), wide=int(ix.dtype.itemsize == 4), **meta); h = json.dumps(head, separators=(",", ":")).encode(); h += b" " * (-(len(h) + 8) % 4); f = f"{ART}/{name}.bin"
        with open(f, "wb") as fh:
            fh.write(b"KIT1" + struct.pack("<I", len(h)) + h)
            for a in arr: fh.write(a + b"\0" * (-len(a) % 4))
        print(name, "verts", len(X), "tris", len(T), "KB", os.path.getsize(f) // 1024)

class Look:   # flat piece -> cloth surface
    def __init__(s, uv, T, X, N): s.uv, s.T, s.X, s.N = uv, T, X, N; s.a = uv[T[:, 0]]; s.e1 = uv[T[:, 1]] - s.a; s.e2 = uv[T[:, 2]] - s.a; s.d = s.e1[:, 0] * s.e2[:, 1] - s.e1[:, 1] * s.e2[:, 0]
    def at(s, p):
        q = p - s.a; b = (q[:, 0] * s.e2[:, 1] - q[:, 1] * s.e2[:, 0]) / s.d; c = (s.e1[:, 0] * q[:, 1] - s.e1[:, 1] * q[:, 0]) / s.d; m = np.minimum(np.minimum(b, c), 1 - b - c); t = int(np.argmax(m)); w = np.array([1 - b[t] - c[t], b[t], c[t]]); return w @ s.X[s.T[t]], w @ s.N[s.T[t]]

def period(P, n, sig):     # smooth and resample a closed ring by arc length
    m = len(P); s = np.r_[0, np.cumsum(np.linalg.norm(np.roll(P, -1, 0) - P, axis=1))]; t = np.linspace(0, s[-1], n, endpoint=False); Q = np.c_[P, P[:, :0]]; Q = np.r_[P, P[:1]]; R = np.stack([np.interp(t, s, Q[:, k]) for k in range(Q.shape[1])], 1)
    if sig:
        k = np.arange(-4 * int(sig + 1), 4 * int(sig + 1) + 1); g = np.exp(-k ** 2 / (2 * sig ** 2)); g /= g.sum(); R = sum(w * np.roll(R, -int(i), 0) for i, w in zip(k, g))
    return R

def shirt(name):
    neck = name.split("-")[0]; G = pickle.load(open(f"{BK}/shirt_{name.replace('-', '_')}.pkl", "rb")); M = G.meta; pid = np.array(G.pid); X = G.X1; cl = pid[G.Tc[:, 0]] == 4; Tb = G.Tw[~cl]; Xs = smooth(X, G.Tw, 2); N = vnorm(Xs, Tb); O = Out(); r = G.inv
    body = pid < 4; ids = np.where(body)[0]; re = np.full(len(pid), -1); re[ids] = np.arange(len(ids)); P = G.uvc[ids] * 100; pc = pid[ids]
    ax = np.select([pc == 0, pc == 1, pc == 2, pc == 3], [28 + P[:, 0], 84 - P[:, 0], 22 - P[:, 0], 66 + P[:, 0]]); ay = np.where(pc < 2, 2.5 - P[:, 1], 80.5 - P[:, 1]); uv = np.c_[ax, ay] / AT
    ao = occlusion(Xs, N, G.Tw); aoi = occlusion(Xs, -N, G.Tw, rays=32); print("occlusion", ao.min(), ao.mean())
    O.add(Xs[r[ids]], N[r[ids]], uv, np.zeros(len(ids), int), re[G.Tc[~cl]], ao[r[ids]])
    # turned edge at the hem and the cuffs: 1.6 mm thick, folded in by 9 mm
    def edge(run, flip):
        c = r[run]; A = Xs[c]; n = N[c]; t = np.gradient(A, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]; d = np.cross(n, t) * (1 if flip else -1); d /= np.linalg.norm(d, axis=1)[:, None]; u = uv[re[run]]
        rows = [A, A + d * .0010 - n * .0004, A + d * .0010 - n * .0014, A - n * .0020, A - d * .010 - n * .0022]; ns = [n, (n + d) / 1.42, (d - n) / 1.42, -n, -n]; k = len(A); T = []
        for j in range(4):
            for i in range(k - 1): a, b, e, f = j * k + i, j * k + i + 1, (j + 1) * k + i, (j + 1) * k + i + 1; T += [(a, b, f), (a, f, e)] if flip else [(a, f, b), (a, e, f)]
        O.add(np.concatenate(rows), np.concatenate(ns), np.tile(u, (5, 1)), 0, np.array(T), np.repeat([.9, .8, .6, .45, .4], k))
    fi, bi, si = M["fi"], M["bi"], M["si"]; 
    H = np.r_[fi["hemR"] + M["of"], fi["hemL"][::-1][1:] + M["of"]]; Hb = np.r_[bi["hemR"] + M["ob"], bi["hemL"][::-1][1:] + M["ob"]]; os0 = M["ob"] + M["nb"]
    def orient(run):    # the fold must point out of the cloth
        c = r[run]; A = Xs[c]; n = N[c]; t = np.gradient(A, axis=0); d = np.cross(n, t); return d[len(d) // 2]
    for run in (H, Hb): edge(run, orient(run)[1] < 0)
    for s in (0, 1): run = si["hem"] + os0 + s * M["ns"]; edge(run, orient(run)[1] < 0)
    # rib collar: the draped ring swept with a rounded, folded cross-section
    L = {0: Look(G.uvc[pid == 0], G.Tc[(pid[G.Tc] == 0).all(1)] - M["of"], Xs[r[pid == 0]], N[r[pid == 0]])}; m, rows = M["m"], M["rows"]; oc = M["oc"]; R = [X[r[oc + j * (m + 1) + np.arange(m)]] for j in range(rows + 1)]; n = 260
    st = np.concatenate(R, 1); st = period(st, n, 1.1 if neck != "crew" else 2.2); R = [st[:, 3 * j:3 * j + 3] for j in range(rows + 1)]; hgt = R[-1] - R[0]; tg = np.roll(R[1], -2, 0) - np.roll(R[1], 2, 0); no = np.cross(tg, hgt); no /= np.linalg.norm(no, axis=1)[:, None]
    ctr = R[1].mean(0); 
    if ((R[1] - ctr) * no).sum(1).mean() < 0: no = -no
    if neck != "crew":      # at the point of the V the two halves meet in a mitre: use one side's direction up to the point
        k = np.arange(-4, 5); 
        for i in k: no[i] = no[5 if i >= 0 else -6]
    def prof(P0, P1, P2, P3, nn, lift=0.):
        th = .0024; out = lambda q, a: q + nn * (a + lift); up = (P3 - P2) / np.maximum(np.linalg.norm(P3 - P2, axis=1), 1e-9)[:, None]; dn = (P0 - P1) / np.maximum(np.linalg.norm(P0 - P1, axis=1), 1e-9)[:, None]
        rows = [(P0 + dn * .0025, .0002, dn * .6 + nn * .4), (P0 + dn * .0018, .0016, nn * .8 + dn * .6), (P0, .0021, nn), (P1, .0023, nn), (P2, .0023, nn), (P3, .0021, nn), (P3 + up * .0011, .0012, nn * .7 + up * .7), (P3 + up * .0015, 0, up), (P3 + up * .0011, -.0010, up * .7 - nn * .7), (P3, -.0017, -nn), (P2, -.0019, -nn), (P1, -.0019, -nn), (P0, -.0017, -nn)]
        Q = [out(a, b) for a, b, c in rows]; NN = [c / np.linalg.norm(c, axis=1)[:, None] for a, b, c in rows]; return Q, NN
    cr = np.array([0, .3, .8, 2.6, 4.4, 5.9, 6.3, 6.5, 6.6, 6.7, 6.8, 6.9, 7.0])
    def strip(Q, NN, s0, s1, closed, ao):
        k = len(Q[0]); XX = np.concatenate(Q); nn = np.concatenate(NN); s = np.linspace(s0, s1, k); uvv = np.concatenate([np.c_[89 + 22 * s, np.full(k, 81 + c)] for c in cr]) / AT; T = []
        for j in range(len(Q) - 1):
            for i in range(k - 1): a, b, c, d = j * k + i, j * k + i + 1, (j + 1) * k + i, (j + 1) * k + i + 1; T += [(a, b, d), (a, d, c)]
        T = np.array(T); fn = np.cross(XX[T[:, 1]] - XX[T[:, 0]], XX[T[:, 2]] - XX[T[:, 0]])
        if (fn * nn[T[:, 0]]).sum() < 0: T = T[:, ::-1]
        O.add(XX, nn, uvv, 1, T, np.repeat(ao, k))
    aoc = np.array([.55, .6, .8, 1, 1, 1, 1, 1, .9, .75, .6, .5, .4])
    if neck != "wrap":
        cl_ = [np.r_[q, q[:1]] for q in R]; Q, NN = prof(*cl_, np.r_[no, no[:1]]); strip(Q, NN, 0, 1, True, aoc)
    else:                   # crossover: each half runs on past the middle, one over the other, and is sewn down on the body
        u0 = G.uvc[fi["neckR"] + M["of"]]; tan = u0[0] - u0[3]; tan /= np.linalg.norm(tan); ex = 9; ln = .030
        for sd, lift in ((1, .0026), (-1, .0002)):
            half = np.arange(0, n // 2 + 1) if sd == 1 else -np.arange(0, n // 2 + 1); P = [q[half] for q in R]; nn = no[half].copy(); t = tan * [sd, 1]; pr = np.array([t[1], -t[0]]) * sd; pr = pr if pr[1] > 0 else -pr; w = .024; E = [[], [], [], []]; en = []
            for i in range(ex, 0, -1):
                for j in range(4):
                    p = u0[0] + t * ln * i / ex + pr * w * j / 3; x, k = L[0].at(p); E[j].append(x)
                    if j == 1: en.append(k)
            en = np.array(en); en /= np.linalg.norm(en, axis=1)[:, None]; P = [np.r_[np.array(E[j]), P[j]] for j in range(4)]; nn = np.r_[en, nn]
            for j in range(4):      # one flowing line through the crossing
                for _ in range(14): P[j][1:ex + 14] = P[j][1:ex + 14] * .5 + (P[j][0:ex + 13] + P[j][2:ex + 15]) * .25
            for _ in range(8): nn[1:ex + 14] = nn[1:ex + 14] * .5 + (nn[0:ex + 13] + nn[2:ex + 15]) * .25
            nn /= np.linalg.norm(nn, axis=1)[:, None]; up = np.clip(1 - np.arange(len(nn)) / 40, 0, 1)[:, None]; P = [q + nn * lift * up for q in P]; Q, NN = prof(*P, nn); strip(Q, NN, 0, .5, False, aoc)
    c = lambda a: (a * 100).round(2).tolist(); F, B = G.uvc[pid == 0], G.uvc[pid == 1]; S = G.uvc[pid == 2]
    meta = dict(at=AT, neck=neck, runs=dict(front={k: c(F[fi[k + "R"]]) for k in ("neck", "shoulder", "armhole", "side", "hem")}, back={k: c(B[bi[k + "R"]]) for k in ("neck", "shoulder", "armhole", "side", "hem")}, sleeve={k: c(S[si[k]]) for k in ("capF", "capB", "underF", "underB", "hem")}), nbody=int(len(ids)), tbody=int((~cl).sum())); meta.update(dict(hanger=np.round(M["hang"], 4).tolist()) if "hang" in M else {}); O.write("shirt-" + name, meta)
if __name__ == "__main__":
    for n in sys.argv[1:]: shirt(n)
