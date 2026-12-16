# Player attributes (docs/agents/07-player-attributes.md): the node checks on 2,000 generated players, then the FM-style panel on a profile at 1470 and 390.
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,12,13,0); window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();"
from playwright.async_api import async_playwright
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
async def main():
    out = subprocess.run(["node", os.path.join(HERE, "attrs_test.js")], capture_output=True, text=True).stdout
    for l in out.splitlines():
        if l.startswith("passed: ") or l.startswith("FAIL: "): ok(l.split(": ", 1)[1], l.startswith("passed"))
    port = sys.argv[1] if len(sys.argv) > 1 else "8962"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1470, "height": 920}); errs = []
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT)
            A = await ctx.new_page(); A.on("pageerror", lambda e: None if "track is not a function" in str(e) else errs.append(str(e))); A.set_default_timeout(120000)
            await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            E = "const O=window.__online,E=O.econ(Date.now()),c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira');"
            ids = await A.evaluate(f"()=>{{{E} const s=E.squads[c]; return [s.find(i=>E.players[i].pos==='ST'), s.find(i=>E.players[i].pos==='GK')]}}")
            await A.click("[data-o=squad] >> visible=true"); await A.wait_for_timeout(800)
            await A.click(f"tr[data-o=player][data-pid='{ids[0]}']"); await A.wait_for_timeout(900)
            n = await A.evaluate("()=>[document.querySelectorAll('.fmatt .fmcols li').length, document.querySelectorAll('.fmatt li.key').length, (document.querySelector('.fmatt h3 em')||{}).textContent||'']")
            ok("striker profile: 36 FM attributes in three columns, 5 role keys marked", n[0] == 36 and n[1] >= 5, str(n))
            await A.evaluate("()=>document.querySelector('.fmatt').scrollIntoView({block:'start'})"); await A.wait_for_timeout(400)
            await A.screenshot(path=os.path.join(ROOT, "docs/screens/attrs-1470.png"))
            await A.click("[data-o=squad] >> visible=true"); await A.wait_for_timeout(600); await A.click(f"tr[data-o=player][data-pid='{ids[1]}']"); await A.wait_for_timeout(900)
            g = await A.evaluate("()=>[...document.querySelectorAll('.fmatt small.up')].map(x=>x.textContent)")
            ok("keeper profile shows Goalkeeping, Mental, Physical", g[:3] == ["Goalkeeping", "Mental", "Physical"], str(g))
            await A.set_viewport_size({"width": 390, "height": 844}); await A.wait_for_timeout(500)
            await A.evaluate("()=>document.querySelector('.fmatt').scrollIntoView({block:'start'})"); await A.wait_for_timeout(300)
            await A.screenshot(path=os.path.join(ROOT, "docs/screens/attrs-390.png"))
            w = await A.evaluate("()=>document.querySelector('.fmatt').scrollWidth<=document.querySelector('.fmatt').clientWidth+1")
            ok("phone: panel fits without sideways scroll", w)
            ok("no page errors", not errs, str(errs[:2])); await b.close()
    finally: srv.terminate()
    print(f"{sum(R)}/{len(R)} passed")
asyncio.run(main())
