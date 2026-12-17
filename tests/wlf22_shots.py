# WLF22: screenshot every screen (mock harness). Usage: python3 tests/wlf22_shots.py tag [port] [width]
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,12,13,0); window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();"
from playwright.async_api import async_playwright
TAG = sys.argv[1]; port = sys.argv[2] if len(sys.argv) > 2 else "9771"; W = int(sys.argv[3]) if len(sys.argv) > 3 else 1470
OUT = os.path.join(ROOT, "shots", "wlf22", "raw"); os.makedirs(OUT, exist_ok=True)
SCREENS = ["home","office","squad","player","sheet","training","mkacad","stats","world","calendar","cup","market","mkmsg","inbox","fllobby","club","fpfin","fpspons","kits","fpstad","cpmap","bzworld"]
async def main():
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": W, "height": 920 if W > 500 else 844})
            for s in (MOCK, PIN, SHIFT): await ctx.add_init_script(s)
            A = await ctx.new_page(); A.set_default_timeout(15000); url = f"http://localhost:{port}/index.html"
            await A.goto(url); await A.wait_for_timeout(800); await A.screenshot(path=f"{OUT}/{TAG}-{W}-landing.png")
            await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.screenshot(path=f"{OUT}/{TAG}-{W}-lobby.png")
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            await A.screenshot(path=f"{OUT}/{TAG}-{W}-home.png")
            print(await A.evaluate("()=>[...document.querySelectorAll('[data-o]')].filter(e=>e.offsetParent).map(e=>e.dataset.o+(e.dataset.k?':'+e.dataset.k:'')).join(' ')"))
            for s in SCREENS[1:]:
                try:
                    if s == "player":
                        await A.evaluate("()=>{const O=window.__online,E=O.econ(Date.now()),c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira'),id=E.squads[c][8];const f=document.getElementById('front'),t=document.createElement('button'); t.dataset.o='player'; t.dataset.pid=id; f.prepend(t); t.click()}")
                    else:
                        await A.evaluate("s=>{const f=document.getElementById('front')||document.body,t=document.createElement('button'); t.dataset.o=s; f.prepend(t); t.click(); t.remove()}", s)
                    await A.wait_for_timeout(1300); await A.mouse.move(2,2)
                    await A.screenshot(path=f"{OUT}/{TAG}-{W}-{s}.png"); print("shot", s)
                except Exception as e: print("ERR", s, str(e)[:100])
            try:
                await A.evaluate("()=>{window.__adv=(6*3600+90)*1000}"); await A.wait_for_timeout(3000)
                await A.evaluate("s=>{const f=document.getElementById('front')||document.body,t=document.createElement('button'); t.dataset.o=s; f.prepend(t); t.click(); t.remove()}", "overview"); await A.wait_for_timeout(1500)
                await A.locator("[data-o=enter] >> visible=true").first.click(timeout=5000); await A.wait_for_timeout(6000)
                await A.screenshot(path=f"{OUT}/{TAG}-{W}-match.png"); print("shot match")
            except Exception as e: print("ERR match", str(e)[:120])
            await b.close()
    finally: srv.kill()
asyncio.run(main())
