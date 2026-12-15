# Close-ups in the training ground: zoom in, act inside the panel (run a session, recovery, energy drink, build), zoom back out.
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,14,10,0); Date.now=()=>T+(d()-b);})();"
from playwright.async_api import async_playwright
import _settle
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
async def main():
    port = "8968"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1470, "height": 900}); errs = []
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(60000)
            await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            E = "const O=window.__online,E=O.econ(Date.now()),c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira');"
            async def go(k):
                await A.click(".fmtop [data-o=office]"); await A.mouse.move(800, 450); await A.wait_for_timeout(300); await A.click(".ofcspot[data-k=training]", force=True); await A.wait_for_timeout(500)
                await A.click(f".ofcspot[data-k={k}]", force=True); await A.wait_for_selector(".ofcclose.in", timeout=5000); await A.wait_for_timeout(900)
            # whiteboard: pick a drill, run it
            await go("board"); ok("whiteboard opens zoomed with 11 drills", await A.locator(".wbgrid button").count() == 11 and await A.evaluate("()=>document.querySelector('.ofcroom').classList.contains('zoomed')"))
            await A.click(".wbgrid button >> nth=3"); await A.wait_for_timeout(300); ok("picking a drill shows it large", "Sprints" in await A.locator(".wbbig b").inner_text())
            await A.screenshot(path="/tmp/close_board.png")
            n0 = await A.evaluate(f"()=>{{{E} return E.trainedToday(c)}}"); await A.click(".wbbig .cgo"); await A.wait_for_timeout(1200)
            ok("Run this session trains (sessions today +1) and the panel stays open", await A.evaluate(f"()=>{{{E} return E.trainedToday(c)}}") == n0 + 1 and await A.locator(".ofcclose.in").count() == 1)
            for k in range(2): await A.keyboard.press("Escape"); await A.wait_for_timeout(400); await A.click(".wbbig .cgo"); await A.wait_for_timeout(1000)
            ok("after three sessions the button is disabled", await A.locator(".wbbig .cgo").is_disabled())
            await A.keyboard.press("Escape"); await A.wait_for_timeout(400)  # first Escape closes the training impact scene
            await A.keyboard.press("Escape"); await A.wait_for_timeout(500); ok("Escape zooms back out", await A.locator(".ofcclose").count() == 0 and not await A.evaluate("()=>document.querySelector('.ofcroom').classList.contains('zoomed')"))
            # physio: recovery session
            await go("physio"); cash0 = await A.evaluate(f"()=>{{{E} return E.cash[c]}}"); await A.screenshot(path="/tmp/close_physio.png")
            await A.click(".ofcclose .cgo"); await A.wait_for_timeout(1200)
            ok("physio: recovery session books for 60k and the button greys out", await A.evaluate(f"()=>{{{E} return E.cash[c]}}") == cash0 - 60000 and await A.locator(".ofcclose .cgo").is_disabled())
            await A.click(".ofcclose [data-o=closeback] >> nth=0"); await A.wait_for_timeout(500)
            # kit bench: one drink for the most tired player
            await go("bench"); rows = await A.locator(".clist button").count(); await A.screenshot(path="/tmp/close_bench.png")
            if rows:
                pid = int(await A.locator(".clist button").first.get_attribute("data-pid")); f0 = await A.evaluate(f"()=>{{{E} return E.form({pid})[0]}}")
                await A.locator(".clist button").first.click(); await A.wait_for_timeout(1200); f1 = await A.evaluate(f"()=>{{{E} return E.form({pid})[0]}}")
                ok("kit bench: a drink lifts that player's condition", f1 > f0 + 0.15, f"{f0:.2f}->{f1:.2f}")
                ok("kit bench: two bottles left", await A.locator(".bottles i.full").count() == 2)
            else: ok("kit bench lists tired players after three sessions", False)
            # gym: build level 1
            await A.click(".ofcclose [data-o=closeback] >> nth=0"); await A.wait_for_timeout(500); await go("gym"); await A.click(".ofcclose .cgo"); await A.wait_for_timeout(1200)
            ok("gym: level 1 build starts and shows as building", await A.locator(".pips i.build").count() == 1 and await A.evaluate(f"()=>{{{E} return !!E.fac[c].q.training}}")); await A.screenshot(path="/tmp/close_gym.png")
            # office close-ups render
            for k, sel in (("ledger", ".lbal"), ("desk", ".letters, .cbody p"), ("shelf", ".ctable div"), ("tactics", ".chp"), ("window", ".cmatch")):
                await A.click(".fmtop [data-o=office]"); await A.mouse.move(800, 450); await A.wait_for_timeout(300); await A.click(f".ofcspot[data-k={k}]", force=True); await A.wait_for_selector(".ofcclose.in", timeout=5000); await A.wait_for_timeout(900)
                ok(f"office close-up {k} renders", await A.locator(f".ofcclose {sel}").count() >= 1); await A.screenshot(path=f"/tmp/close_{k}.png")
            # phone: close-up is a bottom sheet
            await A.set_viewport_size({"width": 390, "height": 844}); await A.click(".ofcclose [data-o=closeback] >> nth=0"); await A.wait_for_timeout(400)
            await A.evaluate("()=>document.querySelector('.ofclist [data-k=ledger]').click()"); await A.wait_for_timeout(1000)
            ok("phone: close-up opens as a sheet inside the screen", await A.evaluate("()=>{const r=document.querySelector('.ofcclose').getBoundingClientRect();return r.left>=0&&r.right<=innerWidth&&r.bottom<=innerHeight}")); await A.screenshot(path="/tmp/close_phone.png")
            errs = [e for e in errs if "wch.track" not in e]; ok("no page errors", not errs, str(errs[:3]))
            await b.close()
    finally: srv.terminate()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
