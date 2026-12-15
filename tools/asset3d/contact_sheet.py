#!/usr/bin/env python3
"""Beauty render of every GLB in art/3d/ on one contact sheet, drawn by the game's own viewer (Model3D in index.html).

    python3 tools/asset3d/contact_sheet.py [--out /tmp/assets2.png] [--only cone,goal] [--a #d4202c] [--b #f4f4f4] [--cell 380]

Needs Playwright and the local three.js copy the tests use (tests/.vendor, filled by npm on the first test run).
Each tile shows the file name, its size, its triangle count and its material slots; club slots are tinted with --a and --b.
"""
import argparse, asyncio, io, json, os, socket, struct, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VEND = os.environ.get("THREE_DIR", os.path.join(ROOT, "tests", ".vendor", "three-0.128.0"))

def meta(path):
    b = open(path, "rb").read(); n = struct.unpack_from("<I", b, 12)[0]; js = json.loads(b[20:20 + n])
    tris = sum(js["accessors"][p["indices"]]["count"] // 3 for p in js["meshes"][0]["primitives"] if p.get("mode", 4) == 4)
    return {"kb": len(b) / 1024, "tris": tris, "slots": [m["name"] for m in js["materials"]], "title": js["asset"].get("extras", {}).get("title", "")}

async def render(files, a, b, cell, port=0, yaw=-0.6):
    from playwright.async_api import async_playwright
    core = os.path.join(VEND, "node_modules/three/build/three.min.js"); loader = os.path.join(VEND, "node_modules/three/examples/js/loaders/GLTFLoader.js")
    if not os.path.exists(core): subprocess.run(["npm", "install", "--prefix", VEND, "--silent", "three@0.128.0"], check=True)
    with socket.socket() as k: k.bind(("localhost", 0)); port = port or k.getsockname()[1]   # any free port, unless one is asked for
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); shots = {}
    for _ in range(50):   # wait until the server answers
        try: socket.create_connection(("localhost", port), 0.2).close(); break
        except OSError: time.sleep(0.2)
    try:
        async with async_playwright() as p:
            br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]); pg = await br.new_page(viewport={"width": cell + 40, "height": cell + 40}, device_scale_factor=1)
            async def lib(route): await route.fulfill(path=loader if "GLTFLoader" in route.request.url else core, content_type="application/javascript")
            await pg.route("**/three.min.js", lib); await pg.route("**/GLTFLoader.js", lib)
            await pg.goto(f"http://localhost:{port}/index.html"); await pg.wait_for_function("()=>window.Model3D")
            await pg.evaluate("()=>{document.body.innerHTML='';document.body.style.cssText='margin:0;background:#0d1117'}")
            for f in files:
                await pg.evaluate("""([u,a,b,s,yaw])=>{const d=document.createElement('div');d.id='cs';d.className='m3d';d.style.cssText='position:fixed;left:20px;top:20px;width:'+s+'px;height:'+s+'px;border-radius:0;background:radial-gradient(ellipse at 50% 55%,#2a3442,#10151c 75%)';document.body.appendChild(d);Model3D.show(d,u,{tint:{club_primary:a,club_secondary:b},spin:false,yaw})}""", ["art/3d/" + f, a, b, cell, yaw])
                await pg.wait_for_selector("#cs[data-state=ready]", timeout=30000); await pg.wait_for_timeout(450); shots[f] = await pg.locator("#cs").screenshot()
                await pg.evaluate("()=>{const d=document.getElementById('cs');Model3D.hide(d);d.remove()}")
            await br.close()
    finally: srv.terminate(); srv.wait()
    return shots

def sheet(shots, out, cell, cols=6):
    from PIL import Image, ImageDraw, ImageFont
    names = list(shots); rows = -(-len(names) // cols); pad = 10; lab = 46; W = cols * (cell + pad) + pad; H = rows * (cell + lab + pad) + pad; im = Image.new("RGB", (W, H), (13, 17, 23)); d = ImageDraw.Draw(im)
    try: f1 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15); f2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    except Exception: f1 = f2 = ImageFont.load_default()
    for k, n in enumerate(names):
        x = pad + (k % cols) * (cell + pad); y = pad + (k // cols) * (cell + lab + pad); im.paste(Image.open(io.BytesIO(shots[n])).convert("RGB").resize((cell, cell)), (x, y)); m = meta(os.path.join(ROOT, "art", "3d", n))
        d.text((x + 4, y + cell + 4), n.replace(".glb", ""), font=f1, fill=(255, 210, 122)); line = f"{m['kb']:.0f} KB · {m['tris']} tris · " + " ".join(s.replace('club_', 'C:') for s in m["slots"]); keep = int(cell / 6.3); d.text((x + 4, y + cell + 25), line if len(line) <= keep else line[:keep - 1] + "…", font=f2, fill=(170, 180, 190))
    im.save(out); return im.size

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default="/tmp/assets2.png"); ap.add_argument("--only"); ap.add_argument("--a", default="#d4202c"); ap.add_argument("--b", default="#f4f4f4"); ap.add_argument("--cell", type=int, default=380); ap.add_argument("--cols", type=int, default=6); ap.add_argument("--yaw", type=float, default=-0.6); o = ap.parse_args()
    files = sorted(f for f in os.listdir(os.path.join(ROOT, "art", "3d")) if f.endswith(".glb"))
    if o.only: files = [f for f in files if any(k in f for k in o.only.split(","))]
    shots = asyncio.run(render(files, o.a, o.b, o.cell, yaw=o.yaw)); print(o.out, sheet(shots, o.out, o.cell, o.cols), len(files), "assets")
