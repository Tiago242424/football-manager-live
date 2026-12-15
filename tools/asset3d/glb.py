"""Minimal GLB (glTF 2.0 binary) writer for the build-time asset pipeline. Needs numpy only.

A model is a list of parts; each part is one material slot:
    {"name", "pos" (n,3) float32, "nrm" (n,3) float32, "uv" (n,2) float32 or None, "idx" (m,3) int, "material" index}
Materials are glTF material dicts; their `name` is the slot name the game tints at run time (see Model3D in index.html).
"""
import json, struct
import numpy as np

def write_glb(path, parts, materials, image_bytes=None, image_mime="image/jpeg", extras=None, node_name="asset"):
    bin_ = bytearray(); views = []; accessors = []
    def view(data, target=None):
        while len(bin_) % 4: bin_.append(0)
        v = {"buffer": 0, "byteOffset": len(bin_), "byteLength": len(data)}
        if target: v["target"] = target
        bin_.extend(data); views.append(v); return len(views) - 1
    def acc(arr, ctype, typ, target, minmax=False):
        a = {"bufferView": view(arr.tobytes(), target), "componentType": ctype, "count": int(arr.shape[0] if arr.ndim > 1 else arr.size), "type": typ}
        if minmax: a["min"] = [float(x) for x in arr.min(axis=0)]; a["max"] = [float(x) for x in arr.max(axis=0)]
        accessors.append(a); return len(accessors) - 1
    prims = []
    for p in parts:
        pos = np.ascontiguousarray(p["pos"], dtype="<f4"); nrm = np.ascontiguousarray(p["nrm"], dtype="<f4")
        idx = np.asarray(p["idx"]).reshape(-1); idx = idx.astype("<u2") if len(pos) < 65536 else idx.astype("<u4")
        at = {"POSITION": acc(pos, 5126, "VEC3", 34962, True), "NORMAL": acc(nrm, 5126, "VEC3", 34962)}
        if p.get("uv") is not None: at["TEXCOORD_0"] = acc(np.ascontiguousarray(p["uv"], dtype="<f4"), 5126, "VEC2", 34962)
        prims.append({"attributes": at, "indices": acc(idx, 5123 if idx.dtype.itemsize == 2 else 5125, "SCALAR", 34963), "material": p["material"], "mode": p.get("mode", 4)})
    g = {"asset": {"version": "2.0", "generator": "football-manager-live tools/asset3d"}, "scene": 0, "scenes": [{"nodes": [0]}],
         "nodes": [{"mesh": 0, "name": node_name}], "meshes": [{"name": node_name, "primitives": prims}], "materials": materials,
         "accessors": accessors, "bufferViews": views}
    if extras: g["asset"]["extras"] = extras
    if image_bytes:
        g["images"] = [{"bufferView": view(image_bytes), "mimeType": image_mime, "name": "atlas"}]
        g["samplers"] = [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}]; g["textures"] = [{"sampler": 0, "source": 0}]
    while len(bin_) % 4: bin_.append(0)
    g["buffers"] = [{"byteLength": len(bin_)}]
    js = json.dumps(g, separators=(",", ":")).encode(); js += b" " * (-len(js) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(js) + 8 + len(bin_)))
        f.write(struct.pack("<I4s", len(js), b"JSON")); f.write(js); f.write(struct.pack("<I4s", len(bin_), b"BIN\0")); f.write(bytes(bin_))
    return {"bytes": 28 + len(js) + len(bin_), "triangles": sum(len(np.asarray(p["idx"]).reshape(-1)) // 3 for p in parts if p.get("mode", 4) == 4), "vertices": sum(len(p["pos"]) for p in parts)}

def read_glb(path):
    """Returns (json, bin) so tests and the build can check what was written."""
    b = open(path, "rb").read(); magic, ver, total = struct.unpack_from("<4sII", b, 0); assert magic == b"glTF" and ver == 2 and total == len(b)
    n, _ = struct.unpack_from("<I4s", b, 12); js = json.loads(b[20:20 + n]); m, _ = struct.unpack_from("<I4s", b, 20 + n); return js, b[28 + n:28 + n + m]

# ---------- geometry helpers (y up, metres) ----------
def smooth(points, per=6):
    """Catmull-Rom through the given (r, y) points, `per` samples per span."""
    P = np.asarray(points, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
        for t in np.linspace(0, 1, per, endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-1]); out = np.array(out); out[:, 0] = np.maximum(out[:, 0], 0); return out

def lathe(profile, segs=48, uv_rect=None, flat=False, phase=0.0, ripple=None):
    """Spin an (r, y) profile round the y axis. Normals point to the right of the direction of travel (outside when drawn bottom to top).
    flat=True gives faceted sides (for prisms such as an octagonal plinth). uv_rect = (u0, v0, u1, v1) inside the atlas.
    ripple = (lobes, depth) pushes the radius in and out round the axis (gadroons on a cup); it fades to nothing at both ends of the profile."""
    P = np.asarray(profile, float); n = len(P); d = np.gradient(P, axis=0); nr = np.stack([d[:, 1], -d[:, 0]], 1); nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-9)
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); arc /= max(arc[-1], 1e-9)
    pos, nrm, uv, idx = [], [], [], []; u0, v0, u1, v1 = uv_rect or (0, 0, 1, 1)
    if not flat:
        for s in range(segs + 1):
            a = phase + 2 * np.pi * s / segs; c, sn = np.cos(a), np.sin(a)
            for i in range(n):
                r = P[i, 0] * (1 + ripple[1] * np.sin(np.pi * arc[i]) ** 0.7 * (np.abs(np.cos(ripple[0] * a / 2)) * 2 - 1)) if ripple else P[i, 0]
                pos.append((r * c, P[i, 1], r * sn)); nrm.append((nr[i, 0] * c, nr[i, 1], nr[i, 0] * sn)); uv.append((u0 + (u1 - u0) * s / segs, v0 + (v1 - v0) * (1 - arc[i])))
        for s in range(segs):
            for i in range(n - 1):
                a, b = s * n + i, (s + 1) * n + i; idx += [(a, a + 1, b), (b, a + 1, b + 1)]
        if ripple:   # the analytic normals no longer fit: take them from the surface itself
            G = np.array(pos).reshape(segs + 1, n, 3); A = np.array(nrm).reshape(segs + 1, n, 3); du = np.roll(G[:-1], -1, 0) - np.roll(G[:-1], 1, 0); du = np.vstack([du, du[:1]]); dv = np.gradient(G, axis=1)
            N = np.cross(dv, du); L = np.linalg.norm(N, axis=2, keepdims=True); N = np.where(L > 1e-9, N / np.maximum(L, 1e-12), A); N = np.where(np.sum(N * A, axis=2, keepdims=True) < 0, -N, N); nrm = list(N.reshape(-1, 3))
    else:
        for s in range(segs):
            a0, a1 = phase + 2 * np.pi * s / segs, phase + 2 * np.pi * (s + 1) / segs; am = (a0 + a1) / 2
            for i in range(n - 1):
                (r0, y0), (r1, y1) = P[i], P[i + 1]; t = np.array([r1 - r0, y1 - y0]); t /= max(np.linalg.norm(t), 1e-9); k = np.cos(np.pi / segs)
                fn = (t[1] * k * np.cos(am), -t[0], t[1] * k * np.sin(am)); fn = tuple(np.array(fn) / max(np.linalg.norm(fn), 1e-9)); b = len(pos)
                for (r, y, a, uu, vv) in ((r0, y0, a0, 0, arc[i]), (r1, y1, a0, 0, arc[i + 1]), (r0, y0, a1, 1, arc[i]), (r1, y1, a1, 1, arc[i + 1])):
                    pos.append((r * np.cos(a), y, r * np.sin(a))); nrm.append(fn); uv.append((u0 + (u1 - u0) * (s + uu) * 2 / segs, v0 + (v1 - v0) * (1 - vv)))   # the picture goes round twice; the sampler repeats
                idx += [(b, b + 1, b + 2), (b + 2, b + 1, b + 3)]
    return _fix(np.array(pos, "f4"), np.array(nrm, "f4"), np.array(uv, "f4"), np.array(idx))

def beads(count, ring_r, y, bead_r, segs=8):
    """A ring of small spheres round the y axis (beading on a rim or a foot)."""
    k = np.linspace(0, np.pi, 6); one = lathe(np.column_stack([bead_r * np.sin(k), -bead_r * np.cos(k)]), segs); out = []
    for j in range(count):
        a = 2 * np.pi * j / count; q = dict(one); q["pos"] = one["pos"] + np.array([ring_r * np.cos(a), y, ring_r * np.sin(a)], "f4"); out.append(q)
    return merge(out)

def tube(path, radius, ring=10, uv_rect=None):
    """Round tube along a 3D polyline; radius may be a number or one value per point. Ends are left open (they sit inside other parts)."""
    C = np.asarray(path, float); n = len(C); R = np.full(n, radius) if np.isscalar(radius) else np.asarray(radius, float); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True)
    up = np.array([0, 0, 1.0]); pos, nrm, uv, idx = [], [], [], []; u0, v0, u1, v1 = uv_rect or (0, 0, 1, 1)
    for i in range(n):
        a = np.cross(T[i], up); a /= max(np.linalg.norm(a), 1e-9); b = np.cross(T[i], a)
        for k in range(ring + 1):
            th = 2 * np.pi * k / ring; d = a * np.cos(th) + b * np.sin(th); pos.append(C[i] + d * R[i]); nrm.append(d); uv.append((u0 + (u1 - u0) * k / ring, v0 + (v1 - v0) * i / (n - 1)))
    for i in range(n - 1):
        for k in range(ring):
            a, b = i * (ring + 1) + k, (i + 1) * (ring + 1) + k; idx += [(a, b, a + 1), (a + 1, b, b + 1)]
    return _fix(np.array(pos, "f4"), np.array(nrm, "f4"), np.array(uv, "f4"), np.array(idx))

def strip(path, width_dir, width, uv_rect=None):
    """Flat ribbon along a 3D polyline (drawn double-sided by its material). width_dir is one direction, or one per point for a ribbon that twists."""
    C = np.asarray(path, float); n = len(C); w = np.asarray(width_dir, float); w = np.tile(w, (n, 1)) if w.ndim == 1 else w; w = w / np.linalg.norm(w, axis=1, keepdims=True); T = np.gradient(C, axis=0); N = np.cross(T, w); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    W = np.full(n, width) if np.isscalar(width) else np.asarray(width, float); pos, nrm, uv, idx = [], [], [], []; u0, v0, u1, v1 = uv_rect or (0, 0, 1, 1)
    for i in range(n):
        for s in (-0.5, 0.5): pos.append(C[i] + w[i] * W[i] * s); nrm.append(N[i]); uv.append((u0 + (u1 - u0) * (s + 0.5), v0 + (v1 - v0) * i / (n - 1)))
    for i in range(n - 1): a = i * 2; idx += [(a, a + 1, a + 2), (a + 2, a + 1, a + 3)]
    return _fix(np.array(pos, "f4"), np.array(nrm, "f4"), np.array(uv, "f4"), np.array(idx))

def quad(corners, uv_rect=None):
    c = np.asarray(corners, "f4"); n = np.cross(c[1] - c[0], c[3] - c[0]); n /= np.linalg.norm(n); u0, v0, u1, v1 = uv_rect or (0, 0, 1, 1)
    return {"pos": c, "nrm": np.tile(n, (4, 1)).astype("f4"), "uv": np.array([(u0, v1), (u1, v1), (u1, v0), (u0, v0)], "f4"), "idx": np.array([(0, 1, 2), (0, 2, 3)])}

def _fix(pos, nrm, uv, idx):
    """Make every triangle wind the way its vertex normals face, and drop zero-area triangles (the poles of a lathe)."""
    a, b, c = pos[idx[:, 0]], pos[idx[:, 1]], pos[idx[:, 2]]; fn = np.cross(b - a, c - a); area = np.linalg.norm(fn, axis=1); keep = area > 1e-12
    flip = np.einsum("ij,ij->i", fn, nrm[idx[:, 0]] + nrm[idx[:, 1]] + nrm[idx[:, 2]]) < 0; idx = idx.copy(); idx[flip] = idx[flip][:, [0, 2, 1]]
    return {"pos": pos, "nrm": nrm, "uv": uv, "idx": idx[keep]}

def merge(parts):
    pos, nrm, uv, idx, off = [], [], [], [], 0
    for p in parts: pos.append(p["pos"]); nrm.append(p["nrm"]); uv.append(p["uv"]); idx.append(p["idx"] + off); off += len(p["pos"])
    return {"pos": np.vstack(pos), "nrm": np.vstack(nrm), "uv": np.vstack(uv), "idx": np.vstack(idx)}

def mirror_x(p):
    q = {"pos": p["pos"] * np.array([-1, 1, 1], "f4"), "nrm": p["nrm"] * np.array([-1, 1, 1], "f4"), "uv": p["uv"], "idx": p["idx"][:, [0, 2, 1]]}; return q

# ---------- round 2: primitives for props (same conventions: y up, metres, smooth normals unless said) ----------
def sharp(points):
    """Doubles every inner point of an (r, y) profile so lathe() keeps a hard edge there (a cylinder's rim, a step)."""
    P = [tuple(p) for p in points]; out = [P[0]]
    for p in P[1:-1]: out += [p, p]
    return out + [P[-1]]

def rot(axis, angle):
    a = np.asarray(axis, float); a /= np.linalg.norm(a); c, s = np.cos(angle), np.sin(angle); x, y, z = a
    return np.array([[c + x * x * (1 - c), x * y * (1 - c) - z * s, x * z * (1 - c) + y * s], [y * x * (1 - c) + z * s, c + y * y * (1 - c), y * z * (1 - c) - x * s], [z * x * (1 - c) - y * s, z * y * (1 - c) + x * s, c + z * z * (1 - c)]])

def xf(p, move=None, R=None, scale=None):
    """Copy of a part scaled (positive factors), then turned, then moved."""
    pos = np.asarray(p["pos"], float); nrm = np.asarray(p["nrm"], float)
    if scale is not None:
        sc = np.broadcast_to(np.asarray(scale, float), (3,)); pos = pos * sc; nrm = nrm / sc; nrm = nrm / np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
    if R is not None: pos = pos @ np.asarray(R).T; nrm = nrm @ np.asarray(R).T
    if move is not None: pos = pos + np.asarray(move, float)
    q = dict(p); q["pos"] = pos.astype("f4"); q["nrm"] = nrm.astype("f4"); return q

def rbox(size, r=0.004, segs=2, at=(0, 0, 0)):
    """Box with rounded edges, centred on `at`. size = (x, y, z). r is clamped to the thinnest side."""
    h = np.asarray(size, float) / 2; r = min(r, h.min() * 0.98); th = np.linspace(0, np.pi / 4, segs + 1)
    def coords(hh): e = (hh - r) + r * np.tan(th); return np.concatenate([-e[::-1], e])
    pos, nrm, idx = [], [], []
    for ax in range(3):
        u, v = (ax + 1) % 3, (ax + 2) % 3; cu, cv = coords(h[u]), coords(h[v])
        for sg in (1, -1):
            b = len(pos)
            for a in cu:
                for c in cv:
                    p = np.zeros(3); p[ax] = sg * h[ax]; p[u] = a; p[v] = c; inner = np.clip(p, -(h - r), h - r); d = p - inner; n = d / max(np.linalg.norm(d), 1e-12); pos.append(inner + n * r + np.asarray(at, float)); nrm.append(n)
            nu, nv = len(cu), len(cv)
            for i in range(nu - 1):
                for j in range(nv - 1): a0 = b + i * nv + j; idx += [(a0, a0 + nv, a0 + 1), (a0 + 1, a0 + nv, a0 + nv + 1)]
    return _fix(np.array(pos, "f4"), np.array(nrm, "f4"), np.zeros((len(pos), 2), "f4"), np.array(idx))

def cyl(r, y0, y1, segs=24, r1=None, at=(0, 0, 0)):
    """Closed cylinder (or cone frustum with r1 at the top) standing on the y axis, hard rims."""
    r1 = r if r1 is None else r1; return xf(lathe(sharp([(0, y0), (r, y0), (r1, y1), (0, y1)]), segs), move=at)

def rod(p0, p1, r, ring=10, r1=None):
    """Closed cylinder from point p0 to point p1."""
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float); d = p1 - p0; L = np.linalg.norm(d); d = d / L; y = np.array([0, 1.0, 0]); ax = np.cross(y, d); s = np.linalg.norm(ax)
    R = np.eye(3) if s < 1e-9 and d[1] > 0 else rot((1, 0, 0), np.pi) if s < 1e-9 else rot(ax / s, np.arctan2(s, d[1]))
    return xf(cyl(r, 0, L, ring, r1), move=p0, R=R)

def ball(r, at=(0, 0, 0), segs=16, rings=9, squash=(1, 1, 1)):
    k = np.linspace(0, np.pi, rings); return xf(lathe(np.column_stack([r * np.sin(k), -r * np.cos(k)]), segs), move=at, scale=squash)

def pipe(path, radius, ring=10, per=6):
    """Round tube through the given 3D points, smoothed (Catmull-Rom) and closed with a small ball at each end."""
    P = np.asarray(path, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []
    for i in range(len(P) - 1):
        p0, p1, p2, p3 = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
        for t in np.linspace(0, 1, per, endpoint=False): out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-1]); out = np.array(out); return merge([tube_any(out, radius, ring), ball(radius, out[0], ring, 5), ball(radius, out[-1], ring, 5)])

def tube_any(path, radius, ring=10):
    """Like tube(), but for paths that run in any direction (the frame is carried along the path, so it never flips)."""
    C = np.asarray(path, float); n = len(C); T = np.gradient(C, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-12)
    a = np.cross(T[0], (0, 0, 1.0)); a = np.cross(T[0], (0, 1.0, 0)) if np.linalg.norm(a) < 0.2 else a; a /= np.linalg.norm(a); pos, nrm, idx = [], [], []
    for i in range(n):
        a = a - T[i] * np.dot(a, T[i]); a /= np.linalg.norm(a); b = np.cross(T[i], a)
        for k in range(ring + 1): th = 2 * np.pi * k / ring; d = a * np.cos(th) + b * np.sin(th); pos.append(C[i] + d * radius); nrm.append(d)
    for i in range(n - 1):
        for k in range(ring): p, q = i * (ring + 1) + k, (i + 1) * (ring + 1) + k; idx += [(p, q, p + 1), (p + 1, q, q + 1)]
    return _fix(np.array(pos, "f4"), np.array(nrm, "f4"), np.zeros((len(pos), 2), "f4"), np.array(idx))

def grid(fn, nu, nv):
    """Surface from fn(u, v) -> (x, y, z) for u, v in 0..1; normals from the surface. Draw it with a double-sided material."""
    U, V = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing="ij"); G = np.array([[fn(U[i, j], V[i, j]) for j in range(nv)] for i in range(nu)], float)
    N = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12); idx = []
    for i in range(nu - 1):
        for j in range(nv - 1): a = i * nv + j; idx += [(a, a + nv, a + 1), (a + 1, a + nv, a + nv + 1)]
    return _fix(G.reshape(-1, 3).astype("f4"), N.reshape(-1, 3).astype("f4"), np.column_stack([U.ravel(), V.ravel()]).astype("f4"), np.array(idx))

def lines(segments):
    """Thin lines (glTF mode 1) for nets: segments is a list of (p0, p1). The part must carry "mode": 1."""
    P = np.asarray(segments, "f4").reshape(-1, 3); return {"pos": P, "nrm": np.tile(np.array([0, 1, 0], "f4"), (len(P), 1)), "uv": np.zeros((len(P), 2), "f4"), "idx": np.arange(len(P)).reshape(-1, 2), "mode": 1}

def mat(name, rgb, rough=0.5, metal=0.0, double=False, alpha=None, tex=False):
    m = {"name": name, "pbrMetallicRoughness": {"baseColorFactor": [rgb[0], rgb[1], rgb[2], 1 if alpha is None else alpha], "metallicFactor": float(metal), "roughnessFactor": float(rough)}}
    if tex: m["pbrMetallicRoughness"] = {"baseColorTexture": {"index": 0}, "metallicFactor": float(metal), "roughnessFactor": float(rough)}
    if double: m["doubleSided"] = True
    if alpha is not None: m["alphaMode"] = "BLEND"
    return m

def save(path, slots, title, node, image_bytes=None, budget=600_000):
    """slots = [(material dict, [parts...]), ...]: one primitive per slot. Parts with no geometry are skipped. Fails over the size budget."""
    parts, mats = [], []
    for m, ps in slots:
        ps = [p for p in ps if p is not None]
        if not ps: continue
        mode = ps[0].get("mode", 4); g = merge(ps) if mode == 4 else {"pos": np.vstack([p["pos"] for p in ps]), "nrm": np.vstack([p["nrm"] for p in ps]), "uv": np.vstack([p["uv"] for p in ps]), "idx": np.arange(sum(len(p["pos"]) for p in ps)).reshape(-1, 2)}
        if not m.get("pbrMetallicRoughness", {}).get("baseColorTexture") and not m.get("extras", {}).get("uv"): g["uv"] = None   # extras.uv keeps the 0..1 mapping for a picture the game lays on at run time
        g.update(name=m["name"], material=len(mats)); 
        if mode != 4: g["mode"] = mode
        parts.append(g); mats.append(m)
    info = write_glb(path, parts, mats, image_bytes, extras={"title": title, "licence": "Original work for football-manager-live; no third-party geometry or textures", "slots": [m["name"] for m in mats], "units": "metres, y up, origin at the centre of the base"}, node_name=node)
    assert info["bytes"] < budget, f"{path}: {info['bytes']} bytes is over the {budget} budget"
    lo = np.min([p["pos"].min(axis=0) for p in parts], axis=0); hi = np.max([p["pos"].max(axis=0) for p in parts], axis=0); info["size"] = [round(float(x), 3) for x in (hi - lo)]; info["slots"] = [m["name"] for m in mats]; return info

def net(p00, p10, p01, p11, nu, nv):
    """Net between four corners as thin lines: nu cells one way, nv the other. Two corners may coincide (a triangular side net)."""
    c = [np.asarray(p, float) for p in (p00, p10, p01, p11)]; P = lambda u, v: c[0] * (1 - u) * (1 - v) + c[1] * u * (1 - v) + c[2] * (1 - u) * v + c[3] * u * v; seg = []
    for i in range(nu + 1):
        for j in range(nv): seg.append((P(i / nu, j / nv), P(i / nu, (j + 1) / nv)))
    for j in range(nv + 1):
        for i in range(nu): seg.append((P(i / nu, j / nv), P((i + 1) / nu, j / nv)))
    return lines([s for s in seg if np.linalg.norm(s[0] - s[1]) > 1e-6])
