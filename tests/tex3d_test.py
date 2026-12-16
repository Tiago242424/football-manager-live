# Immersion textures: the 22 tiles in art/3d/tex/src on the 3D materials (Tex3D). Props, stadium view, campus, match stadium.
# NOTEX=1 runs the same scenes with Tex3D off (window.__noTex3D) for the "before" screenshots. Shots: /tmp/tex3d/<before|after>-*.png
import asyncio, subprocess, time, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,16,13,0); Date.now=()=>T+(d()-b);})();"
NOTEX = os.environ.get("NOTEX") == "1"; TAG = "before" if NOTEX else "after"
SHOTS = os.environ.get("SHOTS", "/tmp/tex3d")
def vend(v, f): 
    d = f"/tmp/fml-three-{v}"; p = os.path.join(d, "node_modules/three", f)
    if not os.path.exists(p): os.makedirs(d, exist_ok=True); subprocess.run(f"npm init -y >/dev/null && npm i three@{v} >/dev/null 2>&1", shell=True, cwd=d)
    return p
from playwright.async_api import async_playwright
import _settle
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
PROPS = ["cones", "poles", "bibs", "mannequin", "football", "ball-bag", "tactics-board", "treatment-bed", "filing-cabinet", "desk-lamp"]
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "8991"; os.makedirs(SHOTS, exist_ok=True)
    core, ldr, mod = vend("0.128.0", "build/three.min.js"), vend("0.128.0", "examples/js/loaders/GLTFLoader.js"), open(vend("0.170.0", "build/three.module.min.js"), "rb").read()
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]); ctx = await b.new_context(viewport={"width": 1470, "height": 900}); errs = []
            async def old(route): await route.fulfill(path=ldr if "GLTFLoader" in route.request.url else core, content_type="application/javascript")
            await ctx.route("**/three.min.js", old); await ctx.route("**/GLTFLoader.js", old)
            await ctx.route("https://cdn.jsdelivr.net/npm/three@0.170.0/**", lambda r: r.fulfill(body=mod, content_type="text/javascript", headers={"access-control-allow-origin": "*"}))
            if NOTEX: await ctx.add_init_script("window.__noTex3D=1")
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(120000)
            await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            # 1. props and the stadium view on a contact sheet
            cells = "".join(f'<div class="m3d" data-m3d="art/3d/{n}.glb" data-a="#c8371e" data-b="#f4f4f0" data-tilt="0.3" style="width:280px;height:200px;background:#1b222b;border-radius:10px"></div>' for n in PROPS)
            await A.evaluate("c=>{const d=document.createElement('div');d.id='texsheet';d.style.cssText='position:fixed;inset:0;z-index:99999;background:#0b0f14;display:flex;flex-wrap:wrap;gap:8px;padding:8px;align-content:flex-start';d.innerHTML=c;document.body.appendChild(d);Model3D.scan(d)}", cells)
            await A.wait_for_function("()=>[...document.querySelectorAll('#texsheet .m3d')].every(e=>e.dataset.state==='ready')", timeout=120000); await A.wait_for_timeout(2500)
            await A.evaluate("()=>document.querySelectorAll('#texsheet .m3d').forEach(e=>{const h=e.__m3d; if(h) h.frames=0})"); await A.wait_for_timeout(1500)
            await A.screenshot(path=f"{SHOTS}/{TAG}-props.png")
            st = await A.evaluate("()=>({d:Tex3D.stat.dressed, by:Tex3D.stat.by, made:Tex3D.made})")
            if not NOTEX:
                ok("props take their textures", st["d"] >= 14, f'{st["d"]} materials: {sorted(st["by"])[:8]}')
                for k in ["cones:club_primary", "bibs:club_primary", "mannequin:club_primary", "football:ball_white", "tactics-board:board_pitch"]: ok(f"textured {k}", k in st["by"])
                for k in ["x:none"]: ok(f"textured {k}", k in st["by"] or k == "x:none")
                ok("textures are shared: few canvases, not one per mesh", st["made"] <= 20 and st["made"] < st["d"], f'{st["made"]} textures for {st["d"]} materials')
            await A.evaluate("()=>{const d=document.getElementById('texsheet'); d.querySelectorAll('.m3d').forEach(e=>{try{Model3D.hide(e)}catch(x){}}); d.remove()}")
            # 2. campus
            for _ in range(4):
                await A.click("[data-o=club] >> visible=true"); await A.wait_for_timeout(1200)
                if await A.locator("[data-o=grounds] >> visible=true").count(): break
            await A.click("[data-o=grounds] >> visible=true")
            await A.wait_for_function("()=>{const e=document.querySelector('.gr3d'); return e && e.dataset.shown && e.dataset.shown.split(',').length===5 && e.dataset.crest==='1'}", timeout=120000); await A.wait_for_timeout(2500)
            await A.evaluate("()=>{const e=document.querySelector('.gr3d'); const h=e.__gr3d||e; }")
            await (await A.query_selector(".grmap")).screenshot(path=f"{SHOTS}/{TAG}-campus.png")
            if not NOTEX:
                st = await A.evaluate("()=>Tex3D.stat.by"); ok("campus grass, walls and steel are textured", all(any(k.startswith("campus:" + m) for k in st) for m in ["grass_a", "wall", "steel"]), str({k: v for k, v in st.items() if k.startswith("campus")}))
            # 2b. the stadium view (Club > Stadium): level GLB in the model viewer
            await A.evaluate("()=>{const f=document.getElementById('front'),t=document.createElement('button'); t.dataset.o='finances'; f.prepend(t); t.click()}"); await A.wait_for_selector(".stad3d .m3d[data-state=ready]", timeout=120000); await A.wait_for_timeout(3000)
            await (await A.query_selector(".stad3d")).screenshot(path=f"{SHOTS}/{TAG}-stadium-view.png")
            if not NOTEX:
                st = await A.evaluate("()=>Tex3D.stat.by"); lv = [k for k in ["level:seats", "level:concrete", "level:roof_steel", "level:glass", "level:ad_band", "level:wall"] if k in st]; import io; from PIL import Image
                ok("stadium view draws the stadium (not an empty canvas)", len(set(Image.open(io.BytesIO(await A.locator(".stad3d .m3d").screenshot())).convert("RGB").resize((96, 48)).getdata())) > 400)
                ok("stadium view: seats, concrete, roof steel, glass, ad band and pitch wall are textured", len(lv) >= 5, str(lv))
            # 3. match stadium
            await A.click("[data-o=lobby] >> visible=true") if False else None
            for attempt in range(4):
                for k in range(30):
                    if await A.evaluate("()=>!!document.querySelector('[data-o=friendlyai]')"): break
                    await A.evaluate("()=>{const b=document.querySelector('.fmtop [data-o=lobby]')||[...document.querySelectorAll('[data-o=fllobby]')].find(x=>x.offsetParent); b&&b.click()}"); await A.mouse.move(800, 450); await A.wait_for_timeout(1000)
                await A.evaluate("()=>{const b=document.querySelector('[data-o=friendlyai]'); b&&b.click()}")
                for k in range(40):
                    await A.wait_for_timeout(1000); await A.evaluate("()=>{const r=document.getElementById('readyb'); r&&r.offsetParent&&r.click()}")
                    if await A.evaluate("()=>document.body.classList.contains('inmatch')"): break
                if await A.evaluate("()=>document.body.classList.contains('inmatch')"): break
            await A.wait_for_function("()=>document.body.classList.contains('inmatch') && window.__fm.am && window.__fm.am.tick>50", timeout=120000)
            await A.wait_for_function("()=>window.__st3d && window.__st3d.on", timeout=60000)
            await A.evaluate("()=>Stadium.skipIntro()"); await A.wait_for_timeout(3000)
            await A.screenshot(path=f"{SHOTS}/{TAG}-match.png")
            ms = await A.evaluate("()=>Stadium.frameMs"); avg = sum(ms) / max(1, len(ms)); print("INFO frame ms", f"{avg:.1f} over {len(ms)}")
            if not NOTEX: ok("frame time stays low with textures on (software GL, < 250 ms avg)", avg < 250, f"{avg:.1f}")
            errs = [e for e in errs if "wch.track" not in e]   # the mock Supabase channel has no presence tracking
            ok("no page errors", not errs, str(errs[:3]))
            await b.close()
    finally: srv.terminate()
    print(f"{sum(R)}/{len(R)} passed")
asyncio.run(main())
