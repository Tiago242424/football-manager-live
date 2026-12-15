# Modular stadium kit for football-manager-live, modelled in Blender and exported as GLB.
#
#   Mac:        blender -b -P tools/blender/build_stadium.py -- --out art/3d/stadium
#   Workspace:  python3 tools/blender/build_stadium.py --out art/3d/stadium      (pip bpy 5.3 in a venv)
#
# Only Blender's bundled Python and the standard library are used.
# Writes, into --out:
#   mod-*.glb            the modules on their own (stand 1/2/3 tiers, corner, roof, pylon, main stand, scoreboard, scaffold, crane)
#   level-1..5.glb       the five stadium levels assembled from the modules, AO baked into vertex colours
#   level-1..5.json      capacity, seat-row anchors for the crowd billboards, masts, stand backs
#   construction-2..5.glb cranes and scaffold for the build towards that level
# Game axes: pitch centre at the origin, x along the pitch (goal lines +-52.5), z across it, y up, metres.
# Material slots: concrete, seats (club colour), roof_steel, glass, ad_band, wall, lamp, screen, crane.
import bpy, bmesh, math, json, os, sys

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = "art/3d/stadium"; NO_AO = "--no-ao" in argv
if "--out" in argv: OUT = argv[argv.index("--out") + 1]
os.makedirs(OUT, exist_ok=True)

MATS = {   # name: (sRGB colour, metallic, roughness)
    "concrete": ("#9a9ea3", 0.0, 0.9), "seats": ("#c8102e", 0.0, 0.6), "roof_steel": ("#d5dade", 0.6, 0.45), "glass": ("#9fc4dc", 0.2, 0.1),
    "ad_band": ("#1b2430", 0.0, 0.5), "wall": ("#2c3440", 0.0, 0.8), "lamp": ("#fffbe6", 0.0, 0.3), "screen": ("#10161e", 0.1, 0.2), "crane": ("#f2b21b", 0.3, 0.5)}
ROW, SEAT = 0.82, 0.55
SIDE_F, END_F, SIDE_L, END_L = 41.0, 60.0, 120.0, 82.0
CAPACITY = [4000, 12000, 25000, 45000, 70000]

def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1.0]

class Mesh:
    def __init__(s): s.v = []; s.f = []
    def poly(s, pts, mat):
        i = len(s.v); s.v.extend(pts); s.f.append((list(range(i, i + len(pts))), mat))
    def box(s, mat, c, size, ry=0.0, rx=0.0):
        hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2; cy, sy, cx, sx = math.cos(ry), math.sin(ry), math.cos(rx), math.sin(rx)
        def P(x, y, z):
            y, z = y * cx - z * sx, y * sx + z * cx
            return (c[0] + x * cy + z * sy, c[1] + y, c[2] - x * sy + z * cy)
        V = [P(x, y, z) for x in (-hx, hx) for y in (-hy, hy) for z in (-hz, hz)]
        for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)): s.poly([V[k] for k in q], mat)
    def frustum(s, mat, x, z, h, b0, b1):
        V = [(x + sx * b, y, z + sz * b) for (y, b) in ((0, b0), (h, b1)) for (sx, sz) in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for q in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7), (3, 2, 1, 0)): s.poly([V[k] for k in q], mat)
    def sweep(s, prof, frames, caps=True, capmat="concrete"):
        # prof: [(d, y, mat_of_edge_to_next)] closed; frames: [(px, pz, ox, oz)] point on the front line and outward unit vector
        P = lambda fr, d, y: (fr[0] + fr[2] * d, y, fr[1] + fr[3] * d); n = len(prof)
        for a, b in zip(frames, frames[1:]):
            for i in range(n):
                p, q = prof[i], prof[(i + 1) % n]; s.poly([P(a, p[0], p[1]), P(a, q[0], q[1]), P(b, q[0], q[1]), P(b, p[0], p[1])], p[2])
        if caps:
            s.poly([P(frames[0], p[0], p[1]) for p in prof], capmat); s.poly([P(frames[-1], p[0], p[1]) for p in reversed(prof)], capmat)

# ---------- stand plan (tiers) ----------
def plan(rows_list, start_row=0):
    out, prev = [], None
    for t, rows in enumerate(rows_list):
        rise = ROW * math.tan(math.radians((24, 30, 34)[t]))
        if t == 0: d0, y0 = 0.0, 1.2
        else: d0, y0 = prev["outer"] - 2.4, prev["top"] + 4.2
        tr = dict(rows=rows, rise=rise, d0=d0, y0=y0, depth=rows * ROW, top=y0 + rows * rise, lb=prev["outer"] if prev else None, skip=start_row if t == 0 else 0)
        tr["outer"] = d0 + tr["depth"] + 0.6; out.append(tr); prev = tr
    return out

def tier_prof(tr):
    d0, y0, r0 = tr["d0"], tr["y0"], tr["skip"]; pts = []
    if tr["lb"] is None:
        ys = y0 + r0 * tr["rise"]; pts += [(d0, 0, "wall"), (d0, ys, "concrete")] if not r0 else [(d0, 0, "wall"), (d0, ys, "concrete"), ]
        if r0: pts[-1] = (d0, ys, "concrete"); pts.append((d0 + r0 * ROW, ys, "concrete"))
    else:
        pts += [(d0, y0 - 1.4, "ad_band"), (d0, y0, "concrete")]
    for r in range(r0, tr["rows"]):
        y = y0 + (r + 1) * tr["rise"]; pts.append((d0 + r * ROW, y, "seats"))
        if r < tr["rows"] - 1: pts.append((d0 + (r + 1) * ROW, y, "concrete"))
    e = d0 + tr["depth"]; pts += [(e, tr["top"], "concrete"), (e, tr["top"] + 1.4, "concrete"), (tr["outer"], tr["top"] + 1.4, "concrete")]
    if tr["lb"] is None: pts.append((tr["outer"], 0, "concrete"))
    else: pts += [(tr["outer"], 0, "concrete"), (tr["lb"], 0, "concrete"), (tr["lb"], y0 - 1.4, "concrete")]
    return pts

def straight(side, a, b):   # frames along a front line from a to b (coordinates along the line)
    if side == "S": return [(a, SIDE_F, 0, 1), (b, SIDE_F, 0, 1)]
    if side == "N": return [(a, -SIDE_F, 0, -1), (b, -SIDE_F, 0, -1)]
    if side == "E": return [(END_F, a, 1, 0), (END_F, b, 1, 0)]
    return [(-END_F, a, -1, 0), (-END_F, b, -1, 0)]

def arc(sx, sz, n=6):
    a0, a1 = math.atan2(sz, 0), (0.0 if sx > 0 else math.pi)
    if abs(a1 - a0) > math.pi: a1 += 2 * math.pi if a1 < a0 else -2 * math.pi
    return [(sx * END_F, sz * SIDE_F, math.cos(a0 + (a1 - a0) * k / n), math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]

SIDECODE = {"N": 0, "S": 0, "W": 1, "E": 2, "C": 0}
def anchors(P, frames, side, out):
    for ti, tr in enumerate(P):
        for r in range(tr["skip"], tr["rows"]):
            d, y = tr["d0"] + r * ROW + 0.4, tr["y0"] + (r + 1) * tr["rise"]
            for fa, fb in zip(frames, frames[1:]):
                A = (fa[0] + fa[2] * d, y, fa[1] + fa[3] * d); B = (fb[0] + fb[2] * d, y, fb[1] + fb[3] * d)
                if math.dist(A, B) > 1.2: out.append({"a": [round(v, 2) for v in A], "b": [round(v, 2) for v in B], "side": SIDECODE[side], "tier": ti, "row": r})

def stand(m, side, rows, a, b, rowsout=None, skip=0):
    P = plan(rows, skip); fr = straight(side, a, b)
    for tr in P: m.sweep(tier_prof(tr), fr)
    if rowsout is not None: anchors(P, fr, side, rowsout)
    return P

def corner(m, sx, sz, rows, rowsout=None):
    P = plan(rows); fr = arc(sx, sz)
    for tr in P: m.sweep(tier_prof(tr), fr)
    if rowsout is not None: anchors(P, fr, "C", rowsout)
    return P

def roof(m, bev, P, frames, rafters=True, glassfront=True):
    top = max(t["top"] for t in P) + 1.4; ob = P[-1]["outer"] + 0.4; df = max(-1.0, ob * 0.18); dm = df + (ob - df) * 0.35
    yb, yf = top + 7.0, top + 5.0; ym = yf + (yb - yf) * 0.35
    m.sweep([(df, yf, "roof_steel"), (dm, ym, "roof_steel"), (ob, yb, "roof_steel"), (ob, yb + 0.6, "glass" if glassfront else "roof_steel"), (dm, ym + 0.6, "roof_steel"), (df, yf + 0.6, "ad_band")], frames)
    if glassfront: m.sweep([(df + 0.3, yf + 0.62, "glass"), (dm, ym + 0.62, "glass"), (dm, ym + 0.7, "glass"), (df + 0.3, yf + 0.7, "glass")], frames)
    if rafters and len(frames) == 2:
        (ax, az, ox, oz), (bx, bz, _, _) = frames; L = math.hypot(bx - ax, bz - az); tx, tz = (bx - ax) / L, (bz - az) / L; ry = math.atan2(ox, oz)
        k = 0.0
        while k <= L + 0.01:
            px, pz = ax + tx * k, az + tz * k; md = (df + ob) / 2
            bev.box("roof_steel", (px + ox * md, (yf + yb) / 2 - 0.9, pz + oz * md), (0.4, 1.4, ob - df), ry, -math.atan2(yb - yf, ob - df))
            if k % 16 < 0.1: bev.box("roof_steel", (px + ox * ob, yb / 2, pz + oz * ob), (0.7, yb, 0.7), ry)
            k += 8.0
    return yf

def pylon(m, bev, x, z, h):
    bev.frustum("roof_steel", x, z, h, 1.3, 0.55); yaw = math.atan2(-x, -z)
    bev.box("roof_steel", (x, h + 2.5, z), (11, 7, 0.6), yaw, 0.35)
    fx, fz = math.sin(yaw) * 0.45, math.cos(yaw) * 0.45
    m.box("lamp", (x + fx, h + 2.6 + 0.2, z + fz), (10.2, 6.2, 0.15), yaw, 0.35)
    return [round(x, 2), round(h + 2.5, 2), round(z, 2)]

def scoreboard(m, bev, x, y, z, ry, w=16.0, hgt=7.0, legs=True):
    bev.box("roof_steel", (x, y, z), (w + 0.8, hgt + 0.8, 1.0), ry)
    m.box("screen", (x - math.sin(ry) * 0.55, y, z - math.cos(ry) * 0.55), (w, hgt, 0.12), ry)
    if legs:
        for e in (-1, 1): bev.box("roof_steel", (x + math.cos(ry) * e * w * 0.35, (y - hgt / 2) / 2, z - math.sin(ry) * e * w * 0.35), (0.8, y - hgt / 2, 0.8), ry)

def tunnel(m, bev, P):   # players' tunnel through the front rows of the main stand (S side, centre)
    z0 = SIDE_F; hw = 3.0
    for e in (-1, 1): bev.box("concrete", (e * (hw + 0.3), 1.6, z0 - 1.5), (0.6, 3.2, 7.0))
    bev.box("roof_steel", (0, 3.35, z0 - 2.0), (2 * hw + 1.2, 0.3, 8.0))
    m.box("wall", (0, 1.5, z0 + 3.2), (2 * hw, 3.0, 0.2))
    # directors' box: a glass front across the back of the top tier
    tr = P[-1]; d = tr["outer"] - 0.2
    m.box("glass", (0, tr["top"] + 2.4, z0 + d), (36, 2.0, 0.3)); bev.box("concrete", (0, tr["top"] + 3.7, z0 + d + 1.5), (38, 0.6, 3.6))

def main_stand(m, bev, rows, rowsout=None):
    s0 = stand(m, "S", rows, -SIDE_L / 2, -3.0, rowsout)
    stand(m, "S", rows, 3.0, SIDE_L / 2, rowsout)
    stand(m, "S", rows, -3.0, 3.0, rowsout, skip=5)
    tunnel(m, bev, s0); return s0

def scaffold(m, bev, x, z, ry, L, H):
    cy, sy = math.cos(ry), math.sin(ry); n = max(2, int(L / 3)); lv = max(2, int(H / 2.5))
    for i in range(n + 1):
        u = -L / 2 + L * i / n
        for w in (0, 1.4): bev.box("roof_steel", (x + u * cy + w * sy, H / 2, z - u * sy + w * cy), (0.12, H, 0.12), ry)
    for j in range(1, lv + 1):
        y = H * j / lv; m.box("crane", (x + 0.7 * sy, y, z + 0.7 * cy), (L, 0.08, 1.5), ry); bev.box("roof_steel", (x, y + 1.0, z), (L, 0.1, 0.1), ry)

def crane(m, bev, x, z, h, yaw):
    bev.box("crane", (x, h / 2, z), (2.0, h, 2.0)); cy, sy = math.cos(yaw), math.sin(yaw)
    bev.box("crane", (x + cy * 18, h + 1.2, z - sy * 18), (52, 1.6, 1.6), yaw); bev.box("concrete", (x - cy * 9, h + 0.4, z + sy * 9), (4, 2.4, 3), yaw)
    bev.box("crane", (x, h + 4.5, z), (1.2, 7, 1.2)); m.box("glass", (x + cy * 2, h - 1.2, z - sy * 2), (2.2, 2.2, 2.2), yaw)
    m.box("roof_steel", (x + cy * 32, h - 10, z - sy * 32), (0.1, 22, 0.1), yaw)

# ---------- levels ----------
def level(n):
    m, bev, rows, masts, backs, screens = Mesh(), Mesh(), [], [], [], []
    def back(side, P, L): backs.append({"side": side, "d": round(P[-1]["outer"] + 2.5, 2), "len": L, "h": round(P[-1]["top"] + 1.4, 2)})
    if n == 1:
        P = main_stand(m, bev, [18], rows); back("S", P, SIDE_L)
        roof(m, bev, P, straight("S", -SIDE_L / 2, SIDE_L / 2))
        for (side, a, b) in (("N", -SIDE_L / 2, SIDE_L / 2), ("E", -END_L / 2, END_L / 2), ("W", -END_L / 2, END_L / 2)):   # grass banks behind a low wall
            stand(m, side, [3], a, b)
        for sx in (-1, 1):
            for sz in (-1, 1): masts.append(pylon(m, bev, sx * 66, sz * 50, 26))
        scoreboard(m, bev, END_F + 8, 9, 0, math.pi / 2, 10, 4.5)
    elif n == 2:
        P = main_stand(m, bev, [16], rows); back("S", P, SIDE_L); roof(m, bev, P, straight("S", -SIDE_L / 2, SIDE_L / 2))
        for side, L in (("N", SIDE_L), ("E", END_L), ("W", END_L)): Q = stand(m, side, [16], -L / 2, L / 2, rows); back(side, Q, L)
        for sx in (-1, 1):
            for sz in (-1, 1): masts.append(pylon(m, bev, sx * 78, sz * 62, 32))
        scoreboard(m, bev, END_F + 20, 14, 0, math.pi / 2, 12, 5)
    else:
        side_rows = {3: [16, 14], 4: [20, 18], 5: [20, 18, 18]}[n]; end_rows = {3: [20], 4: [20, 18], 5: [20, 18, 18]}[n]; cor_rows = {3: [16], 4: [20, 18], 5: [20, 18, 18]}[n]
        P = main_stand(m, bev, side_rows, rows); back("S", P, SIDE_L)
        Q = stand(m, "N", side_rows, -SIDE_L / 2, SIDE_L / 2, rows); back("N", Q, SIDE_L)
        E = [stand(m, s, end_rows, -END_L / 2, END_L / 2, rows) for s in ("E", "W")]; back("E", E[0], END_L); back("W", E[1], END_L)
        Cs = [corner(m, sx, sz, cor_rows, rows) for sx in (-1, 1) for sz in (-1, 1)]
        if n == 3:
            roof(m, bev, P, straight("S", -SIDE_L / 2, SIDE_L / 2))
            for sx in (-1, 1):
                for sz in (-1, 1): masts.append(pylon(m, bev, sx * (END_F + 30), sz * (SIDE_F + 30), 44))
            scoreboard(m, bev, END_F + E[0][-1]["outer"] - 4, E[0][-1]["top"] + 8, 0, math.pi / 2, 14, 6)
        elif n == 4:
            for side in ("S", "N"): roof(m, bev, P, straight(side, -SIDE_L / 2, SIDE_L / 2))
            for sx in (-1, 1):
                for sz in (-1, 1): masts.append(pylon(m, bev, sx * (END_F + 44), sz * (SIDE_F + 44), 52))
            scoreboard(m, bev, END_F + E[0][-1]["outer"] - 4, E[0][-1]["top"] + 9, 0, math.pi / 2, 16, 7)
        else:
            for side, L in (("S", SIDE_L), ("N", SIDE_L), ("E", END_L), ("W", END_L)): yf = roof(m, bev, P, straight(side, -L / 2, L / 2))
            for sx in (-1, 1):
                for sz in (-1, 1): roof(m, bev, P, arc(sx, sz), rafters=False)
            df = max(-1.0, (P[-1]["outer"] + 0.4) * 0.18)
            for side, ry in (("S", math.pi), ("N", 0.0)):   # roof-edge floodlights
                sg = 1 if side == "S" else -1; m.box("lamp", (0, yf - 0.3, sg * (SIDE_F + df + 0.4)), (110, 0.6, 0.5), ry); masts.append([0, round(yf, 2), sg * (SIDE_F + df)])
            for e in (-1, 1):   # two big screens hung under the end roofs
                x = e * (END_F + df + 1.5); scoreboard(m, bev, x, yf - 6, 0, -e * math.pi / 2, 24, 9, legs=False); screens.append([round(x, 2), round(yf - 6, 2), 0])
    seats = 0
    for r in rows: L = math.dist(r["a"], r["b"]); seats += int(L / SEAT) - int(L / SEAT) // 13
    return m, bev, {"level": n, "capacity": CAPACITY[n - 1], "seats": seats, "rows": rows, "masts": masts, "screens": screens, "backs": backs}

def construction(n, J):   # cranes and scaffold behind the stands of the level being built
    m, bev = Mesh(), Mesh()
    for b in J["backs"]:
        o = {"S": (0, 1), "N": (0, -1), "E": (1, 0), "W": (-1, 0)}[b["side"]]; F = SIDE_F if b["side"] in "SN" else END_F
        x, z = o[0] * (F + b["d"]), o[1] * (F + b["d"]); ry = math.atan2(o[0], o[1])
        scaffold(m, bev, x, z, ry, b["len"] * 0.8, b["h"])
    R = 70 + 12 * n
    crane(m, bev, R, -R * 0.55, 44 + 6 * n, math.radians(160)); crane(m, bev, -R, R * 0.55, 44 + 6 * n, math.radians(-20))
    return m, bev

# ---------- Blender ----------
def material(name):
    mt = bpy.data.materials.get(name)
    if mt: return mt
    mt = bpy.data.materials.new(name); b = mt.node_tree.nodes.get("Principled BSDF"); c, me, ro = MATS[name]
    b.inputs["Base Color"].default_value = lin(c); b.inputs["Metallic"].default_value = me; b.inputs["Roughness"].default_value = ro
    if name in ("lamp", "screen"):
        b.inputs["Emission Color"].default_value = lin(c); b.inputs["Emission Strength"].default_value = 1.0 if name == "lamp" else 0.2
    if name == "glass": b.inputs["Alpha"].default_value = 0.55; mt.surface_render_method = "BLENDED" if hasattr(mt, "surface_render_method") else None
    return mt

def to_obj(name, mesh, bevel=False):
    names = sorted({f[1] for f in mesh.f}); idx = {k: i for i, k in enumerate(names)}
    me = bpy.data.meshes.new(name); me.from_pydata([(x, -z, y) for (x, y, z) in mesh.v], [], [f[0] for f in mesh.f])
    for k in names: me.materials.append(material(k))
    for p, f in zip(me.polygons, mesh.f): p.material_index = idx[f[1]]
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.001); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=0.001)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if bevel:
        md = ob.modifiers.new("bev", "BEVEL"); md.width = 0.08; md.segments = 1; md.limit_method = "ANGLE"
    return ob

def uvs(ob):   # box projection, 4 m per tile, so the atlas tiles repeat at the same scale everywhere
    me = ob.data; uv = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        n = p.normal; ax = max(range(3), key=lambda i: abs(n[i]))
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co; a, b = [(co[1], co[2]), (co[0], co[2]), (co[0], co[1])][ax]
            uv.data[li].uv = (a / 4.0, b / 4.0)

def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for me in list(bpy.data.meshes): bpy.data.meshes.remove(me)

def bake_ao(ob):
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 12
    ob.data.color_attributes.new("AO", "BYTE_COLOR", "CORNER"); ob.data.color_attributes.active_color = ob.data.color_attributes["AO"]
    bpy.ops.mesh.primitive_plane_add(size=900); ground = bpy.context.active_object
    if not sc.world: sc.world = bpy.data.worlds.new("w")
    sc.world.light_settings.distance = 12.0
    for o in bpy.context.scene.objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    sc.render.bake.target = "VERTEX_COLORS"; bpy.ops.object.bake(type="AO")
    bpy.data.objects.remove(ground, do_unlink=True)

def export(path, meshes, ao=True):
    clear(); objs = [to_obj("plain", meshes[0]), to_obj("bev", meshes[1], True)]
    objs = [o for o in objs if len(o.data.polygons)]
    for o in bpy.context.scene.objects: o.select_set(False)
    for o in objs:
        o.select_set(True); bpy.context.view_layer.objects.active = o
        for md in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=md.name)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active; ob.name = os.path.basename(path)[:-4]; uvs(ob)
    if ao and not NO_AO: bake_ao(ob)
    bpy.ops.object.select_all(action="DESELECT"); ob.select_set(True)
    kw = dict(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_apply=True, export_texcoord=True, export_normals=True,
              export_materials="EXPORT", export_extras=False, export_vertex_color="ACTIVE" if ao and not NO_AO else "NONE", export_colors=bool(ao and not NO_AO),
              export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True)
    ok = {pr.identifier for pr in bpy.ops.export_scene.gltf.get_rna_type().properties}   # option names differ between Blender versions
    bpy.ops.export_scene.gltf(**{k: v for k, v in kw.items() if k in ok})
    sz = os.path.getsize(path); tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    print(f"{path}: {sz / 1024:.0f} KB, {tris} triangles"); assert sz < 1.5 * 1024 * 1024, path + " is over 1.5 MB"
    return sz, tris

def modules():
    def one(fn):
        m, b = Mesh(), Mesh(); fn(m, b); return (m, b)
    out = {
        "mod-stand-1": one(lambda m, b: stand(m, "S", [16], -15, 15)), "mod-stand-2": one(lambda m, b: stand(m, "S", [20, 18], -15, 15)),
        "mod-stand-3": one(lambda m, b: stand(m, "S", [20, 18, 18], -15, 15)), "mod-corner": one(lambda m, b: corner(m, 1, 1, [20, 18])),
        "mod-roof": one(lambda m, b: roof(m, b, plan([20, 18]), straight("S", -15, 15))), "mod-pylon": one(lambda m, b: pylon(m, b, 0, 0, 40)),
        "mod-mainstand": one(lambda m, b: main_stand(m, b, [16])), "mod-scoreboard": one(lambda m, b: scoreboard(m, b, 0, 14, 0, 0)),
        "mod-scaffold": one(lambda m, b: scaffold(m, b, 0, 0, 0, 30, 16)), "mod-crane": one(lambda m, b: crane(m, b, 0, 0, 50, 0))}
    for k, v in out.items(): export(os.path.join(OUT, k + ".glb"), v, ao=False)

if __name__ == "__main__":
    report = {}
    if "--levels-only" not in argv: modules()
    for n in range(1, 6):
        m, b, J = level(n); sz, tris = export(os.path.join(OUT, f"level-{n}.glb"), (m, b))
        J["kb"] = round(sz / 1024); J["tris"] = tris
        with open(os.path.join(OUT, f"level-{n}.json"), "w") as f: json.dump(J, f, separators=(",", ":"))
        report[n] = (J["seats"], J["kb"], tris)
        if n >= 2: export(os.path.join(OUT, f"construction-{n}.glb"), construction(n, J), ao=False)
    for n, (s, kb, t) in report.items(): print(f"level {n}: {s} seats modelled, {kb} KB, {t} triangles")
