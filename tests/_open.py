# Shared by the screen tests and the picture scripts: starts a server on a free port, opens the game against the MOCK league, founds a club, goes to a screen.
#   from _open import game;  async with game(gl=True) as g:  await g.go("kits"); await g.shot("/tmp/x.png")
import asyncio, os, socket, subprocess, sys, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, "full_online_test.py")).read().split('MOCK = r"""')[1].split('"""')[0]; PIN = open(os.path.join(HERE, "fair_test.py")).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(%s); Date.now=()=>T+(d()-b);})();"
from playwright.async_api import async_playwright
class G:
    async def go(self, o, ms=1500, **d):
        await self.A.evaluate("([o,d])=>{const t=document.createElement('button');t.dataset.o=o;Object.assign(t.dataset,d);t.hidden=true;document.getElementById('front').prepend(t);t.click();t.remove()}", [o, d]); await self.A.wait_for_timeout(ms)
    async def shot(self, p, **k): await self.A.screenshot(path=p, **k)
    async def quiet(self):   # close first-run tips so they are not in the pictures
        await self.A.evaluate("()=>{document.querySelectorAll('.gp-cm,.gp-cm-ring,#fmlonb,#fmlring').forEach(e=>e.remove());}")
@contextlib.asynccontextmanager
async def game(w=1470, h=920, gl=False, now="2026,11,22,13,0", club=True, init=(), root=ROOT):
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close()
    srv = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1", "--directory", root], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); await asyncio.sleep(.8)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"] if gl else []); ctx = await b.new_context(viewport={"width": w, "height": h})
            for x in (MOCK, PIN, SHIFT % now, *init): await ctx.add_init_script(x)
            g = G(); g.b, g.ctx = b, ctx; g.A = A = await ctx.new_page(); g.errs = []; A.on("pageerror", lambda e: g.errs.append(str(e)) if "track" not in str(e) else None); A.set_default_timeout(60000); g.url = f"http://localhost:{port}/index.html"; await A.goto(g.url)
            if club:
                await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500); await A.fill("#lbcname", "Atletico Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(3000)
                for t in ("^Skip$", "Go to my office"): await A.evaluate("r=>{const b=[...document.querySelectorAll('button')].find(e=>new RegExp(r).test(e.textContent.trim())); b&&b.click()}", t); await A.wait_for_timeout(1000)
                await g.quiet()
            yield g; await b.close()
    finally: srv.terminate()
