# ROOMS UI: every shop room renders (image or placeholder), hotspots open glass panels with Buy buttons, a buy books and refreshes; phone list. Screens in shots/rooms/.
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,22,10,0); window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();"
from playwright.async_api import async_playwright
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
SH = os.path.join(ROOT, "shots", "rooms"); os.makedirs(SH, exist_ok=True)
GO = "k=>{const f=document.getElementById('front'),t=document.createElement('button'); t.dataset.o='room'; t.dataset.k=k; t.style.display='none'; f.prepend(t); t.click()}"
ROOMSK = ["medical-centre", "camp-gym", "scouting-hq", "press-room", "trophy-room", "plan-boardroom", "deadline-day", "youth-auction", "friendly-offers", "training-ground", "stadium", "camp"]
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "9733"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1470, "height": 920}); errs = []
            for s in (MOCK, PIN, SHIFT): await ctx.add_init_script(s)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(60000); url = f"http://localhost:{port}/index.html"
            await A.goto(url); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500); await A.evaluate("()=>{const r=document.getElementById('rvl'); r && r.remove()}")
            for k in ROOMSK:
                await A.evaluate(GO, k); await A.wait_for_timeout(1300)
                n = await A.locator(".ofcroom .ofcspot").count(); ok(f"{k}: room with {n} hotspots", n >= 1)
                await A.mouse.move(5, 5); await A.screenshot(path=f"{SH}/{k}.png")
            # buy: cryo in the medical centre, then press in the press room
            await A.evaluate(GO, "camp-gym"); await A.wait_for_timeout(1200)
            await A.click(".ofcspot[data-k=rs-weights]"); await A.wait_for_timeout(900)
            ok("weights panel lists players with Buy", await A.locator(".ofcclose .rsbuy").count() >= 3)
            await A.screenshot(path=f"{SH}/panel-weights.png")
            bank0 = await A.evaluate("()=>{const O=window.__online,E=O.econ(Date.now());return E.cash[E.squads.findIndex((s,i)=>O._world().clubs[i].name==='Atlético Ribeira')]}")
            await A.click(".ofcclose .rsbuy:not([disabled]) >> nth=0"); await A.wait_for_timeout(1500)
            bank1 = await A.evaluate("()=>{const O=window.__online,E=O.econ(Date.now());return E.cash[E.squads.findIndex((s,i)=>O._world().clubs[i].name==='Atlético Ribeira')]}")
            ok("buying weights books €20k", bank0 - bank1 == 20000, f"{bank0} -> {bank1}")
            await A.screenshot(path=f"{SH}/panel-weights-bought.png")
            for k, spot in [("press-room", "rs-press"), ("scouting-hq", "rs-scout"), ("medical-centre", "rs-doctor"), ("trophy-room", "rs-museum"), ("plan-boardroom", "rs-budget"), ("deadline-day", "rs-agent")]:
                await A.evaluate(GO, k); await A.wait_for_timeout(1100); await A.click(f".ofcspot[data-k={spot}]"); await A.wait_for_timeout(900)
                ok(f"{spot}: glass panel with price and action", await A.locator(".ofcclose .rsprice").count() >= 1); await A.screenshot(path=f"{SH}/panel-{spot}.png")
            await A.click(".ofcclose .rsbuy:not([disabled]) >> nth=0"); await A.wait_for_timeout(1500)
            ok("agent hired: the panel says so", "works the phones" in (await A.locator(".ofcclose").inner_text())); await A.screenshot(path=f"{SH}/panel-agent-hired.png")
            await A.set_viewport_size({"width": 390, "height": 844}); await A.evaluate(GO, "medical-centre"); await A.wait_for_timeout(1300)
            ok("phone: hotspots also listed under the picture", await A.locator(".ofclist button[data-k=rs-cryo]").count() == 1); await A.screenshot(path=f"{SH}/phone-medical.png", full_page=True)
            errs = [e for e in errs if "track is not a function" not in e]; ok("no page errors", not errs, errs[:2])
            await b.close()
    finally: srv.kill()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
