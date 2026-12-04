# Football Manager Live — procedural 3D stadium in Blender (Cycles): FIFA-accurate markings, real goal nets,
# individual seats and fans in club colours. Pitch 105 x 68 m centred at the origin. Writes a JPEG backdrop
# plus the screen positions of the pitch corners, so the game can draw players into the photo exactly.
import bpy, bmesh, math, json, sys, random
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
args = sys.argv[sys.argv.index("--") + 1:]
OUT, VIEW, HOME, SECOND, RES = args[0], args[1], args[2], args[3], args[4].split("x"); SAMPLES = int(args[5]) if len(args) > 5 else 32
W, H = int(RES[0]), int(RES[1]); LEVEL = int(args[6]) if len(args) > 6 else 2   # stadium level 1-3: bigger, roofed and fuller as the club invests
FILL = [0.55, 0.86, 0.95][LEVEL - 1]
hexc = lambda h: tuple(int(h.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4))
lin = lambda c: tuple(((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in c[:3]) + (1,)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene; rnd = random.Random(hash(HOME) & 0xffff)
L2, W2 = 52.5, 34.0
def mat(name, color, rough=0.6, emit=0, emit_col=None, metal=0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = color; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = emit_col or color; b.inputs["Emission Strength"].default_value = emit
    return m
def obj_from_bm(name, bm, m):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.data.materials.append(m); return o
def add_box(bm, c, s, rotz=0, col=None, layer=None):
    cx, cy, cz = c; hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2; cr, sr = math.cos(rotz), math.sin(rotz); vs = []
    for dx, dy, dz in [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, hy, -hz), (-hx, hy, -hz), (-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]:
        vs.append(bm.verts.new((cx + dx * cr - dy * sr, cy + dx * sr + dy * cr, cz + dz)))
    fs = [bm.faces.new((vs[a], vs[b], vs[c], vs[d])) for a, b, c, d in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]]
    if col is not None:
        for f in fs:
            for lp in f.loops: lp[layer] = col
def colmat(name, rough=0.8):   # material that reads the per-face colour attribute
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough
    a = nt.nodes.new("ShaderNodeVertexColor"); a.layer_name = "col"; nt.links.new(a.outputs["Color"], b.inputs["Base Color"]); return m
import os
ASSETS = os.path.join(os.path.dirname(os.path.abspath(globals().get("__file__", "stadium.py"))), "assets"); SKY = os.environ.get("SKY", "moonless_golf_1k")
def tex(nt, name, scale, data=False):   # Poly Haven texture, box-projected from world position so it tiles in metres
    geo = nt.nodes.new("ShaderNodeNewGeometry"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / scale,) * 3; nt.links.new(geo.outputs["Position"], mp.inputs[0])
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(ASSETS, name)); t.projection = "BOX"; t.projection_blend = 0.25
    if data: t.image.colorspace_settings.name = "Non-Color"
    nt.links.new(mp.outputs[0], t.inputs[0]); return t
def texmat(name, diff, scale, tint=(1, 1, 1, 1), rough=0.8, metal=0, rough_map=None, nor_map=None, bump=0.0, sat=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    d = tex(nt, diff, scale); ds = nt.nodes.new("ShaderNodeHueSaturation"); ds.inputs["Saturation"].default_value = sat; nt.links.new(d.outputs["Color"], ds.inputs["Color"]); mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"; mx.inputs[0].default_value = 1; mx.inputs[7].default_value = tint
    nt.links.new(ds.outputs["Color"], mx.inputs[6]); nt.links.new(mx.outputs[2], b.inputs["Base Color"])
    if rough_map: nt.links.new(tex(nt, rough_map, scale, True).outputs["Color"], b.inputs["Roughness"])
    if nor_map:
        nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1.0; nt.links.new(tex(nt, nor_map, scale, True).outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs[0], b.inputs["Normal"])
    elif bump:
        bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; nt.links.new(d.outputs["Color"], bp.inputs["Height"]); nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m
# ---------------- grass: mowing stripes and subtle noise ----------------
g = bpy.data.materials.new("grass"); g.use_nodes = True; nt = g.node_tree; b = nt.nodes["Principled BSDF"]; b.inputs["Roughness"].default_value = 0.95
geo = nt.nodes.new("ShaderNodeNewGeometry"); sep = nt.nodes.new("ShaderNodeSeparateXYZ"); nt.links.new(geo.outputs["Position"], sep.inputs[0])
add = nt.nodes.new("ShaderNodeMath"); add.operation = "ADD"; add.inputs[1].default_value = 200; nt.links.new(sep.outputs[0], add.inputs[0])
dv = nt.nodes.new("ShaderNodeMath"); dv.operation = "DIVIDE"; dv.inputs[1].default_value = 105 / 18; nt.links.new(add.outputs[0], dv.inputs[0])
fl = nt.nodes.new("ShaderNodeMath"); fl.operation = "FLOOR"; nt.links.new(dv.outputs[0], fl.inputs[0])
md = nt.nodes.new("ShaderNodeMath"); md.operation = "MODULO"; md.inputs[1].default_value = 2; nt.links.new(fl.outputs[0], md.inputs[0])
mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.inputs[6].default_value = lin((0.22, 0.50, 0.19)); mix.inputs[7].default_value = lin((0.17, 0.42, 0.15)); nt.links.new(md.outputs[0], mix.inputs[0])
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 0.6; nz.inputs["Detail"].default_value = 8
mx2 = nt.nodes.new("ShaderNodeMix"); mx2.data_type = "RGBA"; mx2.blend_type = "OVERLAY"; mx2.inputs[0].default_value = 0.18; nt.links.new(mix.outputs[2], mx2.inputs[6]); nt.links.new(nz.outputs["Color"], mx2.inputs[7]); gt = tex(nt, "leafy_grass_diff_1k.jpg", 3.0); gt2 = tex(nt, "leafy_grass_diff_1k.jpg", 23.0)
gm = nt.nodes.new("ShaderNodeMix"); gm.data_type = "RGBA"; gm.inputs[0].default_value = 0.5; nt.links.new(gt.outputs["Color"], gm.inputs[6]); nt.links.new(gt2.outputs["Color"], gm.inputs[7])
hs = nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value = 0.0; hs.inputs["Value"].default_value = 3.2; nt.links.new(gm.outputs[2], hs.inputs["Color"])
mx3 = nt.nodes.new("ShaderNodeMix"); mx3.data_type = "RGBA"; mx3.blend_type = "MULTIPLY"; mx3.inputs[0].default_value = 0.85; nt.links.new(mx2.outputs[2], mx3.inputs[6]); nt.links.new(hs.outputs["Color"], mx3.inputs[7]); nt.links.new(mx3.outputs[2], b.inputs["Base Color"])
gb = nt.nodes.new("ShaderNodeBump"); gb.inputs["Strength"].default_value = 0.35; nt.links.new(gt.outputs["Color"], gb.inputs["Height"]); nt.links.new(gb.outputs[0], b.inputs["Normal"])
bpy.ops.mesh.primitive_plane_add(size=1); pl = bpy.context.object; pl.scale = (128, 92, 1); pl.data.materials.append(g)
track = mat("track", lin((0.10, 0.26, 0.11)), 0.95)
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -0.03)); ap = bpy.context.object; ap.scale = (420, 420, 1); ap.data.materials.append(texmat("apron", "concrete_floor_worn_001_diff_1k.jpg", 8.0, (0.5, 0.5, 0.52, 1), 0.9, bump=0.3))
# ---------------- FIFA pitch markings (12 cm lines) ----------------
LW = 0.12; bm = bmesh.new(); Z = 0.012
def seg(x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1; l = math.hypot(dx, dy) or 1; nx, ny = -dy / l * LW / 2, dx / l * LW / 2
    v = [bm.verts.new((x1 + nx, y1 + ny, Z)), bm.verts.new((x2 + nx, y2 + ny, Z)), bm.verts.new((x2 - nx, y2 - ny, Z)), bm.verts.new((x1 - nx, y1 - ny, Z))]; bm.faces.new(v)
def arc(cx, cy, r, a0, a1, n=64):
    for i in range(n):
        t0 = a0 + (a1 - a0) * i / n; t1 = a0 + (a1 - a0) * (i + 1) / n
        ri, ro = r - LW / 2, r + LW / 2
        v = [bm.verts.new((cx + ri * math.cos(t0), cy + ri * math.sin(t0), Z)), bm.verts.new((cx + ro * math.cos(t0), cy + ro * math.sin(t0), Z)), bm.verts.new((cx + ro * math.cos(t1), cy + ro * math.sin(t1), Z)), bm.verts.new((cx + ri * math.cos(t1), cy + ri * math.sin(t1), Z))]; bm.faces.new(v)
def rect(x0, y0, x1, y1): seg(x0, y0, x1, y0); seg(x1, y0, x1, y1); seg(x1, y1, x0, y1); seg(x0, y1, x0, y0)
rect(-L2, -W2, L2, W2); seg(0, -W2, 0, W2); arc(0, 0, 9.15, 0, 2 * math.pi, 96); arc(0, 0, 0.11, 0, 2 * math.pi, 12)
for s in (-1, 1):
    gx = s * L2; rect(min(gx, gx - s * 16.5), -20.16, max(gx, gx - s * 16.5), 20.16); rect(min(gx, gx - s * 5.5), -9.16, max(gx, gx - s * 5.5), 9.16)
    px = gx - s * 11; arc(px, 0, 0.11, 0, 2 * math.pi, 12); a = math.acos(5.5 / 9.15)
    if s < 0: arc(px, 0, 9.15, -a, a, 40)
    else: arc(px, 0, 9.15, math.pi - a, math.pi + a, 40)
    for cy in (-W2, W2): mid = math.atan2(-math.copysign(1, cy), -s); arc(gx, cy, 1.0, mid - math.pi / 4, mid + math.pi / 4, 16)
obj_from_bm("lines", bm, mat("paint", (0.92, 0.92, 0.9, 1), 0.7))
# ---------------- goals: 12 cm round posts, crossbar, netting ----------------
white = mat("goalwhite", (0.95, 0.95, 0.95, 1), 0.25); netm = mat("net", (0.92, 0.92, 0.92, 1), 0.7)
for s in (-1, 1):
    gx = s * (L2 + 0.06)
    for yy in (-3.72, 3.72): bpy.ops.mesh.primitive_cylinder_add(radius=0.06, depth=2.44, location=(gx, yy, 1.22), vertices=16); bpy.context.object.data.materials.append(white)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.06, depth=7.56, location=(gx, 0, 2.44), rotation=(math.pi / 2, 0, 0), vertices=16); bpy.context.object.data.materials.append(white)
    bm = bmesh.new(); D0, D1, HH, step = 2.0, 1.0, 2.44, 0.12   # net: 2 m deep at the ground, 1 m at the top
    def panel(p00, p10, p01, p11):   # grid of strings between four corners
        nu = max(2, int((p10 - p00).length / step)); nv = max(2, int((p01 - p00).length / step)); vs = [[None] * (nv + 1) for _ in range(nu + 1)]
        for i in range(nu + 1):
            for j in range(nv + 1): u, v = i / nu, j / nv; vs[i][j] = bm.verts.new(p00.lerp(p10, u).lerp(p01.lerp(p11, u), v))
        for i in range(nu):
            for j in range(nv): bm.faces.new((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]))
    gx0 = s * L2; b0, t0 = gx0 + s * D0, gx0 + s * D1
    panel(Vector((b0, -3.66, 0)), Vector((b0, 3.66, 0)), Vector((t0, -3.66, HH)), Vector((t0, 3.66, HH)))           # back
    panel(Vector((gx0, -3.66, HH)), Vector((gx0, 3.66, HH)), Vector((t0, -3.66, HH)), Vector((t0, 3.66, HH)))        # roof
    for yy in (-3.66, 3.66): panel(Vector((gx0, yy, 0)), Vector((b0, yy, 0)), Vector((gx0, yy, HH)), Vector((t0, yy, HH)))   # sides
    o = obj_from_bm("net", bm, netm); wf = o.modifiers.new("wf", "WIREFRAME"); wf.thickness = 0.018; wf.use_replace = True
    for yy in (-3.66, 3.66): bpy.ops.mesh.primitive_cylinder_add(radius=0.03, depth=math.hypot(D0 - D1, HH), location=(gx0 + s * (D0 + D1) / 2, yy, HH / 2), rotation=(0, -s * math.atan2(D0 - D1, HH), 0), vertices=8); bpy.context.object.data.materials.append(white)
# ---------------- stands: concrete steps, individual seats and fans ----------------
SEAT = lin(hexc(HOME)); SEAT2 = lin(hexc(SECOND)); SKIN = [lin(c) for c in [(0.95, 0.78, 0.64), (0.85, 0.65, 0.5), (0.66, 0.45, 0.31), (0.48, 0.3, 0.18), (0.91, 0.74, 0.6)]]
SHIRTS = [SEAT] * 6 + [SEAT2] * 3 + [lin((0.1, 0.1, 0.12)), lin((0.85, 0.85, 0.85)), lin((0.3, 0.32, 0.38))]
crowdm = colmat("crowd"); conc = texmat("concrete", "concrete_wall_008_diff_1k.jpg", 6.0, (0.62, 0.64, 0.68, 1), 0.9, sat=0.15, rough_map="concrete_wall_008_rough_1k.jpg", nor_map="concrete_wall_008_nor_gl_1k.jpg"); darkm = mat("dark", lin((0.05, 0.06, 0.07)), 0.7); roofm = texmat("roof", "corrugated_iron_02_diff_1k.jpg", 5.0, (1, 1, 1, 1), 0.4, metal=0.6, bump=0.6)
def stand(cx, cy, length, rotz, near=False, tiers=2, roof=True, rows=16):
    if near: return
    nx, ny = -math.sin(rotz), math.cos(rotz); tx, ty = math.cos(rotz), math.sin(rotz)
    bmc = bmesh.new(); layer = bmc.loops.layers.color.new("col"); bms = bmesh.new()
    rd, rr = 0.8, 0.42; d = 5.5; z = 0.6
    for t in range(tiers):
        if t >= 1: d += 3.5; z += 3.2
        for r in range(rows):
            depth = d + r * rd; h = z + r * rr; L = length + 2 * depth * 0.18
            add_box(bms, (cx + nx * depth, cy + ny * depth, h / 2), (L, rd + 0.02, h), rotz)         # concrete step
            n = int(L / 0.52)
            for k in range(n):
                off = -L / 2 + (k + 0.5) * L / n; px, py = cx + nx * (depth - 0.05) + tx * off, cy + ny * (depth - 0.05) + ty * off
                if (k // 9 + r // 3) % 7 == 3 and t == 0 and rnd.random() < 0.3: continue                      # aisles
                add_box(bmc, (px, py, h + 0.22), (0.44, 0.4, 0.06), rotz, SEAT, layer); add_box(bmc, (px + nx * 0.18, py + ny * 0.18, h + 0.45), (0.44, 0.06, 0.45), rotz, SEAT, layer)
                if rnd.random() < FILL:   # a fan in the seat: shirt, arms sometimes raised, head
                    sh = rnd.choice(SHIRTS); stand_up = rnd.random() < 0.35; zz = h + (0.55 if stand_up else 0.3)
                    add_box(bmc, (px - nx * 0.02, py - ny * 0.02, zz + 0.32), (0.42, 0.26, 0.6), rotz, sh, layer)
                    add_box(bmc, (px - nx * 0.02, py - ny * 0.02, zz + 0.74), (0.2, 0.22, 0.24), rotz, rnd.choice(SKIN), layer)
                    if stand_up and rnd.random() < 0.4:
                        for sgn in (-1, 1): add_box(bmc, (px + tx * sgn * 0.24, py + ty * sgn * 0.24, zz + 0.85), (0.09, 0.09, 0.5), rotz, sh, layer)
                    if rnd.random() < 0.04: add_box(bmc, (px + tx * 0.3, py + ty * 0.3, zz + 1.25), (0.9, 0.04, 0.55), rotz, SEAT2 if rnd.random() < .5 else SEAT, layer)   # flags and scarves
        d += rows * rd; z += rows * rr
        add_box(bms, (cx + nx * (d + 1.6), cy + ny * (d + 1.6), z + 1.2), (length + 40, 3.2, 2.4), rotz)         # concourse wall
    obj_from_bm("crowd", bmc, crowdm); obj_from_bm("steps", bms, conc)
    box = bmesh.new(); add_box(box, (cx + nx * (d + 4), cy + ny * (d + 4), z / 2 + 4), (length + 44, 2, z + 8), rotz); obj_from_bm("backwall", box, conc)
    if not roof: return
    rf = bmesh.new(); add_box(rf, (cx + nx * (d - 10), cy + ny * (d - 10), z + 14), (length + 46, 30, 0.5), rotz); obj_from_bm("roof", rf, roofm)
    for k in range(-4, 5):
        lp = bmesh.new(); add_box(lp, (cx + nx * (d - 23) + tx * k * length / 9, cy + ny * (d - 23) + ty * k * length / 9, z + 13.6), (3, 1.2, 0.3), rotz); obj_from_bm("lamp", lp, mat("lamp", (1, .97, .9, 1), .2, 40))
TM, TE = [1, 2, 3][LEVEL - 1], [1, 2, 2][LEVEL - 1]      # tiers on the main stands and behind the goals
stand(0, W2 + 6, 112, 0, tiers=TM, roof=True)
stand(0, -W2 - 6, 112, math.pi, near=(VIEW == "side"), tiers=TM, roof=LEVEL > 1)
stand(L2 + 6, 0, 76, -math.pi / 2, near=(VIEW == "goal"), tiers=TE, roof=LEVEL > 1, rows=12 if LEVEL == 1 else 16)
stand(-L2 - 6, 0, 76, math.pi / 2, tiers=TE, roof=LEVEL > 1, rows=12 if LEVEL == 1 else 16)
# ---------------- LED boards with the league name ----------------
ledA = mat("ledA", lin(hexc(HOME)), .3, 5, lin(hexc(HOME))); ledB = mat("ledB", lin(hexc(SECOND)), .3, 4, lin(hexc(SECOND))); txtm = mat("ledtxt", (1, 1, 1, 1), .3, 7)
for (cx, cy, Lb, rz) in [(0, W2 + 3.2, 106, 0), (0, -W2 - 3.2, 106, math.pi), (L2 + 3.6, 0, 70, -math.pi / 2), (-L2 - 3.6, 0, 70, math.pi / 2)]:
    n = int(Lb / 7)
    for i in range(n):
        off = -Lb / 2 + (i + .5) * Lb / n; px, py = cx + math.cos(rz) * off, cy + math.sin(rz) * off
        bb = bmesh.new(); add_box(bb, (px, py, .5), (Lb / n - .12, .2, .9), rz); obj_from_bm("board", bb, ledA if i % 3 else ledB)
        if i % 3 == 1:
            bpy.ops.object.text_add(location=(px - math.sin(rz) * -0.11, py + math.cos(rz) * -0.11, .5), rotation=(math.pi / 2, 0, rz)); tobj = bpy.context.object; tobj.data.body = "LIGA LUSITANA"; tobj.data.align_x = "CENTER"; tobj.data.align_y = "CENTER"; tobj.data.size = .5; tobj.data.materials.append(txtm)
if LEVEL == 3:                                           # giant screens in the far corners
    for sx in (-1, 1):
        sb = bmesh.new(); add_box(sb, (sx * 66, 50, 30), (16, 0.6, 9), -sx * 0.6); obj_from_bm("screen", sb, mat("screen" + str(sx), lin(hexc(HOME)), .2, 1.2, lin(hexc(HOME))))
        bpy.ops.object.text_add(location=(sx * 66 - sx * 0.2, 49.6, 29), rotation=(math.pi / 2, 0, -sx * 0.6)); tobj = bpy.context.object; tobj.data.body = "LIGA LUSITANA"; tobj.data.align_x = "CENTER"; tobj.data.size = 1.6; tobj.data.materials.append(txtm)
# ---------------- dugouts and floodlights ----------------
for sx in (-1, 1):
    for sy in (-1, 1):
        m1 = bmesh.new(); add_box(m1, (sx * 72, sy * 56, 28), (1.4, 1.4, 56), 0); obj_from_bm("mast", m1, conc)
        fb = bmesh.new(); add_box(fb, (sx * 71, sy * 55, 56), (8, 1.5, 4.5), math.atan2(-sy, -sx) + math.pi / 2); obj_from_bm("bank", fb, mat("flood", (1, .98, .9, 1), .2, 60))
        Lt = bpy.data.lights.new("spot", "SPOT"); Lt.energy = 3.0e5; Lt.spot_size = math.radians(75); Lt.spot_blend = 0.6; Lt.color = (1, .97, .9); Lt.shadow_soft_size = 2
        o = bpy.data.objects.new("spot", Lt); o.location = (sx * 68, sy * 52, 54); sc.collection.objects.link(o); o.rotation_euler = (Vector((0, 0, 0)) - o.location).to_track_quat("-Z", "Y").to_euler()
sun = bpy.data.lights.new("fill", "SUN"); sun.energy = 0.25; so = bpy.data.objects.new("fill", sun); so.rotation_euler = (math.radians(50), 0, math.radians(30)); sc.collection.objects.link(so)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; env = w.node_tree.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(os.path.join(ASSETS, SKY + ".hdr")); w.node_tree.links.new(env.outputs["Color"], w.node_tree.nodes["Background"].inputs[0]); w.node_tree.nodes["Background"].inputs[1].default_value = float(os.environ.get("SKYS", "1.6"))
# ---------------- camera ----------------
cam = bpy.data.cameras.new("cam"); co = bpy.data.objects.new("cam", cam); sc.collection.objects.link(co); sc.camera = co
if VIEW == "side": co.location = (0, -100, 54); target = Vector((0, 1, 0)); cam.lens = 27
else: co.location = (95, 0, 72); target = Vector((-2, 0, 0)); cam.lens = 21
co.rotation_euler = (target - co.location).to_track_quat("-Z", "Y").to_euler()
sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.engine = "CYCLES"; sc.cycles.samples = SAMPLES; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 84; sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.filepath = OUT + ".jpg"
bpy.context.view_layer.update(); pts = {}
for (px, py) in [(0, 0), (105, 0), (105, 68), (0, 68), (52.5, 34)]:
    v = world_to_camera_view(sc, co, Vector((px - L2, W2 - py, 0))); pts[f"{px},{py}"] = [v.x * W, (1 - v.y) * H]
json.dump({"w": W, "h": H, "view": VIEW, "pts": pts, "lines": True, "level": LEVEL}, open(OUT + ".json", "w"))
bpy.ops.render.render(write_still=True); print("done", OUT)
