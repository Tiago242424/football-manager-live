"""The body inside the kit: MakeHuman's CC0 base mesh and CC0 targets, posed by its CC0 weights. Used as the thing the cloth falls on, and (neck to boots only) as the shop mannequin.
Nothing of MakeHuman's AGPL program code is used; only its asset files, released as CC0 1.0 (see docs/credits/kits.md)."""
import json, os, re
import numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
SRC = os.environ.get("MH", "/home/claude/ui-library/kits/mh")

def load():
    V, F, g = [], [], None
    for l in open(SRC + "/base.obj"):
        if l.startswith("v "): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith("g "): g = l[2:].strip()
        elif l.startswith("f ") and g == "body": F.append([int(p.split("/")[0]) - 1 for p in l.split()[1:]])
    V = np.array(V)
    def tgt(name, w):
        for l in open(f"{SRC}/{name}.target"):
            p = l.split()
            if len(p) == 4 and p[0] != "#": V[int(p[0])] += w * np.array([float(q) for q in p[1:]])
    tgt("caucasian-male-young", 1); tgt("universal-male-young-averagemuscle-averageweight", .45); tgt("universal-male-young-maxmuscle-averageweight", .55)
    sk = json.load(open(SRC + "/default.mhskel")); W = json.load(open(SRC + "/default_weights.mhw"))["weights"]
    J = {k: V[v].mean(0) for k, v in sk["joints"].items()}
    par = {b: d["parent"] for b, d in sk["bones"].items()}
    return V, F, J, par, W, sk["bones"]

def chain(par, b, root):
    while b:
        if b == root: return True
        b = par.get(b)
    return False

def rot(axis, a):
    axis = np.asarray(axis, float) / np.linalg.norm(axis); K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K

class Body:
    def __init__(s):
        s.V, s.F, s.J, s.par, s.W, s.bones = load()
        s.used = np.zeros(len(s.V), bool); s.used[np.unique(np.concatenate([np.array(f) for f in s.F]))] = True
        lo = s.V[s.used, 1].min(); s.k = 1.80 / (s.V[s.used, 1].max() - lo); s.lo = lo
    def bw(s, root):
        w = np.zeros(len(s.V))
        for b, L in s.W.items():
            if chain(s.par, b, root):
                for i, x in L: w[i] += x
        tot = np.zeros(len(s.V))
        for L in s.W.values():
            for i, x in L: tot[i] += x
        return w / np.maximum(tot, 1e-6)
    def posed(s, arm, elbow=0.0, leg=0.0, fwd=0.0):
        """arm: how far the upper arm hangs from straight down, in degrees (the base mesh stands with its arms out)."""
        V = s.V.copy()
        for sd, sx in (("L", 1), ("R", -1)):
            jh = s.J[s.bones["upperarm01." + sd]["head"]]; je = s.J[s.bones["lowerarm01." + sd]["head"]]; jw = s.J[s.bones["wrist." + sd]["head"]]
            d = je - jh; cur = np.degrees(np.arctan2(abs(d[0]), -d[1])); a = np.radians(cur - arm) * -sx
            wa, wc = s.bw("upperarm01." + sd), s.bw("clavicle." + sd)
            hip = s.J[s.bones["upperleg01." + sd]["head"]]; wl = s.bw("upperleg01." + sd); Rl = rot([0, 0, 1], np.radians(leg) * sx)
            V = V + wl[:, None] * ((V - hip) @ Rl.T + hip - V)
            # the clavicle takes a part of the turn, so the shoulder does not collapse
            jc = s.J[s.bones["clavicle." + sd]["head"]]; Rc = rot([0, 0, 1], a * .10); wcs = np.clip(wc, 0, 1)[:, None]
            V = V + wcs * ((V - jc) @ Rc.T + jc - V); jh2 = (jh - jc) @ Rc.T + jc; je2 = (je - jc) @ Rc.T + jc; jw2 = (jw - jc) @ Rc.T + jc
            Ra = rot([1, 0, 0], np.radians(-fwd)) @ rot([0, 0, 1], a * .90); w = np.clip(wa, 0, 1)[:, None]
            V = V + w * ((V - jh2) @ Ra.T + jh2 - V); je3 = (je2 - jh2) @ Ra.T + jh2
            if elbow:      # the forearm is turned to hang almost straight down, a little forward; elbow = how far forward, in degrees
                jw3 = (jw2 - jh2) @ Ra.T + jh2; f = jw3 - je3; f /= np.linalg.norm(f); g = np.array([.09 * sx, -np.cos(np.radians(elbow)), np.sin(np.radians(elbow))]); g /= np.linalg.norm(g); ax = np.cross(f, g); an = np.arctan2(np.linalg.norm(ax), f @ g); Re = rot(ax, an)
                we = np.clip(s.bw("lowerarm01." + sd), 0, 1)[:, None]; V = V + we * ((V - je3) @ Re.T + je3 - V)
        V = V.copy(); V[:, 1] -= s.lo; return V * s.k
    def joint(s, bone, end="head"):
        p = s.J[s.bones[bone][end]].copy(); p[1] -= s.lo; return p * s.k
    def tris(s):
        T = []
        for f in s.F:
            for i in range(1, len(f) - 1): T.append((f[0], f[i], f[i + 1]))
        return np.array(T)

def sdf(V, T, lo, hi, h, sigma=1.4):
    """Signed distance on a grid, from the nearest of many points spread over the skin."""
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; N = np.cross(B - A, C - A); ar = np.linalg.norm(N, axis=1) / 2; N /= np.maximum(2 * ar, 1e-12)[:, None]
    keep = np.all(np.maximum(np.maximum(A, B), C) > lo - .05, 1) & np.all(np.minimum(np.minimum(A, B), C) < hi + .05, 1); A, B, C, N, ar = A[keep], B[keep], C[keep], N[keep], ar[keep]
    rng = np.random.default_rng(1); n = np.maximum(1, np.ceil(ar / (h * .7) ** 2).astype(int)); ix = np.repeat(np.arange(len(A)), n); r1 = np.sqrt(rng.random(len(ix))); r2 = rng.random(len(ix))
    P = (1 - r1)[:, None] * A[ix] + (r1 * (1 - r2))[:, None] * B[ix] + (r1 * r2)[:, None] * C[ix]; Np = N[ix]
    dim = np.ceil((hi - lo) / h).astype(int) + 1; g = np.stack(np.meshgrid(*[lo[i] + h * np.arange(dim[i]) for i in range(3)], indexing="ij"), -1).reshape(-1, 3)
    d, i = cKDTree(P).query(g, k=6, workers=2); v = g[:, None, :] - P[i]; sg = np.sign((v * Np[i]).sum(-1).sum(-1)); return gaussian_filter((d[:, 0] * sg).reshape(dim).astype(np.float32), sigma)

if __name__ == "__main__":
    b = Body(); V = b.posed(45); print("height", V[b.used, 1].max())
    for n in ("upperarm01.L", "lowerarm01.L", "wrist.L", "neck01", "neck02", "head", "upperleg01.L", "lowerleg01.L", "foot.L", "spine01", "clavicle.L"): print(n, b.joint(n).round(3))
    T = b.tris(); 
    arms = (b.bw("upperarm01.L") + b.bw("upperarm01.R")) > .5
    for y in np.arange(.75, 1.6, .05):
        m = b.used & ~arms & (abs(V[:, 1] - y) < .012); p = V[m]; print(round(y, 2), "x", p[:, 0].min().round(3), p[:, 0].max().round(3), "z", p[:, 2].min().round(3), p[:, 2].max().round(3))
