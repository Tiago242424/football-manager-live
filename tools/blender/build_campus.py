# The club's training grounds ("Club > Facilities"), modelled in Blender and exported as GLB.
#
#   Mac:        blender -b -P tools/blender/build_campus.py -- --out art/3d/campus
#   Workspace:  /tmp/bpyenv/bin/python tools/blender/build_campus.py --out art/3d/campus      (pip bpy in a venv)
#
# Only Blender's bundled Python and the standard library are used.
# Writes, into --out:
#   base.glb                 ground, road with a roundabout, car park and cars, paths, perimeter trees, the crest lawn
#   <fac>-<n>.glb            one facility at one level, already placed on the campus (training, coaching, medical, scouting: 0..5; youth: 1..5)
#   campus.json              label anchors per facility and level, the crest lawn, pitch centres (for the night lights), sizes
# Game axes: campus centre at the origin, x east, z south (towards the camera), y up, metres.
# Material slots: ground, lawn, grass_a, grass_b, line, road, road_mark, path, kerb, wall, wall2, roof, glass, window, club, steel, lamp,
#   trunk, leaf, leaf2, water, cross, wood, car_a, car_b, car_c, car_d, seat, dish, track. The game tints `club` and `seat` with the club colours,
#   and lights `window` and `lamp` at night.
import bpy, bmesh, math, json, os, sys

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
OUT = "art/3d/campus"; NO_AO = "--no-ao" in argv
if "--out" in argv: OUT = argv[argv.index("--out") + 1]
os.makedirs(OUT, exist_ok=True)

MATS = {   # name: (sRGB colour, metallic, roughness)
    "ground": ("#6fae50", 0, 1), "lawn": ("#93cc70", 0, 1), "grass_a": ("#52b947", 0, 0.95), "grass_b": ("#43a23b", 0, 0.95), "line": ("#f7f7f2", 0, 0.8),
    "road": ("#6a727c", 0, 0.9), "road_mark": ("#f2f2ea", 0, 0.8), "path": ("#e4ddcc", 0, 0.95), "kerb": ("#cfd3d6", 0, 0.9),
    "wall": ("#f4f3ef", 0, 0.75), "wall2": ("#d9dde2", 0, 0.75), "roof": ("#4b5562", 0.1, 0.7), "glass": ("#8fcbea", 0.2, 0.12), "window": ("#2d4560", 0.1, 0.25),
    "club": ("#c8102e", 0, 0.6), "steel": ("#c4cad1", 0.6, 0.4), "lamp": ("#fff6d2", 0, 0.3), "trunk": ("#6e4c2e", 0, 1), "leaf": ("#3d8e3a", 0, 0.95),
    "leaf2": ("#5aa947", 0, 0.95), "water": ("#47c2ea", 0.1, 0.1), "cross": ("#e2413b", 0, 0.6), "wood": ("#b07a44", 0, 0.8),
    "car_a": ("#e8e8e8", 0.3, 0.4), "car_b": ("#2f4b7c", 0.3, 0.4), "car_c": ("#b8262c", 0.3, 0.4), "car_d": ("#2a2d33", 0.3, 0.4),
    "seat": ("#c8102e", 0, 0.6), "dish": ("#eef1f4", 0.2, 0.5), "track": ("#c2613f", 0, 0.95)}

class Mesh:
    def __init__(s): s.v = []; s.f = []
    def poly(s, pts, mat):
        i = len(s.v); s.v.extend(pts); s.f.append((list(range(i, i + len(pts))), mat))
    def box(s, mat, c, size, ry=0.0, top=None):
        hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2; cy, sy = math.cos(ry), math.sin(ry)
        P = lambda x, y, z: (c[0] + x * cy + z * sy, c[1] + y, c[2] - x * sy + z * cy)
        V = [P(x, y, z) for x in (-hx, hx) for y in (-hy, hy) for z in (-hz, hz)]
        for k, q in enumerate(((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))):
            s.poly([V[j] for j in q], top if (top and k == 3) else mat)
    def rect(s, mat, x0, z0, x1, z1, y=0.0):   # flat on the ground, facing up
        s.poly([(x0, y, z0), (x0, y, z1), (x1, y, z1), (x1, y, z0)], mat)
    def disc(s, mat, x, z, r, y=0.0, n=24, r0=0.0):
        P = lambda a, rr: (x + rr * math.cos(a), y, z + rr * math.sin(a))
        for i in range(n):
            a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            if r0: s.poly([P(a, r0), P(b, r0), P(b, r), P(a, r)], mat)
            else: s.poly([(x, y, z), P(b, r), P(a, r)], mat)
    def prism(s, mat, x, z, y0, y1, r0, r1, n=8, capmat=None):   # a cylinder or a cone frustum
        A = [(x + r0 * math.cos(2 * math.pi * i / n), y0, z + r0 * math.sin(2 * math.pi * i / n)) for i in range(n)]
        B = [(x + r1 * math.cos(2 * math.pi * i / n), y1, z + r1 * math.sin(2 * math.pi * i / n)) for i in range(n)]
        for i in range(n):
            j = (i + 1) % n; s.poly([A[i], B[i], B[j], A[j]], mat)
        if r1 > 0: s.poly(list(reversed(B)), capmat or mat)
    def blob(s, mat, x, y, z, r):   # a low-poly tree crown: an octahedron stretched a little
        T, Bm = (x, y + r * 1.15, z), (x, y - r * 0.8, z); E = [(x + r * math.cos(a), y, z + r * math.sin(a)) for a in [i * math.pi / 3 for i in range(6)]]
        for i in range(6):
            j = (i + 1) % 6; s.poly([T, E[j], E[i]], mat); s.poly([Bm, E[i], E[j]], mat)

# ---------- pieces ----------
def pitch(m, cx, cz, L, W, goals=True):   # mown stripes across the length, white lines, goals
    n = 10; x0 = cx - L / 2 - 3; x1 = cx + L / 2 + 3
    m.rect("grass_b", x0, cz - W / 2 - 3, x1, cz + W / 2 + 3, 0.02)
    for i in range(n):
        a = cx - L / 2 + L * i / n; m.rect("grass_a" if i % 2 == 0 else "grass_b", a, cz - W / 2, a + L / n, cz + W / 2, 0.04)
    t, y = 0.18, 0.07
    m.rect("line", cx - L / 2, cz - W / 2, cx + L / 2, cz - W / 2 + t, y); m.rect("line", cx - L / 2, cz + W / 2 - t, cx + L / 2, cz + W / 2, y)
    m.rect("line", cx - L / 2, cz - W / 2, cx - L / 2 + t, cz + W / 2, y); m.rect("line", cx + L / 2 - t, cz - W / 2, cx + L / 2, cz + W / 2, y)
    m.rect("line", cx - t / 2, cz - W / 2, cx + t / 2, cz + W / 2, y); m.disc("line", cx, cz, min(W, L) * 0.14, y, 28, min(W, L) * 0.14 - t)
    bw, bd = min(W * 0.55, 32), min(L * 0.15, 13)
    for sg in (-1, 1):
        ex = cx + sg * L / 2; ix = ex - sg * bd
        m.rect("line", min(ex, ix), cz - bw / 2, max(ex, ix), cz - bw / 2 + t, y); m.rect("line", min(ex, ix), cz + bw / 2 - t, max(ex, ix), cz + bw / 2, y)
        m.rect("line", min(ix, ix + sg * t), cz - bw / 2, max(ix, ix + sg * t), cz + bw / 2, y)
        if goals:
            gw = min(7.32, W * 0.2); gx = ex + sg * 0.9
            m.box("line", (gx + sg * 0.6, 1.2, cz - gw / 2), (0.14, 2.44, 0.14)); m.box("line", (gx + sg * 0.6, 1.2, cz + gw / 2), (0.14, 2.44, 0.14))
            m.box("line", (gx + sg * 0.6, 2.4, cz), (0.14, 0.14, gw)); m.box("steel", (gx + sg * 1.6, 0.9, cz), (0.08, 1.8, gw))
    return (cx, cz, L, W)

def mast(m, x, z, h=18.0, face=0.0):
    m.prism("steel", x, z, 0, h, 0.32, 0.2, 6); m.box("steel", (x, h + 0.5, z), (3.2, 1.6, 0.3), face); m.box("lamp", (x + 0.0, h + 0.5, z), (2.9, 1.3, 0.34), face)

def masts4(m, P, h=18.0):
    cx, cz, L, W = P; out = []
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = cx + sx * (L / 2 + 4), cz + sz * (W / 2 + 4); mast(m, x, z, h); out.append((x, z))
    return out

def tree(m, x, z, s=1.0, k=0):
    m.prism("trunk", x, z, 0, 2.6 * s, 0.32 * s, 0.24 * s, 5); m.blob("leaf" if k % 3 else "leaf2", x, 4.2 * s, z, 2.4 * s)

def bench(m, x, z, ry=0.0):
    m.box("wood", (x, 0.45, z), (2.0, 0.08, 0.45), ry); m.box("steel", (x, 0.22, z), (1.8, 0.44, 0.1), ry)

SC = 1.35   # buildings are drawn a little larger than life so they read next to full-size pitches from the overhead camera
def building(m, x, z, w, d, floors, wall="wall", band=True, roofc="roof", accent=True, ry=0.0):   # flat-roofed block with window bands
    w, d = w * SC, d * SC; fh = 4.2; H = floors * fh
    m.box(wall, (x, H / 2, z), (w, H, d), ry, roofc)
    for f in range(floors):
        y = f * fh + 2.2
        for side in (-1, 1):   # window bands slightly proud of the wall on all four faces
            m.box("window", (x, y, z + side * (d / 2 + 0.05)), (w * 0.86, 1.7, 0.08)); m.box("window", (x + side * (w / 2 + 0.05), y, z), (0.08, 1.7, d * 0.7))
    m.box(roofc, (x, H + 0.25, z), (w + 0.4, 0.5, d + 0.4))   # parapet and a lighter roof deck
    m.box("wall2", (x, H + 0.3, z), (w - 0.8, 0.5, d - 0.8))
    if accent: m.box("club", (x, H - 0.6, z + d / 2 + 0.3), (min(w * 0.5, 16), 1.0, 0.4))   # a club-colour fascia over the entrance (south face)
    return (x, H + 1.0, z)

def glassbox(m, x, z, w, d, y0, h):
    m.box("glass", (x, y0 + h / 2, z), (w, h, d)); m.box("roof", (x, y0 + h + 0.15, z), (w + 0.5, 0.3, d + 0.5))

def stand(m, x, z, L, rows=4):   # a small covered seated stand along a touchline (faces north, seats on the south side of a pitch)
    for r in range(rows):
        m.box("seat", (x, 0.5 + r * 0.45, z + r * 0.8), (L, 0.45, 0.8))
    m.box("wall", (x, (rows * 0.45 + 1.2) / 2, z + rows * 0.8 + 0.2), (L, rows * 0.45 + 1.2, 0.4))
    for k in range(4): m.box("steel", (x - L / 2 + 1 + k * (L - 2) / 3, 2.4, z + rows * 0.8), (0.2, 4.8, 0.2))
    m.box("roof", (x, 4.9, z + rows * 0.4), (L + 1, 0.3, rows * 0.8 + 2.4))

def car(m, x, z, k, ry=0.0):
    c = ("car_a", "car_b", "car_c", "car_d")[k % 4]; m.box(c, (x, 0.55, z), (4.2, 0.8, 1.8), ry); m.box(c, (x, 1.2, z), (2.3, 0.6, 1.6), ry, "window")

# ---------- layout ----------
# z bands: pitches (z -73..-31), buildings (around z 0), the campus walk (z 20), car park and crest lawn (z 30..54), road and roundabout (z 62..70)
P1, P2, P3 = (-72, -52, 64, 42), (0, -52, 64, 42), (72, -52, 64, 42)
GKP = (-121, -52, 26, 18)
BX = {"medical": -106, "training": -50, "coaching": 10, "scouting": 62, "youth": 114}

def base():
    m = Mesh()
    m.rect("ground", -152, -96, 152, 96, 0.0)
    m.rect("road", -152, 62, 152, 70, 0.01)
    for x in range(-148, 152, 8):
        if abs(x + 20) > 14: m.rect("road_mark", x, 65.8, x + 4, 66.2, 0.02)
    m.disc("road", -20, 66, 13, 0.012, 32); m.disc("kerb", -20, 66, 7.2, 0.03, 32); m.disc("lawn", -20, 66, 6.4, 0.05, 32); tree(m, -20, 66, 0.8, 1)
    m.rect("road", -24, 50, -16, 60, 0.011)
    m.rect("road", -62, 30, 8, 52, 0.011)
    for i in range(12):
        x = -58 + i * 6
        m.rect("road_mark", x, 31, x + 0.15, 37, 0.02); m.rect("road_mark", x, 45, x + 0.15, 51, 0.02)
    m.rect("road_mark", -60, 40.9, 6, 41.1, 0.02)
    for i, (x, z) in enumerate([(-55, 34), (-49, 34), (-31, 34), (-19, 34), (-7, 34), (-43, 48), (-25, 48), (-13, 48), (-1, 48)]): car(m, x, z, i, math.pi / 2)
    for x in range(-58, 10, 11): tree(m, x, 56, 0.7, x)
    m.rect("path", -138, 19, 146, 22, 0.015); m.rect("path", 34, -29, 37, 22, 0.016); m.rect("path", 34, 22, 37, 30, 0.016)
    m.disc("lawn", 46, 42, 11.5, 0.02, 40); m.disc("path", 46, 42, 12.3, 0.015, 40, 11.5)
    for i, x in enumerate(range(-142, 152, 12)): tree(m, x, -88, 1.0 + 0.15 * (i % 3), i)
    for i, z in enumerate(range(-78, 58, 12)): tree(m, -146, z, 1.0, i); tree(m, 148, z, 1.0 + 0.1 * (i % 2), i + 1)
    for i, x in enumerate(range(-142, 152, 14)):
        if abs(x + 20) > 18: tree(m, x, 78, 0.9, i)
    for i, x in enumerate(range(70, 140, 12)): tree(m, x, 44 + 4 * (i % 2), 0.8, i)
    return m

def training(n):   # pitches, masts, the training centre building
    m = Mesh(); x = BX["training"]; pitches = [P1] + ([P2] if n >= 2 else []) + ([P3] if n >= 3 else []) + ([GKP] if n >= 4 else [])
    for P in pitches: pitch(m, *P, goals=True)
    lit = ([P1] if n >= 2 else []) + ([P2] if n >= 3 else []) + ([P3] if n >= 4 else []) + ([GKP] if n >= 5 else [])
    for P in lit: masts4(m, P, 14 if P is GKP else 18)
    if n == 0: top = building(m, x, 2, 12, 8, 1, "wall2", accent=False)
    elif n <= 2: top = building(m, x, 2, 20 + 4 * n, 12, 1)
    else: top = building(m, x, 2, 32, 14, 2 if n < 5 else 3)
    if n >= 4: building(m, x - 8, -16, 14, 8, 1, "wall2", accent=False)
    if n >= 5: glassbox(m, x + 26, 2, 8, 12, 0, 8); stand(m, P1[0], P1[1] + P1[3] / 2 + 2.5, 34)
    if n >= 3:
        for k in range(4): bench(m, x - 12 + k * 8, 16)
    return m, top, [[P[0], P[1], P[2], P[3]] for P in lit]

def coaching(n):
    m = Mesh(); x, z = BX["coaching"], 2
    if n == 0: top = building(m, x, z, 10, 8, 1, "wall2", accent=False)
    else: top = building(m, x, z, 16 + 2 * n, 12, min(4, 1 + (n + 1) // 2))
    if n >= 3: building(m, x + 4, z - 15, 12, 7, 1, "wall2", accent=False)
    if n >= 5: glassbox(m, x, z, 12, 8, top[1] - 1.0, 3.4); top = (x, top[1] + 3.6, z)
    if n >= 2:
        for k in range(min(n, 4)): bench(m, x - 9 + k * 6, 16)
    return m, top

def medical(n):
    m = Mesh(); x, z = BX["medical"], 2
    if n == 0: top = building(m, x, z, 10, 8, 1, "wall2", accent=False)
    else: top = building(m, x, z, 16 + 2 * n, 12, 1 if n < 2 else 2 if n < 5 else 3)
    cy = top[1] - 0.6
    if n >= 1: m.box("cross", (x, cy + 0.3, z), (5.0, 0.12, 1.6)); m.box("cross", (x, cy + 0.3, z), (1.6, 0.12, 5.0))
    if n >= 3: building(m, x + 4, z - 15, 14, 7, 1, "wall2", accent=False)
    if n >= 4: m.rect("kerb", x - 22, z - 26, x - 6, z - 12, 0.03); m.rect("water", x - 21, z - 25, x - 7, z - 13, 0.06)
    if n >= 5: m.disc("roof", x + 4, z - 15, 4.4, 4.75, 24); m.disc("line", x + 4, z - 15, 3.8, 4.8, 24, 3.4)
    return m, top

def scouting(n):
    m = Mesh(); x, z = BX["scouting"], 2
    if n == 0: top = building(m, x, z, 10, 8, 1, "wall2", accent=False)
    else: top = building(m, x, z, 14 + 2 * n, 12, 1 if n < 3 else 2)
    H = top[1] - 1.0
    if n >= 2: m.prism("steel", x + 5, z, H, H + 9, 0.3, 0.08, 5)
    if n >= 3: m.prism("steel", x - 5, z, H, H + 1.0, 0.3, 0.3, 6); m.prism("dish", x - 5, z, H + 1.0, H + 2.4, 0.4, 2.6, 12)
    if n >= 4: building(m, x - 4, z - 15, 12, 7, 1, "wall2", accent=False); glassbox(m, x + 22, z, 7, 12, 0, 5)
    if n >= 5: m.prism("dish", x - 4, z - 15, 5.0, 6.4, 0.4, 2.4, 12)
    return m, top

def youth(n):   # 1..5
    m = Mesh(); x, z = BX["youth"], 2
    top = building(m, x, z, 14 + 2 * n, 12, 1 if n < 3 else 2)
    small = [(128, -40, 30, 20)] + ([(128, -64, 30, 20)] if n >= 2 else [])
    for P in small: pitch(m, *P, goals=True)
    if n >= 3:
        for k in range(3): bench(m, 98 + k * 6, -27)
    if n >= 4:
        building(m, 140, z, 8, 12, 2, "wall2", accent=False)
        for k in range(5): tree(m, 100 + k * 9, -20, 0.8, k)
    if n >= 5:
        stand(m, 128, -28.5, 22, 3)
        for sz in (-1, 1): mast(m, 128 + 18, -40 + sz * 13, 14); mast(m, 128 - 18, -40 + sz * 13, 14)
    return m, top

# ---------- Blender ----------
def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c] + [1.0]

def material(name):
    mt = bpy.data.materials.get(name)
    if mt: return mt
    mt = bpy.data.materials.new(name)
    if hasattr(mt, "use_nodes") and not mt.node_tree: mt.use_nodes = True
    b = mt.node_tree.nodes.get("Principled BSDF"); c, me, ro = MATS[name]
    b.inputs["Base Color"].default_value = lin(c); b.inputs["Metallic"].default_value = me; b.inputs["Roughness"].default_value = ro
    if name == "lamp": b.inputs["Emission Color"].default_value = lin(c); b.inputs["Emission Strength"].default_value = 0.4
    if name == "glass": b.inputs["Alpha"].default_value = 0.6; mt.surface_render_method = "BLENDED" if hasattr(mt, "surface_render_method") else None
    return mt

def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for me in list(bpy.data.meshes): bpy.data.meshes.remove(me)

def to_obj(name, mesh):
    names = sorted({f[1] for f in mesh.f}); idx = {k: i for i, k in enumerate(names)}
    me = bpy.data.meshes.new(name); me.from_pydata([(x, -z, y) for (x, y, z) in mesh.v], [], [f[0] for f in mesh.f])
    for k in names: me.materials.append(material(k))
    for p, f in zip(me.polygons, mesh.f): p.material_index = idx[f[1]]
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = False
    return ob

def bake_ao(ob):
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 10
    ob.data.color_attributes.new("AO", "BYTE_COLOR", "CORNER"); ob.data.color_attributes.active_color = ob.data.color_attributes["AO"]
    if not sc.world: sc.world = bpy.data.worlds.new("w")
    sc.world.light_settings.distance = 6.0
    for o in bpy.context.scene.objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    sc.render.bake.target = "VERTEX_COLORS"; bpy.ops.object.bake(type="AO")

def export(path, mesh, ao=True):
    clear(); ob = to_obj(os.path.basename(path)[:-4], mesh)
    if ao and not NO_AO: bake_ao(ob)
    for o in bpy.context.scene.objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    kw = dict(filepath=path, export_format="GLB", use_selection=True, export_yup=True, export_apply=True, export_texcoord=False, export_normals=True,
              export_materials="EXPORT", export_extras=False, export_vertex_color="ACTIVE" if ao and not NO_AO else "NONE", export_colors=bool(ao and not NO_AO),
              export_all_vertex_colors=False, export_active_vertex_color_when_no_material=True)
    ok = {pr.identifier for pr in bpy.ops.export_scene.gltf.get_rna_type().properties}
    bpy.ops.export_scene.gltf(**{k: v for k, v in kw.items() if k in ok})
    sz = os.path.getsize(path); tris = sum(len(p.vertices) - 2 for p in ob.data.polygons)
    print(f"{path}: {sz / 1024:.0f} KB, {tris} triangles", flush=True); assert sz < 1024 * 1024, path + " is over 1 MB"
    return sz, tris

if __name__ == "__main__":
    J = {"crest": [46, 42, 10.8], "bounds": [-152, -96, 152, 96], "facs": {}, "files": {}}
    sz, tris = export(os.path.join(OUT, "base.glb"), base()); J["files"]["base"] = [round(sz / 1024), tris]
    for k, fn, lv in (("training", training, range(0, 6)), ("coaching", coaching, range(0, 6)), ("medical", medical, range(0, 6)), ("scouting", scouting, range(0, 6)), ("youth", youth, range(1, 6))):
        J["facs"][k] = {}
        for n in lv:
            r = fn(n); m, top = r[0], r[1]
            sz, tris = export(os.path.join(OUT, f"{k}-{n}.glb"), m)
            J["facs"][k][n] = {"label": [round(top[0], 1), round(top[1] + 3, 1), round(top[2], 1)], "kb": round(sz / 1024), "tris": tris}
            if k == "training": J["facs"][k][n]["lit"] = r[2]
    with open(os.path.join(OUT, "campus.json"), "w") as f: json.dump(J, f, separators=(",", ":"))
    print("campus done:", sum(v[0] for v in J["files"].values()) + sum(x["kb"] for f in J["facs"].values() for x in f.values()), "KB")
