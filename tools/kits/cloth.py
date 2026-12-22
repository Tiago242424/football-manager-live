"""A small garment simulator: flat pattern pieces, welded at the seams, fall on a body (XPBD).
Position-based cloth with stretch and bending distance constraints and hashed self collision follows Matthias Mueller's Ten Minute Physics, episodes 9, 14 and 15
(MIT licence, https://github.com/matthias-research/pages), rewritten here for numba, pattern-space rest lengths, a posed signed-distance body, rib knit and friction."""
import numpy as np
from numba import njit, prange
from scipy.spatial import Delaunay

# ---------- pattern pieces ----------
cr2 = lambda a, b: a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
def arc(P):
    P = np.asarray(P, float); return np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
def resample(P, n):
    """n + 1 points at equal arc length"""
    P = np.asarray(P, float); s = arc(P); t = np.linspace(0, s[-1], n + 1); return np.c_[np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])]
def bez(a, b, c, d, n=40):
    t = np.linspace(0, 1, n)[:, None]; a, b, c, d = [np.asarray(q, float) for q in (a, b, c, d)]
    return (1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d

def inside(poly, P):
    x, y = P[:, 0], P[:, 1]; r = np.zeros(len(P), bool); q = np.roll(poly, -1, 0)
    for (x1, y1), (x2, y2) in zip(poly, q):
        c = (y1 > y) != (y2 > y); r ^= c & (x < (x2 - x1) * (y - y1) / ((y2 - y1) if y2 != y1 else 1e-12) + x1)
    return r
def segdist(poly, P):
    q = np.roll(poly, -1, 0); d = np.full(len(P), 1e9)
    for a, b in zip(poly, q):
        ab = b - a; t = np.clip(((P - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)[:, None]; d = np.minimum(d, np.linalg.norm(P - a - t * ab, axis=1))
    return d
def triangulate(poly, h):
    """boundary vertices first, then a triangular lattice inside"""
    lo, hi = poly.min(0), poly.max(0); rows = np.arange(lo[1], hi[1], h * .866); G = np.array([(x + (h / 2 if j % 2 else 0), y) for j, y in enumerate(rows) for x in np.arange(lo[0] - h, hi[0] + h, h)])
    rng = np.random.default_rng(3); G = G + rng.uniform(-.14, .14, G.shape) * h   # a touch of noise: folds then do not follow the grid
    G = G[inside(poly, G)]; G = G[segdist(poly, G) > h * .55]; P = np.r_[poly, G]; T = Delaunay(P).simplices
    c = P[T].mean(1); T = T[inside(poly, c)]; a = P[T]; ar = cr2(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]); T = T[abs(ar) > 1e-4 * h * h]; ar = ar[abs(ar) > 1e-4 * h * h]; T[ar < 0] = T[ar < 0][:, ::-1]; return P, T

class Garment:
    """pieces are added with their flat coordinates and a first 3D place; seams weld boundary vertices"""
    def __init__(s): s.X, s.uv, s.T, s.pid, s.n, s.wel, s.names, s.w = [], [], [], [], 0, [], [], []
    def add(s, name, P, T, X, soft=1.0):
        o = s.n; s.X.append(X); s.uv.append(P); s.T.append(T + o); s.pid += [len(s.names)] * len(P); s.names.append(name); s.n += len(P); s.w += [soft] * len(P); return o
    def weld(s, a, b): s.wel += list(zip(a, b))
    def build(s):
        X = np.concatenate(s.X); uv = np.concatenate(s.uv); T = np.concatenate(s.T); par = np.arange(s.n)
        def f(i):
            while par[i] != i: par[i] = par[par[i]]; i = par[i]
            return i
        for a, b in s.wel:
            a, b = f(a), f(b)
            if a != b: par[max(a, b)] = min(a, b)
        r = np.array([f(i) for i in range(s.n)]); u, inv = np.unique(r, return_inverse=True); Y = np.zeros((len(u), 3)); c = np.zeros(len(u)); np.add.at(Y, inv, X); np.add.at(c, inv, 1); Y /= c[:, None]
        s.inv, s.uvc, s.Tc, s.Y = inv, uv, T, Y; Tw = inv[T]; s.Tw = Tw
        # edges with rest length from the flat pieces; bending pairs from the two triangles laid flat side by side
        E = {}
        for t in range(len(T)):
            for k in range(3):
                i, j, o = T[t, k], T[t, (k + 1) % 3], T[t, (k + 2) % 3]; a, b = inv[i], inv[j]; L = np.linalg.norm(uv[i] - uv[j]); key = (min(a, b), max(a, b)); E.setdefault(key, []).append((L, i, j, o, t))
        e, l0, bb, b0, bk = [], [], [], [], []; pid = np.array(s.pid); soft = np.array(s.w)
        for (a, b), L in E.items():
            e.append((a, b)); l0.append(np.mean([q[0] for q in L]))
            if len(L) == 2:
                h = []
                for (ln, i, j, o, t), fl in zip(L, (1, -1)):
                    if inv[i] != a: i, j = j, i
                    d = (uv[j] - uv[i]) / max(ln, 1e-9); q = uv[o] - uv[i]; h.append((q @ d, abs(d[0] * q[1] - d[1] * q[0]) * fl))
                bb.append((inv[L[0][3]], inv[L[1][3]])); b0.append(np.hypot(h[0][0] - h[1][0], h[0][1] - h[1][1])); seam = pid[L[0][1]] != pid[L[1][1]]; bk.append(min(soft[L[0][1]], soft[L[1][1]]) * (.35 if seam else 1))
        s.E, s.L0, s.B, s.B0, s.Bk = np.array(e, np.int32), np.array(l0), np.array(bb, np.int32), np.array(b0), np.array(bk); return s

# ---------- solver ----------
@njit(cache=True, fastmath=True)
def samp(D, lo, h, p):
    x = (p[0] - lo[0]) / h; y = (p[1] - lo[1]) / h; z = (p[2] - lo[2]) / h; nx, ny, nz = D.shape
    if x < 1 or y < 1 or z < 1 or x > nx - 3 or y > ny - 3 or z > nz - 3: return 1.0, 0.0, 0.0, 0.0
    i, j, k = int(x), int(y), int(z); a, b, c = x - i, y - j, z - k; q = D[i:i + 2, j:j + 2, k:k + 2]
    c00 = q[0, 0, 0] * (1 - a) + q[1, 0, 0] * a; c10 = q[0, 1, 0] * (1 - a) + q[1, 1, 0] * a; c01 = q[0, 0, 1] * (1 - a) + q[1, 0, 1] * a; c11 = q[0, 1, 1] * (1 - a) + q[1, 1, 1] * a
    c0 = c00 * (1 - b) + c10 * b; c1 = c01 * (1 - b) + c11 * b; d = c0 * (1 - c) + c1 * c
    gx = ((q[1, 0, 0] - q[0, 0, 0]) * (1 - b) + (q[1, 1, 0] - q[0, 1, 0]) * b) * (1 - c) + ((q[1, 0, 1] - q[0, 0, 1]) * (1 - b) + (q[1, 1, 1] - q[0, 1, 1]) * b) * c
    gy = (c10 - c00) * (1 - c) + (c11 - c01) * c; gz = c1 - c0; return d, gx / h, gy / h, gz / h

@njit(cache=True, fastmath=True)
def substep(x, v, pr, w, acc, E, L0, ce, B, B0, cb, D0, D1, mix, lo, h, dt, g, thick, fric, damp, vmax):
    n = len(x)
    for i in range(n):
        if w[i] == 0: pr[i] = x[i]; continue
        v[i, 0] += acc[i, 0] * dt; v[i, 1] += (g + acc[i, 1]) * dt; v[i, 2] += acc[i, 2] * dt; s = np.sqrt(v[i, 0] ** 2 + v[i, 1] ** 2 + v[i, 2] ** 2); f = damp * (vmax / s if s > vmax else 1.0)
        for k in range(3): v[i, k] *= f; pr[i, k] = x[i, k]; x[i, k] += v[i, k] * dt
    for S in range(2):
        A, R, C = (E, L0, ce) if S == 0 else (B, B0, cb)
        for e in range(len(A)):
            i, j = A[e, 0], A[e, 1]; wi, wj = w[i], w[j]; ws = wi + wj
            if ws == 0: continue
            dx = x[i, 0] - x[j, 0]; dy = x[i, 1] - x[j, 1]; dz = x[i, 2] - x[j, 2]; L = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-12; c = L - R[e]
            if S == 1 and c > 0: continue
            lam = -c / (ws + C[e] / (dt * dt)) / L
            x[i, 0] += lam * wi * dx; x[i, 1] += lam * wi * dy; x[i, 2] += lam * wi * dz; x[j, 0] -= lam * wj * dx; x[j, 1] -= lam * wj * dy; x[j, 2] -= lam * wj * dz
    p = np.zeros(3)
    for i in range(n):
        if w[i] == 0: continue
        p[0], p[1], p[2] = x[i, 0], x[i, 1], x[i, 2]; d0, a0, b0, c0 = samp(D0, lo, h, p); d1, a1, b1, c1 = samp(D1, lo, h, p); d = d0 * (1 - mix) + d1 * mix - thick
        if d < 0:
            nx, ny, nz = a0 * (1 - mix) + a1 * mix, b0 * (1 - mix) + b1 * mix, c0 * (1 - mix) + c1 * mix; q = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-9; nx /= q; ny /= q; nz /= q
            for k, m in ((0, nx), (1, ny), (2, nz)): x[i, k] -= d * m
            tx, ty, tz = x[i, 0] - pr[i, 0], x[i, 1] - pr[i, 1], x[i, 2] - pr[i, 2]; tn = tx * nx + ty * ny + tz * nz; tx -= tn * nx; ty -= tn * ny; tz -= tn * nz; tl = np.sqrt(tx * tx + ty * ty + tz * tz) + 1e-12
            f = min(1.0, fric * -d / tl); x[i, 0] -= f * tx; x[i, 1] -= f * ty; x[i, 2] -= f * tz
    for i in range(n):
        for k in range(3): v[i, k] = (x[i, k] - pr[i, k]) / dt

@njit(cache=True, fastmath=True)
def selfcol(x, pr, w, rest, th):
    """hashed point-point collisions; neighbours closer than the thickness in the flat piece are left alone"""
    n = len(x); m = 2 * n; cs = np.zeros(m + 1, np.int64); hh = np.zeros(n, np.int64); cell = np.zeros(n, np.int64)
    for i in range(n):
        a, b, c = int(np.floor(x[i, 0] / th)), int(np.floor(x[i, 1] / th)), int(np.floor(x[i, 2] / th)); q = abs((a * 92837111) ^ (b * 689287499) ^ (c * 283923481)) % m; hh[i] = q; cs[q] += 1
    s = 0
    for i in range(m): s += cs[i]; cs[i] = s
    cs[m] = s
    for i in range(n): cs[hh[i]] -= 1; cell[cs[hh[i]]] = i
    for i in range(n):
        a, b, c = int(np.floor(x[i, 0] / th)), int(np.floor(x[i, 1] / th)), int(np.floor(x[i, 2] / th))
        for da in range(-1, 2):
            for db in range(-1, 2):
                for dc in range(-1, 2):
                    q = abs(((a + da) * 92837111) ^ ((b + db) * 689287499) ^ ((c + dc) * 283923481)) % m
                    for k in range(cs[q], cs[q + 1]):
                        j = cell[k]
                        if j <= i: continue
                        dx, dy, dz = x[j, 0] - x[i, 0], x[j, 1] - x[i, 1], x[j, 2] - x[i, 2]; d2 = dx * dx + dy * dy + dz * dz
                        if d2 > th * th or d2 == 0: continue
                        rx, ry, rz = rest[i, 0] - rest[j, 0], rest[i, 1] - rest[j, 1], rest[i, 2] - rest[j, 2]; r2 = rx * rx + ry * ry + rz * rz; mn = th
                        if d2 > r2: continue
                        if r2 < th * th: mn = np.sqrt(r2)
                        d = np.sqrt(d2); ws = w[i] + w[j]
                        if ws == 0: continue
                        f = (mn - d) / d / ws
                        x[i, 0] -= f * dx * w[i]; x[i, 1] -= f * dy * w[i]; x[i, 2] -= f * dz * w[i]; x[j, 0] += f * dx * w[j]; x[j, 1] += f * dy * w[j]; x[j, 2] += f * dz * w[j]
                        for k2 in range(3):   # friction between the two layers
                            vi, vj = x[i, k2] - pr[i, k2], x[j, k2] - pr[j, k2]; av = (vi + vj) / 2; x[i, k2] += (av - vi) * .25; x[j, k2] += (av - vj) * .25

def order(E, seed=0):   # a shuffled order: no direction of the cloth is favoured
    return np.random.default_rng(seed).permutation(len(E))

class Sim:
    def __init__(s, g, h=.005, lo=None, thick=.0035, stretch=2e-8, bend=6e-6, mass=.13):
        s.g = g; s.x = g.Y.copy(); s.v = np.zeros_like(s.x); s.pr = s.x.copy(); s.h, s.lo, s.thick = h, lo, thick
        A = np.zeros(len(s.x)); uv = g.uvc[g.Tc]; ar = abs(cr2(uv[:, 1] - uv[:, 0], uv[:, 2] - uv[:, 0])) / 2
        for k in range(3): np.add.at(A, g.Tw[:, k], ar / 3)
        s.w = 1 / (A * mass); s.w *= 1; p = order(g.E); s.E, s.L0 = g.E[p], g.L0[p]; s.ce = np.full(len(p), stretch); q = order(g.B, 1); s.B, s.B0 = g.B[q], g.B0[q]; s.cb = bend / g.Bk[q]; s.rest = None
    def run(s, D0, D1, frames, sub=12, g=-9.8, fric=.35, damp=.996, vmax=3., mix=(0, 1), selfc=True, th=.0055, log="", force=None):
        dt = 1 / 60 / sub
        for f in range(frames):
            acc = np.zeros_like(s.x) if force is None else force(s.x, f / max(1, frames - 1))
            m = mix[0] + (mix[1] - mix[0]) * (f / max(1, frames - 1)); m = m if mix[0] == mix[1] else (lambda t: t * t * (3 - 2 * t))(m)
            for k in range(sub):
                substep(s.x, s.v, s.pr, s.w, acc, s.E, s.L0, s.ce, s.B, s.B0, s.cb, D0, D1, m, s.lo, s.h, dt, g, s.thick, fric, damp, vmax)
                if selfc and k % 3 == 2: selfcol(s.x, s.pr, s.w, s.rest, th)
        if log: L = np.linalg.norm(s.x[s.E[:, 0]] - s.x[s.E[:, 1]], axis=1) / s.L0; print(log, "stretch mean %.3f max %.2f  speed %.3f  y %.3f..%.3f" % (L.mean(), L.max(), np.abs(s.v).mean(), s.x[:, 1].min(), s.x[:, 1].max()), flush=True)

def gust(seed, amp, wave):
    """a slow random push, a few hand-widths across: what moving about does to a shirt before it hangs still"""
    r = np.random.default_rng(seed); K = r.normal(size=(9, 3)) * (2 * np.pi / wave) * .7; ph = r.uniform(0, 6.28, (9, 3)); A = r.normal(size=(9, 3)) * amp / 3
    return lambda x, t: (np.sin((x @ K.T)[:, :, None] + ph[None] + t * 5) * A[None]).sum(1) * (1 - t)
