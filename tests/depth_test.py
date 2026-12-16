# DEPTH: board and club vision, money flow, fixture difficulty, player history, match stats drawer, pizza labels. Usage: python3 tests/depth_test.py [port]
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,12,13,0); window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();"
from playwright.async_api import async_playwright
import _settle
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
SH = os.path.join(ROOT, "shots")
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "9721"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1470, "height": 920}); errs = []
            for s in (MOCK, PIN, SHIFT): await ctx.add_init_script(s)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(120000); url = f"http://localhost:{port}/index.html"
            await A.goto(url); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            # hub: fixture difficulty strip from real squad ratings
            n = await A.locator(".dpfd span").count(); ok("hub shows a difficulty pip per upcoming fixture", n >= 3, n)
            await A.screenshot(path=SH + "/depth_hub.png")
            pid = await A.evaluate("""()=>{const O=window.__online,E=O.econ(Date.now()),c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira'),id=E.squads[c][8];
              const ms=Object.values(O.state.matches).filter(M=>(M.h===c||M.a===c)&&M.round>=0).slice(0,6); ms.forEach((M,i)=>{M.result={score:[i%3,1],hash:'x'+i,st:[[id,M.h===c?0:1,i%2,i%3===0?1:0,58+i*5].concat(i===2?[8*3]:i===4?[1]:[])]}}); window.__mid=ms[0].mid; return id}""")
            click = "id=>{const f=document.getElementById('front'),t=document.createElement('button'); t.dataset.o='player'; t.dataset.pid=id; f.prepend(t); t.click()}"
            await A.evaluate(click, pid); await A.wait_for_timeout(1500)
            ok("career table has a row for the season with his apps", await A.locator(".dptb tbody tr").count() >= 1)
            ok("injury list shows the 3-day injury read from the stored result", "3 days out" in await A.locator(".dpinj").inner_text())
            ok("value and contract panel draws", await A.locator(".dpval").count() == 1)
            ok("personality read in full for his own player", await A.locator(".dppers .kv").count() == 1)
            # pizza labels inside the panel
            await A.wait_for_timeout(800)
            clip = await A.evaluate("""()=>{const pz=document.querySelector('.pz'); if(!pz) return 'none'; const pan=pz.closest('.glassD').getBoundingClientRect(); const bad=[...pz.querySelectorAll('text')].filter(t=>{const r=t.getBoundingClientRect(); return r.width&&(r.left<pan.left+2||r.right>pan.right-2||r.top<pan.top||r.bottom>pan.bottom)}).map(t=>t.textContent); return bad.join('|')}""")
            ok("pizza chart labels sit inside the panel", clip == "", clip)
            await A.evaluate("()=>document.querySelector('.dpcar').scrollIntoView({block:'center'})"); await A.wait_for_timeout(500); await A.screenshot(path=SH + "/depth_player.png")
            # club
            await A.evaluate("()=>{const f=document.getElementById('front'),t=document.createElement('button'); t.dataset.o='finances'; f.prepend(t); t.click()}"); await A.wait_for_timeout(1500)
            ok("board panel with objectives", await A.locator(".dpob").count() >= 6, await A.locator(".dpob").count())
            ok("board confidence moved from results", "/100" in await A.locator(".dpboard .bign").inner_text())
            ok("money-flow panel present", await A.locator(".dpflow").count() == 1)
            await A.evaluate("()=>document.querySelector('.dpboard').scrollIntoView({block:'start'})"); await A.wait_for_timeout(500); await A.screenshot(path=SH + "/depth_club.png")
            ok("money shown with a capital M", "€1.2m" not in await A.locator("#front").inner_text())
            # match stats drawer
            await A.evaluate("mid=>{const f=document.getElementById('front'),t=document.createElement('button'); t.dataset.o='mgrep'; t.dataset.mid=mid; f.prepend(t); t.click()}", await A.evaluate("()=>window.__mid"))
            await A.wait_for_timeout(800); await A.evaluate("()=>{const t=document.querySelector('[data-o=mgtab][data-k=data]'); t&&t.click()}")
            ok("skeleton shows while the match replays", await A.locator(".mgwait .skl").count() >= 1)
            await A.wait_for_selector(".mgpr", timeout=180000); ok("player stats table lists the side", await A.locator(".mgpr").count() >= 11)
            await A.locator(".mgpr").first.click(); await A.wait_for_selector(".mgdr", timeout=5000)
            ok("drawer opens with pass accuracy and distance", "distance" in (await A.locator(".mgdr").inner_text()).lower() and "pass accuracy" in (await A.locator(".mgdr").inner_text()).lower())
            await A.evaluate("()=>document.querySelector('.mgps').scrollIntoView({block:'start'})"); await A.wait_for_timeout(600); await A.screenshot(path=SH + "/depth_match.png")
            errs = [e for e in errs if "track is not a function" not in e]; ok("no page errors (mock presence aside)", not errs, errs[:2])
            await b.close()
    finally: srv.kill()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
