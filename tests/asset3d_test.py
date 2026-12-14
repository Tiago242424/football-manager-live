# 3D asset pipeline: the GLB built by tools/asset3d is valid and small, Model3D shows it in the trophy shelf close-up, re-colours the club slots,
# cleans up after itself and falls back to a drawing when the file or the library is missing.
# The two CDN scripts (three.js r128 and its GLTFLoader) are served from a local npm copy so the test runs offline.
import asyncio, subprocess, time, sys, os, io, json, struct, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,14,10,0); Date.now=()=>T+(d()-b);})();"
from playwright.async_api import async_playwright
from PIL import Image
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
GLB = os.path.join(ROOT, "art", "3d", "trophy-league.glb"); SHOTS = os.environ.get("SHOTS", "/tmp")
VEND = os.environ.get("THREE_DIR", os.path.join(HERE, ".vendor", "three-0.128.0"))   # git-ignored; filled by npm on the first run
def vendor():
    core = os.path.join(VEND, "node_modules/three/build/three.min.js")
    if not os.path.exists(core): subprocess.run(["npm", "install", "--prefix", VEND, "--silent", "three@0.128.0"], check=True)
    return core, os.path.join(VEND, "node_modules/three/examples/js/loaders/GLTFLoader.js")
def colours(png, box=None):
    im = Image.open(io.BytesIO(png)).convert("RGB"); im = im.crop(box) if box else im; return len(set(im.resize((48, 48)).get_flattened_data())), im
async def main():
    # ---- the file itself
    b = open(GLB, "rb").read(); magic, ver, total = struct.unpack_from("<4sII", b, 0); n = struct.unpack_from("<I", b, 12)[0]; js = json.loads(b[20:20 + n])
    ok("GLB is a valid glTF 2.0 binary under 1.5 MB", magic == b"glTF" and ver == 2 and total == len(b) < 1.5e6, f"{len(b) / 1024:.0f} KB")
    slots = [m["name"] for m in js["materials"]]; ok("GLB has the club colour slots and a textured base", {"club_primary", "club_secondary", "metal_gold", "plinth_wood"} <= set(slots) and len(js.get("images", [])) == 1, str(slots))
    tris = sum(js["accessors"][p["indices"]]["count"] for p in js["meshes"][0]["primitives"]) // 3; ok("GLB stays under 20k triangles", 2000 < tris < 20000, str(tris))
    with tempfile.TemporaryDirectory() as d:
        o = os.path.join(d, "t.glb"); subprocess.run([sys.executable, os.path.join(ROOT, "tools/asset3d/build_trophy.py"), "--out", o], check=True, stdout=subprocess.DEVNULL)
        ok("the build script reproduces the committed GLB byte for byte", open(o, "rb").read() == b)
    wf = sorted(f for f in os.listdir(os.path.join(ROOT, "comfy/workflows")) if f.startswith("atlas-") and f.endswith(".json"))
    good = True
    for f in wf:
        W = json.load(open(os.path.join(ROOT, "comfy/workflows", f))); ks = [v for v in W.values() if isinstance(v, dict) and v.get("class_type") == "KSampler"]; lat = [v for v in W.values() if isinstance(v, dict) and v.get("class_type") == "EmptySD3LatentImage"]
        good = good and len(ks) == 1 and isinstance(ks[0]["inputs"]["seed"], int) and len(lat) == 1 and (lat[0]["inputs"]["width"], lat[0]["inputs"]["height"]) in ((1024, 1024), (1280, 720))
    ok("texture atlas workflows: fixed seed, 1024x1024 or 1280x720", len(wf) >= 4 and good, str(len(wf)))
    # ---- in the game
    core, loader = vendor(); port = "8972"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]); ctx = await br.new_context(viewport={"width": 1470, "height": 900}); errs = []; cdn = {"on": True}
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT)
            async def lib(route):
                if not cdn["on"]: return await route.abort()
                u = route.request.url; await route.fulfill(path=loader if "GLTFLoader" in u else core, content_type="application/javascript")
            await ctx.route("**/three.min.js", lib); await ctx.route("**/GLTFLoader.js", lib)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(60000)
            await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            ok("three.js is not loaded before a model is shown", await A.evaluate("()=>!window.THREE && typeof Model3D.show==='function'"))
            async def shelf():
                await A.click(".fmtop [data-o=office]"); await A.mouse.move(800, 450); await A.wait_for_timeout(300); await A.click(".ofcspot[data-k=shelf]", force=True); await A.wait_for_selector(".ofcclose.in", timeout=5000)
            await shelf(); await A.wait_for_selector(".ofcclose .m3d[data-state=ready] canvas", timeout=20000); await A.wait_for_timeout(900)
            ok("trophy shelf close-up mounts the viewer and the GLB loads", await A.locator(".ofcclose .m3d[data-state=ready] canvas").count() == 1 and await A.evaluate("()=>Model3D.live") == 1)
            ok("the viewer reports the model's triangles and slots", await A.evaluate("()=>{const e=document.querySelector('.m3d');return +e.dataset.tris>2000&&e.dataset.slots.includes('club_primary')}"), await A.evaluate("()=>document.querySelector('.m3d').dataset.tris"))
            ok("the league table is still in the close-up", await A.locator(".ofcclose .ctable div").count() >= 1)
            kit = await A.evaluate("()=>{const O=window.__online,W=O._world(),c=W.clubs.map(x=>x.name).indexOf('Atlético Ribeira'),e=document.querySelector('.m3d');return [W.clubs[c].kit.a,e.dataset.a,W.clubs[c].kit.b,e.dataset.b]}")
            ok("ribbons take the club's colours before the first match", kit[0] == kit[1] and kit[2] == kit[3], str(kit))
            nc, im = colours(await A.locator(".m3d").screenshot()); ok("the canvas shows a lit model (not blank)", nc > 150, f"{nc} colours"); await A.screenshot(path=f"{SHOTS}/asset3d_shelf_1470.png"); im.save(f"{SHOTS}/asset3d_trophy.png")
            # it turns by itself, and a drag turns it
            f0 = await A.evaluate("()=>document.querySelector('.m3d').__m3d.frames"); await A.wait_for_timeout(2600); f1 = await A.evaluate("()=>document.querySelector('.m3d').__m3d.frames"); ok("the model turns slowly on its own", f1 > f0 + 5, f"{f1 - f0} frames")
            bx = await A.locator(".m3d").bounding_box(); s0 = await A.locator(".m3d").screenshot(); await A.mouse.move(bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] / 2); await A.mouse.down(); await A.mouse.move(bx["x"] + bx["width"] / 2 + 130, bx["y"] + bx["height"] / 2, steps=6); await A.mouse.up(); await A.wait_for_timeout(200)
            ok("dragging turns the model", s0 != await A.locator(".m3d").screenshot())
            ok("render budget: at most 6 draw calls, pixel ratio capped at 2", await A.evaluate("()=>{const h=document.querySelector('.m3d').__m3d,c=document.querySelector('.m3d canvas');return h.calls>0&&h.calls<=6&&c.width<=c.clientWidth*2+2}"), str(await A.evaluate("()=>document.querySelector('.m3d').__m3d.calls")))
            RAF = "()=>new Promise(ok=>{const d=[];let l=performance.now(),n=0;const f=t=>{d.push(t-l);l=t;if(++n<50)requestAnimationFrame(f);else{d.sort((a,b)=>a-b);ok(d[25])}};requestAnimationFrame(f)})"
            ft = await A.evaluate(RAF)
            # leaving the close-up frees the WebGL context
            await A.keyboard.press("Escape"); await A.wait_for_timeout(700); ok("closing the close-up disposes the viewer", await A.evaluate("()=>Model3D.live") == 0 and await A.locator(".m3d canvas").count() == 0)
            base = await A.evaluate(RAF); print(f"INFO frame time with the model {ft:.1f} ms, same page without it {base:.1f} ms (software WebGL on a shared 2-core box: not a real-GPU figure)", flush=True)
            # tint: a slot given a new colour changes the picture; a missing file falls back to the drawing
            await A.evaluate("""()=>{for(const [id,c] of [['mA','#d01020'],['mB','#10a040'],['mX','']]){const d=document.createElement('div');d.id=id;d.className='m3d';d.style.cssText='position:fixed;z-index:99999;top:10px;width:220px;height:240px;background:#10141b;left:'+({mA:10,mB:240,mX:470})[id]+'px';document.body.appendChild(d);
                Model3D.show(d,id==='mX'?'art/3d/missing.glb':'art/3d/trophy-league.glb',{tint:{club_primary:c,club_secondary:'#ffffff'},spin:false,yaw:-0.5});}}""")
            await A.wait_for_selector("#mA[data-state=ready]"); await A.wait_for_selector("#mB[data-state=ready]"); await A.wait_for_selector("#mX[data-state=fallback] svg"); await A.wait_for_timeout(400)
            def share(png, pick): im = Image.open(io.BytesIO(png)).convert("RGB"); px = list(im.get_flattened_data()); return sum(1 for q in px if pick(q)) / len(px)
            red = lambda q: q[0] > q[1] + 60 and q[0] > q[2] + 60; grn = lambda q: q[1] > q[0] + 40 and q[1] > q[2] + 25; sa = await A.locator("#mA").screenshot(); sb = await A.locator("#mB").screenshot()
            ra, ga, rb, gb = share(sa, red), share(sa, grn), share(sb, red), share(sb, grn)
            ok("club_primary slot is re-coloured at run time (red on one, green on the other)", ra > 0.015 and gb > 0.015 and ga < 0.002 and rb < 0.002, f"A red {ra:.3f} green {ga:.3f} · B red {rb:.3f} green {gb:.3f}"); await A.screenshot(path=f"{SHOTS}/asset3d_tints.png")
            ok("a missing GLB falls back to the drawing", await A.locator("#mX svg").count() == 1)
            fa = await A.evaluate("()=>document.querySelector('#mA').__m3d.frames"); await A.wait_for_timeout(700); ok("spin:false draws once and then rests", await A.evaluate("()=>document.querySelector('#mA').__m3d.frames") == fa, str(fa))
            await A.evaluate("()=>{for(const id of ['mA','mB','mX']){const d=document.getElementById(id);Model3D.hide(d);d.remove();}}"); ok("hide() frees every viewer", await A.evaluate("()=>Model3D.live") == 0)
            # reduced motion: no spin
            await A.emulate_media(reduced_motion="reduce"); await shelf(); await A.wait_for_selector(".ofcclose .m3d[data-state=ready]"); await A.wait_for_timeout(1600); g0 = await A.evaluate("()=>document.querySelector('.m3d').__m3d.frames"); await A.wait_for_timeout(1500)
            ok("reduced motion: the model stays still", await A.evaluate("()=>document.querySelector('.m3d').__m3d.frames") == g0); await A.emulate_media(reduced_motion="no-preference")
            # phone
            await A.set_viewport_size({"width": 390, "height": 844}); await A.click(".ofcclose [data-o=closeback] >> nth=0"); await A.wait_for_timeout(500)
            await A.evaluate("()=>document.querySelector('.ofclist [data-k=shelf]').click()"); await A.wait_for_selector(".ofcclose .m3d[data-state=ready] canvas"); await A.wait_for_timeout(1000)
            ok("phone: the trophy sits inside the sheet", await A.evaluate("()=>{const r=document.querySelector('.m3d').getBoundingClientRect(),s=document.querySelector('.ofcclose').getBoundingClientRect();return r.left>=s.left&&r.right<=s.right&&r.top>=s.top&&r.height<=160&&s.bottom<=innerHeight}")); await A.screenshot(path=f"{SHOTS}/asset3d_shelf_390.png")
            # the CDN is down: fallback drawing, the table still shows, nothing throws
            B = await ctx.new_page(); B.on("pageerror", lambda e: errs.append(str(e))); B.set_default_timeout(60000); cdn["on"] = False; await B.set_viewport_size({"width": 1470, "height": 900})
            await B.goto(f"http://localhost:{port}/index.html"); await B.wait_for_function("()=>window.Model3D")
            await B.evaluate("()=>{const d=document.createElement('div');d.id='mC';d.className='m3d';d.style.cssText='position:fixed;z-index:99999;top:10px;left:10px;width:220px;height:240px;background:#10141b';document.body.appendChild(d);Model3D.show(d,'art/3d/trophy-league.glb')}")
            await B.wait_for_selector("#mC[data-state=fallback] svg", timeout=15000); ok("library unreachable: the fallback drawing shows and nothing throws", await B.evaluate("()=>!window.THREE") and await B.locator("#mC svg").count() == 1)
            errs = [e for e in errs if "wch.track" not in e]; ok("no page errors", not errs, str(errs[:3]))
            await br.close()
    finally: srv.terminate()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
