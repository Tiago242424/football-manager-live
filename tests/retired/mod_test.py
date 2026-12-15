# Real-names mod: install a mod file, names change, economy stays identical. Usage: python3 tests/mod_test.py MODFILE [port]
import asyncio, subprocess, time, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
src = open(os.path.join(HERE, 'fair_test.py')).read(); MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = src.split('PIN = "')[1].split('"\n')[0]
from playwright.async_api import async_playwright
import _settle
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
async def main():
    modfile = sys.argv[1]; port = sys.argv[2] if len(sys.argv) > 2 else "8811"; M = json.load(open(modfile))
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 390, "height": 844}); errs = []
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e)))
            await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago")
            await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            sig = "()=>{const O=window.__online,E=O.econ(Date.now()); return JSON.stringify([E.cash.slice(0,20), E.squads.slice(0,20)])}"
            before = await A.evaluate(sig); names0 = await A.evaluate("()=>Object.values(window.__online._world().players).slice(0,5).map(p=>p.name)")
            await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true")
            await A.set_input_files("#omod", modfile); await A.wait_for_timeout(800)
            ok("mod shows as installed", await A.locator("[data-o=modoff]").count() == 1)
            await A.screenshot(path="/tmp/modhome.png", full_page=True)
            await A.click("[data-o=resume] >> visible=true"); await A.wait_for_timeout(2500)
            after = await A.evaluate(sig); W = await A.evaluate("()=>{const W=window.__online._world(), C=window.Career; return Object.values(W.players).filter(p=>p.club>=0&&p.id<500000).map(p=>[p.name,p.pos,C.ovr(p)])}")
            real = {p["n"]: p for p in M["players"]}
            hit = [w for w in W if w[0] in real]
            ok("every squad player has a real name", len(hit) == len(W), f"{len(hit)}/{len(W)}")
            gk = sorted([w for w in W if w[1] == "GK"], key=lambda w: -w[2])
            topv = sorted((p["v"] for p in M["players"] if p["g"] == "GK"), reverse=True)[:80]
            ok("strongest keeper gets one of the most valuable real keepers", gk and real[gk[0][0]]["v"] >= topv[-1], gk[0][0] if gk else "")
            ok("economy unchanged by the mod", before == after)
            ok("names differ from the generated ones", names0 != await A.evaluate("()=>Object.values(window.__online._world().players).slice(0,5).map(p=>p.name)"))
            await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.click("[data-o=modoff]"); await A.wait_for_timeout(500)
            await A.click("[data-o=resume] >> visible=true"); await A.wait_for_timeout(2000)
            ok("removing the mod restores the game's names", names0 == await A.evaluate("()=>Object.values(window.__online._world().players).slice(0,5).map(p=>p.name)"))
            ok("no page errors", not [e for e in errs if "track is not a function" not in e], "; ".join(errs[:2]))
            await b.close()
    finally: srv.kill()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
