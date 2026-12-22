# LOOK: design tokens, player form/pros-cons panel, glass chart tooltips, cleaned room art. Usage: python3 tests/look_test.py [port]
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,12,13,0); window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();"
from playwright.async_api import async_playwright
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
SH = os.path.join(ROOT, "shots")
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "9711"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1470, "height": 920}); errs = []
            for s in (MOCK, PIN, SHIFT): await ctx.add_init_script(s)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(120000); url = f"http://localhost:{port}/index.html"
            await A.goto(url); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            # give one player a run of recorded results (render check only; state is the test's own)
            pid = await A.evaluate("""()=>{const O=window.__online,E=O.econ(Date.now()),c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira'),id=E.squads[c][8];
              const ms=Object.values(O.state.matches).filter(M=>M.h===c||M.a===c).slice(0,6); ms.forEach((M,i)=>{M.result={score:[i%3,1],st:[[id,M.h===c?0:1,i%2,i%3===0?1:0,58+i*5]]}}); return id}""")
            await A.evaluate("id=>{const f=document.getElementById('front'),t=document.createElement('button'); t.dataset.o='player'; t.dataset.tab='stats'; t.dataset.pid=id; f.prepend(t); t.click()}", pid); await A.wait_for_timeout(1200)
            ok("form strip shows one bar per recorded match", await A.locator(".lkform i").count() == 6, await A.locator(".lkform i").count())
            ok("strengths and weaknesses listed", await A.locator(".lkpc li").count() >= 2)
            h = await A.evaluate("()=>{const h=document.querySelector('.front.fm .glassD.p > h3'); const s=getComputedStyle(h); return [s.textTransform, s.borderBottomWidth]}")
            ok("panel names are set as names: sentence case, no rule under them (css/frame.css, 22 Dec; they were small-caps labels)", h == ["none", "0px"], h)
            await A.hover(".lkform i >> nth=0", timeout=5000); await A.wait_for_timeout(250)
            t = await A.evaluate("()=>{const e=document.querySelector('.lktip.on'); return e?e.textContent:''}")
            ok("chart hover shows the glass tooltip", " · " in t, t)
            await A.mouse.move(5, 5); await A.screenshot(path=SH + "/look_player.png")
            await A.click("[data-o=stats] >> visible=true"); await A.wait_for_timeout(1000); await A.screenshot(path=SH + "/look_stats.png")
            await A.click("[data-o=office] >> visible=true"); await A.wait_for_timeout(1800); await A.screenshot(path=SH + "/look_office.png")
            errs = [e for e in errs if "track is not a function" not in e]; ok("no page errors (mock presence aside)", not errs, errs[:2])
            await b.close()
    finally: srv.kill()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
