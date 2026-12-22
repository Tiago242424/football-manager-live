"""Match shorts (draped) and the figure they hang on: mannequin, socks and boots.  python shorts.py drape | bake"""
import sys, os, pickle
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from body import Body, sdf
from cloth import *
from bake import Out, vnorm, smooth, occlusion, BK, AT
H = .0115; ZC = .03; WY = 1.04
def piece(front):
    w = [(0, 0 if front else 2.2), (20.5, 0 if front else 1.6)]; side = bez(w[1], (25.5, -8), (27.6, -20), (29.6, -45)); hem = bez((29.6, -45), (20, -45.8), (10, -45.8), (.9, -44.5)); ins = np.array([(.9, -44.5), (0, -29.5)]); return [np.array(w) / 100, side / 100, hem / 100, ins / 100]
def cut(front):
    n = lambda L: max(2, int(round(L / H))); R = piece(front); K = [n(.205), 40, n(.29), 13]; runs = [resample(p, k) for p, k in zip(R, K)]; right = np.concatenate([p[:-1] for p in runs]); poly = np.r_[right, runs[-1][-1:], right[1:][::-1] * [-1, 1]]; P, T = triangulate(poly[::-1], H); m = len(poly); ix = {}; o = 0
    for k, p in zip(("waist", "side", "hem", "in"), runs): c = len(p); ix[k + "R"] = np.array([m - 1 - (o + i) for i in range(c)]); ix[k + "L"] = np.array([m - 1 - ((m - (o + i)) % m) for i in range(c)]); o += c - 1
    return P, T, ix
def drape():
    G = Garment(); fP, fT, fi = cut(True); bP, bT, bi = cut(False); pl = lambda P, z: np.c_[P[:, 0], P[:, 1] + WY, np.full(len(P), z)]; of = G.add("front", fP, fT, pl(fP, ZC + .15)); ob = G.add("back", bP, bT[:, ::-1], pl(bP, ZC - .15))
    for s in "RL":
        for k in ("side", "in"): G.weld(fi[k + s] + of, bi[k + s] + ob)
    G.build(); b = Body(); lo, hi = np.array([-.42, .45, -.24]), np.array([.42, 1.22, .28]); f = BK + "/sdf_legs.npy"
    if not os.path.exists(f): np.save(f, sdf(b.posed(17), b.tris(), lo, hi, .005))
    D = np.load(f); S = Sim(G, lo=lo, thick=.004, bend=.3); S.rest = np.zeros((len(G.Y), 3)); S.rest[G.inv] = np.c_[G.uvc, np.array(G.pid) * .5]; w = np.unique(np.r_[G.inv[fi["waistR"]], G.inv[fi["waistL"]], G.inv[bi["waistR"] + ob], G.inv[bi["waistL"] + ob]]); isw = np.isin(S.E, w).all(1); S.L0 = np.where(isw, S.L0 * .90, S.L0)
    S.run(D, D, 50, g=0, vmax=.8, damp=.95, selfc=False, log="sew"); S.run(D, D, 50, g=-4, vmax=1.5, damp=.985, log="settle"); S.run(D, D, 45, g=-4, fric=.3, damp=.994, force=gust(3, 24, .22), log="shake"); S.run(D, D, 90, g=-7, damp=.985, fric=.6, sub=16, log="rest"); G.X1 = S.x.copy(); G.meta = dict(of=of, ob=ob, nf=len(fP), nb=len(bP), fi=fi, bi=bi); pickle.dump(G, open(BK + "/shorts.pkl", "wb"))
def bake_shorts():
    G = pickle.load(open(BK + "/shorts.pkl", "rb")); M = G.meta; X = smooth(G.X1, G.Tw, 2); N = vnorm(X, G.Tw); Y = X.copy(); k = np.clip((X[:, 1] - .80) / .07, 0, 1); c = np.array([0, 0, ZC]); d = X - c; d[:, 1] = 0; Y -= d / np.linalg.norm(d, axis=1)[:, None] * (k * .016)[:, None]    # tucked in under the shirt
    pid = np.array(G.pid); r = G.inv; P = G.uvc * 100; A = 124.; uv = np.c_[np.where(pid == 0, 31 + P[:, 0], 93 - P[:, 0]), 4 - P[:, 1]] / A; T = G.Tc[(X[G.Tw][:, :, 1] < .97).any(1)]; ao = occlusion(X, N, G.Tw); O = Out(); O.add(Y[r], N[r], uv, 0, T, ao[r])
    for ix, o in ((M["fi"], M["of"]), (M["bi"], M["ob"])):
        for s in "RL":
            run = ix["hem" + s] + o; c = r[run]; a = Y[c]; n = N[c]; dn = np.array([[0, -1., 0]]); rows = [a, a + dn * .0012 - n * .0004, a + dn * .0012 - n * .0016, a - n * .0022, a - dn * .012 - n * .0026]; ns = [n, n * .7 + dn * .7, dn * .7 - n * .7, -n, -n]; m = len(a); t = []
            for j in range(4):
                for i in range(m - 1): p, q, e, f = j * m + i, j * m + i + 1, (j + 1) * m + i, (j + 1) * m + i + 1; t += [(p, q, f), (p, f, e)]
            t = np.array(t); XX = np.concatenate(rows); NN = np.concatenate(ns); fn = np.cross(XX[t[:, 1]] - XX[t[:, 0]], XX[t[:, 2]] - XX[t[:, 0]]); t = t[:, ::-1] if (fn * NN[t[:, 0]]).sum() < 0 else t; O.add(XX, NN, np.tile(uv[run], (5, 1)), 0, t, np.repeat([.9, .8, .6, .45, .4], m))
    F = P[pid == 0]; c = lambda a: a.round(2).tolist(); O.write("shorts", dict(at=A, runs={k: c(F[M["fi"][k + "R"]]) for k in ("waist", "side", "hem", "in")}))
def subdivide(X, T):
    E = {}; n = len(X); new = []; 
    def mid(a, b):
        k = (min(a, b), max(a, b))
        if k not in E: E[k] = n + len(new); new.append((X[a] + X[b]) / 2)
        return E[k]
    out = []
    for a, b, c in T: d, e, f = mid(a, b), mid(b, c), mid(c, a); out += [(a, d, f), (d, b, e), (f, e, c), (d, e, f)]
    return np.r_[X, np.array(new)], np.array(out)
def clip(X, T, p, n):    # keep the side of the plane that n points away from
    d = (X - p) @ n; out = []; new = []; E = {}; o = len(X)
    def cutp(a, b):
        k = (min(a, b), max(a, b))
        if k not in E: t = d[a] / (d[a] - d[b]); E[k] = o + len(new); new.append(X[a] + (X[b] - X[a]) * t)
        return E[k]
    for t in T:
        ins = [d[i] <= 0 for i in t]
        if all(ins): out.append(tuple(t)); continue
        if not any(ins): continue
        poly = []
        for i in range(3):
            a, b = t[i], t[(i + 1) % 3]
            if d[a] <= 0: poly.append(a)
            if (d[a] <= 0) != (d[b] <= 0): poly.append(cutp(a, b))
        for i in range(1, len(poly) - 1): out.append((poly[0], poly[i], poly[i + 1]))
    return (np.r_[X, np.array(new)] if new else X), np.array(out), list(E.values())
def compact(X, T): u, i = np.unique(T, return_inverse=True); return X[u], i.reshape(T.shape)
def grid(rows, uv0, uv1, closed=True):   # rings of points -> mesh; first ring at the top
    k = rows.shape[1]; n = len(rows); X = rows.reshape(-1, 3); X = np.concatenate([np.r_[r, r[:1]] for r in rows]); a = np.linspace(0, 1, k + 1); uv = np.concatenate([np.c_[uv0[0] + (uv1[0] - uv0[0]) * a, np.full(k + 1, uv0[1] + (uv1[1] - uv0[1]) * j / (n - 1))] for j in range(n)]); T = []
    for j in range(n - 1):
        for i in range(k): p, q, e, f = j * (k + 1) + i, j * (k + 1) + i + 1, (j + 1) * (k + 1) + i, (j + 1) * (k + 1) + i + 1; T += [(p, q, f), (p, f, e)]
    T = np.array(T); w = np.arange(len(X)); w[np.arange(n) * (k + 1) + k] = np.arange(n) * (k + 1); N = vnorm(X, w[T]); N = N[w]; return X, N, uv, T
def fixwind(X, N, T, c): 
    if ((X - c) * N).sum() < 0: return -N, T[:, ::-1]
    return N, T
def figure():
    import bpy
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    from scipy.spatial import ConvexHull
    b = Body(); V = b.posed(17, elbow=9); T = b.tris(); armL, armR = b.bw("upperarm01.L"), b.bw("upperarm01.R"); T0 = T.copy(); X, T = compact(V, T); O = Out()
    X, T, _ = clip(X, T, np.array([0, 1.578, .02]), np.array([0, 1, .55]) / np.hypot(1, .55)); X, T = compact(X, T); keep = ~((X[T][:, :, 1] < .44).all(1)); X, T = compact(X, T[keep])
    # what the kit hides is not needed: trunk below the neck and thighs under the shorts
    mid = X[T].mean(1); hid = (abs(mid[:, 0]) < .205) & (mid[:, 1] > .84) & (mid[:, 1] < 1.44) & (abs(mid[:, 0]) < .17 + .03 * (mid[:, 1] < 1.0)); X, T = compact(X, T[~hid]); X, T = subdivide(X, T); X = smooth(X, T, 1); N = vnorm(X, T); 
    e = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); u, c = np.unique(e, axis=0, return_counts=True); rim = u[c == 1]; rv = np.unique(rim); rv = rv[X[rv][:, 1] > 1.5]; cen = X[rv].mean(0); pn = np.array([0, 1, .55]) / np.hypot(1, .55)
    O.add(X, N, np.zeros((len(X), 2)), 2, T, occlusion(X, N, T, rays=28)); q = X[rv]; an = np.arctan2(q[:, 0] - cen[0], q[:, 2] - cen[2]); o = np.argsort(an); q = q[o]; m = len(q)
    lay = [q, cen + (q - cen) * .955 + pn * .004, cen + (q - cen) * .90 + pn * .0055, np.tile(cen + pn * .0065, (m, 1))]; CX, CN, cu, CT = grid(np.array(lay), (0, 0), (0, 0)); CN, CT = fixwind(CX, CN, CT, cen - pn * .1); O.add(CX, CN, cu, 3, CT)
    bvh = BVHTree.FromPolygons([tuple(p) for p in V], [tuple(int(i) for i in t) for t in T0]); s = {}
    for sd, sx in (("L", 1), ("R", -1)):
        kn, an = b.joint("lowerleg01." + sd), b.joint("foot." + sd); K = 56; ys = np.r_[np.linspace(.485, .105, 46)]; rows = []
        for y in ys:
            t = (kn[1] - y) / (kn[1] - an[1]); c = kn + (an - kn) * t; r = []
            for a in np.linspace(0, 2 * np.pi, K, endpoint=False) * sx + np.pi: d = Vector((np.sin(a), 0, np.cos(a))); h = bvh.ray_cast(Vector(c), d, .16); r.append((h[3] or .05) + .0035)
            r = np.array(r); r = r * .5 + (np.roll(r, 1) + np.roll(r, -1)) * .25; aa = np.linspace(0, 2 * np.pi, K, endpoint=False) * sx + np.pi; rows.append(np.c_[c[0] + np.sin(aa) * r, np.full(K, y), c[2] + np.cos(aa) * r])
        R = np.array(rows); 
        for _ in range(2): R[1:-1] = R[1:-1] * .5 + (R[:-2] + R[2:]) * .25
        cen_ = R.mean(1, keepdims=True); yy = R[:, :, 1:2]; ang = np.linspace(0, 2 * np.pi, K, endpoint=False)[None, :, None]; ou = (R - cen_); ou /= np.linalg.norm(ou, axis=2, keepdims=True)
        w = np.exp(-((yy - .125) / .035) ** 2) * .0022 * np.sin(yy * 330 + 1.6 * np.sin(ang * 2 + sx)) + np.exp(-((yy - .455) / .03) ** 2) * .0012 * np.sin(yy * 420 + np.sin(ang * 3))   # gathers at the ankle and under the cuff
        R = R + ou * w; tp = R[0]; cu_ = tp.mean(0); f = [cu_ + (tp - cu_) * .90 - [0, .012, 0], cu_ + (tp - cu_) * .955 + [0, .0, 0], cu_ + (tp - cu_) * .975 + [0, .0022, 0], cu_ + (tp - cu_) * .995 + [0, .0012, 0]]; R = np.concatenate([np.array(f), R]); SX, SN, su, ST = grid(R, (0, 0), (1, 1)); SN, ST = fixwind(SX, SN, ST, np.array([an[0], .3, an[2]])); so = np.ones(len(SX)); so[SX[:, 1] < .15] = .85; O.add(SX, SN, su, 4, ST, so)
        # boot: hulls of the foot from heel to toe
        foot = V[np.unique(T0)]; foot = foot[(foot[:, 1] < .13) & (foot[:, 0] * sx > .02)]; ft = foot[foot[:, 1] < .06]; hd = ft[ft[:, 2].argmax()] - ft[ft[:, 2].argmin()]; hd[1] = 0; hd /= np.linalg.norm(hd); lat = np.array([hd[2], 0, -hd[0]]); l = foot @ hd; lo_, hi_ = l.min(), l.max(); st = np.linspace(0, 1, 34); st = lo_ + (hi_ - lo_) * (.5 - .5 * np.cos(np.pi * st)) ; rows = []; B = 40
        ctr_all = foot.mean(0)
        for j, z in enumerate(st):
            q = foot[abs(l - z) < .016]; q = q[q[:, 1] < .105 - .0 * j]; P2 = np.c_[(q - ctr_all) @ lat, q[:, 1]]; P2 = np.r_[P2, P2 * [1, 0] + [0, .004]]; hl = P2[ConvexHull(P2).vertices]; c = np.array([(hl[:, 0].min() + hl[:, 0].max()) / 2, hl[:, 1].max() * .45]); e = min(1, (z - lo_) / .012 + .12, (hi_ - z) / .014 + .10) ** .5; rr = []
            for a in np.linspace(0, 2 * np.pi, B, endpoint=False) * sx:
                d = np.array([np.sin(a), -np.cos(a)]); best = 0
                for p, g in zip(hl, np.roll(hl, -1, 0)):
                    ed = g - p; den = d[0] * ed[1] - d[1] * ed[0]
                    if abs(den) < 1e-9: continue
                    w_ = p - c; tt = (w_[0] * ed[1] - w_[1] * ed[0]) / den; uu = (w_[0] * d[1] - w_[1] * d[0]) / den
                    if tt > 0 and -1e-6 <= uu <= 1 + 1e-6: best = max(best, tt)
                rr.append(c + d * (best + .004) * e)
            rr = np.array(rr); rows.append(ctr_all * [1, 0, 1] - hd * (ctr_all @ hd) + hd * (z + (.004 if j > 20 else -.004) * (1 - e)) + lat * rr[:, :1] + np.c_[np.zeros(B), rr[:, 1], np.zeros(B)])
        R = np.array(rows)
        for _ in range(3): R[1:-1] = R[1:-1] * .5 + (R[:-2] + R[2:]) * .25; R = R * .6 + (np.roll(R, 1, 1) + np.roll(R, -1, 1)) * .2
        R[:, :, 1] = np.maximum(R[:, :, 1], .010); BX, BN, bu, BT = grid(R, (0, 0), (1, 1)); BN, BT = fixwind(BX, BN, BT, BX.mean(0)); O.add(BX, BN, bu, 5, BT, np.clip(.55 + BX[:, 1] * 9, 0, 1))
        # ankle collar
        q = R[:, :, :]; tp = np.array([[an[0] + np.sin(a) * .047, .118 + .010 * np.cos(a - np.pi), an[2] + np.cos(a) * .056] for a in np.linspace(0, 2 * np.pi, B, endpoint=False)]); 
        # sole plate and studs
        ol = [r[np.argsort(r[:, 1])[:1]][0] for r in R]; wd = [((r - ctr_all) @ lat) for r in R]; L_ = np.array([ctr_all * [1, 0, 1] - hd * (ctr_all @ hd) + hd * ((r @ hd).mean()) + lat * (w.min() * .93) for r, w in zip(R, wd)]); R_ = np.array([ctr_all * [1, 0, 1] - hd * (ctr_all @ hd) + hd * ((r @ hd).mean()) + lat * (w.max() * .93) for r, w in zip(R, wd)]); loop = np.r_[L_[1:-1], R_[1:-1][::-1]]; cc = loop.mean(0); y = lambda a, h, k=1: np.c_[(cc + (a - cc) * k)[:, 0], np.full(len(a), h), (cc + (a - cc) * k)[:, 2]]
        SO, SNn, uu, TT = grid(np.array([y(loop, .024, .99), y(loop, .021, 1.0), y(loop, .0115, .985), y(loop, .0105, .97), y(loop, .0105, .02)]), (0, 0), (1, 1)); SNn, TT = fixwind(SO, SNn, TT, cc + [0, .018, 0]); O.add(SO, SNn, uu, 6, TT)
        for fz, fx in ((.08, .5), (.08, -.5), (.2, .55), (.2, -.55), (.62, .7), (.62, -.7), (.76, .72), (.76, -.62), (.88, .5), (.88, -.4), (.72, 0)):
            z = lo_ + (hi_ - lo_) * fz; j = np.argmin(abs(st - z)); w = wd[j]; p = ctr_all * [1, 0, 1] - hd * (ctr_all @ hd) + hd * z + lat * ((w.min() + w.max()) / 2 + fx * (w.max() - w.min()) * .42); a = np.linspace(0, 2 * np.pi, 10, endpoint=False); ring = lambda r, h: np.c_[p[0] + np.sin(a) * r, np.full(10, h), p[2] + np.cos(a) * r]; A_, N_, u_, t_ = grid(np.array([ring(.0072, .013), ring(.0052, .001), ring(.0044, .0), ring(.0001, .0)]), (0, 0), (1, 1)); N_, t_ = fixwind(A_, N_, t_, p + [0, .01, 0]); O.add(A_, N_, u_, 6, t_)
    O.write("figure", dict(parts=dict(skin=2, cap=3, sock=4, boot=5, sole=6)))
if __name__ == "__main__":
    for a in sys.argv[1:]: dict(drape=drape, bake=bake_shorts, figure=figure)[a]()
