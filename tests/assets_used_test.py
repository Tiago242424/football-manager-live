# ASSETS USED: every file under art/ must be requested at runtime somewhere in the game. Logs network requests while visiting the menus, room close-ups,
# the stadium gallery, the grounds screen at every level, the trophy cabinet and a match. Fails and lists any asset never requested.
# Usage: python3 tests/assets_used_test.py [port]   (three.js is served from a local npm copy so it runs offline; ROOT env points at another checkout, e.g. to measure a base commit)
import asyncio, subprocess, time, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.environ.get("ROOT", os.path.dirname(HERE))
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,12,13,0); window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();"
from playwright.async_api import async_playwright
import _settle
def vend(ver, rel):
    d = os.path.join(HERE, ".vendor", "three-" + ver); f = os.path.join(d, "node_modules/three", rel)
    if not os.path.exists(f):
        os.makedirs(d, exist_ok=True); subprocess.run(f"npm init -y >/dev/null && npm i three@{ver} >/dev/null 2>&1", shell=True, cwd=d)
    return f
async def click(A, sel, wait=700):
    try: await A.click(sel, timeout=3000, force=True); await A.wait_for_timeout(wait); return True
    except Exception: return False
async def press(A, o, extra="", wait=1800):
    await A.evaluate("([o,x])=>{const f=document.getElementById('front'),t=document.createElement('button'); t.dataset.o=o; for(const p of x.split(' ').filter(Boolean)){const [k,v]=p.split('='); t.dataset[k]=v} f.prepend(t); t.click()}", [o, extra]); await A.wait_for_timeout(wait)
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "9723"; seen = set()
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]); ctx = await b.new_context(viewport={"width": 1470, "height": 920})
            core, ldr, mod = vend("0.128.0", "build/three.min.js"), vend("0.128.0", "examples/js/loaders/GLTFLoader.js"), open(vend("0.170.0", "build/three.module.min.js"), "rb").read()
            async def l128(r): await r.fulfill(path=ldr if "GLTFLoader" in r.request.url else core, content_type="application/javascript", headers={"access-control-allow-origin": "*"})
            await ctx.route("**/three.min.js", l128); await ctx.route("**/GLTFLoader.js", l128)
            await ctx.route("https://cdn.jsdelivr.net/npm/three@0.170.0/**", lambda r: r.fulfill(body=mod, content_type="text/javascript", headers={"access-control-allow-origin": "*"}))
            for s in (MOCK, PIN, SHIFT): await ctx.add_init_script(s)
            A = await ctx.new_page(); A.set_default_timeout(60000)
            A.on("request", lambda r: seen.add(r.url.split(f":{port}/")[1].split("?")[0]) if f":{port}/art/" in r.url else None)
            await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            # 1. every menu and its room picture
            for k in ["overview", "office", "squad", "sheet", "market", "training", "mkacad", "club", "lobby", "stats", "calendar", "cup", "ctcup", "world", "cpmap"]:
                await click(A, f".fmtop [data-o={k}]", 900)
                # 2. every close-up hotspot of the room that is showing
                keys = await A.evaluate("()=>[...document.querySelectorAll('.ofcspot[data-k]')].map(x=>x.dataset.k)")
                for kk in keys:
                    if await click(A, f".ofcspot[data-k={kk}]", 900): await click(A, ".ofcclose [data-o=closeback] >> nth=0", 500)
            # 3. stadium gallery: every model chip, then the surfaces
            await press(A, "finances")
            for f in await A.evaluate("()=>[...document.querySelectorAll('[data-o=stgal]')].map(x=>x.dataset.f)"): await click(A, f"[data-o=stgal][data-f='{f}']", 450)
            await A.evaluate("()=>{const d=document.querySelector('.stsurf'); if(d){d.open=true; d.querySelectorAll('img').forEach(i=>{i.loading='eager'; i.src=i.src})}}"); await A.wait_for_timeout(1500)
            # 4. grounds at every level of every facility
            await press(A, "grounds", wait=3000)
            for k in ["training", "coaching", "medical", "scouting", "youth"]:
                await press(A, "grsel", f"k={k}", 2500)
                for n in range(0, 6): await click(A, f"[data-o=grlv][data-lvl='{n}']", 1500)
            # 5. trophies and history
            await press(A, "snhist", wait=2500)
            # 6. a match, in the 3D stadium
            for attempt in range(3):
                for k in range(30):
                    if await A.evaluate("()=>!!document.querySelector('[data-o=friendlyai]')"): break
                    await A.evaluate("()=>{const b=document.querySelector('.fmtop [data-o=lobby]')||[...document.querySelectorAll('[data-o=fllobby]')].find(x=>x.offsetParent); b&&b.click()}"); await A.mouse.move(800, 450); await A.wait_for_timeout(1000)
                await A.evaluate("()=>{const b=document.querySelector('[data-o=friendlyai]'); b&&b.click()}")
                for k in range(40):
                    await A.wait_for_timeout(1000); await A.evaluate("()=>{const r=document.getElementById('readyb'); r&&r.offsetParent&&r.click()}")
                    if await A.evaluate("()=>document.body.classList.contains('inmatch')"): break
                if await A.evaluate("()=>document.body.classList.contains('inmatch')"): break
            await A.wait_for_timeout(9000); await A.screenshot(path=os.path.join(HERE, '..', 'shots', 'assets_match.png'))
            await b.close()
    finally: srv.kill()
    allf = sorted(os.path.relpath(os.path.join(d, f), ROOT) for d, _, fs in os.walk(os.path.join(ROOT, "art")) for f in fs)
    EXEMPT = {"art/manifest.json"}   # the image-prompt list for the original backgrounds: a build note, not something the game shows
    never = [f for f in allf if f not in seen and f not in EXEMPT and not (f.startswith("art/cards/ref-") and f.endswith(".webp")) and not f.endswith(".LICENSE.txt") and not f.startswith("art/grounds/")]   # ref-*.webp: card frame references, parked; art/grounds: one still per level and hour, only the matching one is asked for (tests/grounds_test.py)
    json.dump({"never": never, "total": len(allf)}, open("/tmp/assets_never.json", "w"))
    print(f"{len(allf) - len(never)}/{len(allf)} art files requested at runtime"); [print("NEVER", f) for f in never]
    sys.exit(1 if never else 0)
asyncio.run(main())
