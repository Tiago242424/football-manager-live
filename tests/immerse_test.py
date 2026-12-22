# The chance camera and match-day touches in the browser: zoom on a goal and on a miss, wide with the setting off and with reduced motion, same result with the view on, pulse after a goal, R replays, 390 px fits.
import asyncio, subprocess, time, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PORT = sys.argv[1] if len(sys.argv) > 1 else "8991"
from playwright.async_api import async_playwright
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
A0 = 'const { PITCH, DT, createMatch } = Sim;'; B0 = 'const { PITCH, DT } = Sim; const createMatch = (s, sc, o) => Sim.createMatch(s, sc, Object.assign({ engine: 16 }, o || {}));'
async def patch(route):
    r = await route.fetch(); b = await r.text(); assert A0 in b; await route.fulfill(response=r, body=b.replace(A0, B0))
PRE = """(seed)=>{const F=window.__fm,G=F.G; G.live=null; G.seed=seed; F.play(); F.setPaused(true); const m=F.m,C=ChanceCam.create(); let n=0; while(m.phase!=='full'&&n++<400000){m.step(); ChanceCam.step(C,m,0.02);}
  const g=m.events.filter(e=>e.type==='goal').map(e=>e.t); return {hash:Sim.hash(m),goals:g,log:C.log.map(z=>Object.assign({goal:g.some(t=>t>=z.t-.2&&t<=(z.end||1e9))},z))}}"""
SEEK = """([seed,t])=>{const F=window.__fm,G=F.G; if(seed!=null){G.live=null; G.seed=seed; F.play();} F.setPaused(true); const f=document.getElementById('front'); if(f) f.classList.remove('on'); const m=F.m; F.setSpeed(1); let n=0; while(m.time<t&&m.phase!=='full'&&n++<400000){m.step(); GoalRead.tick(m);} window.__z=1; F.setPaused(false);}"""
WATCH = "()=>{const f=()=>{requestAnimationFrame(f); const V=window.__fm.cz.V; if(V&&!window.__fm.cz.moment&&!window.__fm.cz.replaying) window.__z=Math.max(window.__z||1,V.z);}; f();}"
async def page(b, w=1470, h=900, **kw):
    ctx = await b.new_context(viewport={"width": w, "height": h}, **kw); await ctx.route("**/index.html", patch); await ctx.add_init_script("try{localStorage.setItem('fm-st3d-v','td');localStorage.setItem('fm-st3d','0')}catch(e){}")
    A = await ctx.new_page(); A.set_default_timeout(240000); A.errs = []; A.on("pageerror", lambda e: A.errs.append(str(e))); await A.goto(f"http://localhost:{PORT}/index.html"); await A.wait_for_timeout(2000); return A
async def until(A, js, s=40):
    t = time.time()
    while time.time() - t < s:
        if await A.evaluate(js): return True
        await A.wait_for_timeout(80)
    return False
async def main():
    srv = subprocess.Popen(["python3", "-m", "http.server", PORT, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as pw:
            b = await pw.chromium.launch(); A = await page(b); await A.evaluate(WATCH); seed = r = None
            for s in range(3, 12):
                r = await A.evaluate(PRE, s); g = [z for z in r["log"] if z["goal"] and z["shot"]]; ms = [z for z in r["log"] if not z["goal"] and z["shot"] and z["k"] != "long"]
                if g and ms: seed = s; break
            ok("a match with a goal and a missed chance", seed is not None, f"seed {seed}, {len(r['log'])} looks, {len(r['goals'])} goals")
            first, second = sorted([("miss", ms[0]), ("goal", g[0])], key=lambda q: q[1]["t"]); s0 = seed
            for k, z in (first, second):
                await A.evaluate(SEEK, [s0, z["t"] - 1.5]); s0 = None; await until(A, "()=>window.__fm.m.time>=%f" % ((z.get("end") or z["t"] + 5) - 0.3 if k == "miss" else z["t"] + 0.1))
                if k == "goal": await until(A, "()=>window.__fm.cz.moment")
                zz = await A.evaluate("()=>window.__z"); ok(f"the camera leans in before a {k} is decided", zz > 1.15, f"{zz:.2f}x")
                if k == "goal":
                    ok("the pulse opens after the goal, scorer and rating on it", await until(A, "()=>{const p=document.querySelector('.mpulse.on'); return !!p&&/\\d\\.\\d/.test(p.querySelector('header').innerText)}", 25), (await A.evaluate("()=>document.querySelector('.mpulse').innerText"))[:60].replace("\n", " "))
                    ok("the pulse sits clear of the goal", await A.evaluate("()=>{const z=window.__fm.cz,gx=ChanceCam.atk(window.__fm.m,z.S.team),r=document.querySelector('.mpulse').getBoundingClientRect(),q=z.at(gx,34); return !q||q[0]<r.left||q[0]>r.right}"))
                    ok("the replay ends and play goes on", await until(A, "()=>!window.__fm.cz.replaying&&!window.__fm.cz.moment", 40)); ok("the Replay button is there", await until(A, "()=>document.getElementById('imrp').classList.contains('on')", 4))
                    await A.keyboard.press("r"); ok("R shows it again", await until(A, "()=>window.__fm.cz.replaying", 3)); await until(A, "()=>!window.__fm.cz.replaying", 30); ok("the pulse closes by itself", await until(A, "()=>!document.querySelector('.mpulse.on')", 12))
            h = await A.evaluate("()=>{const m=window.__fm.m; window.__fm.setPaused(true); let n=0; while(m.phase!=='full'&&n++<400000) m.step(); return Sim.hash(m)}"); ok("same match, same hash, with the view on", h == r["hash"], f"{h} {r['hash']}")
            await A.evaluate("()=>window.__fm.cz.set(false)"); await A.evaluate("()=>{window.__z=1}"); z = g[0]; await A.evaluate(SEEK, [seed, z["t"] - 1]); await until(A, "()=>window.__fm.m.time>=%f" % (z["t"] + 1.2)); zz = await A.evaluate("()=>window.__fm.cz.V.z"); ok("setting off: always wide", zz < 1.001, zz); ok("the setting is remembered", await A.evaluate("()=>localStorage.getItem('fm-zoom')") == "0")
            ok("no page errors", not A.errs, str(A.errs[:2])); await A.context.close()
            A = await page(b, 1470, 900, reduced_motion="reduce"); await A.evaluate(WATCH); r = await A.evaluate(PRE, seed); z = [q for q in r["log"] if q["shot"]][0]; await A.evaluate(SEEK, [seed, z["t"] - 1]); await until(A, "()=>window.__fm.m.time>=%f" % (z["t"] + 1.5)); ok("reduced motion: always wide", await A.evaluate("()=>window.__z") < 1.001); await A.context.close()
            A = await page(b, 390, 844, device_scale_factor=2, has_touch=True); await A.evaluate(WATCH); r = await A.evaluate(PRE, seed); z = [q for q in r["log"] if q["shot"] and q["k"] != "long"][0]; await A.evaluate(SEEK, [seed, z["t"] - 1.5]); await until(A, "()=>window.__fm.m.time>=%f" % (z["t"] + 0.8)); zz = await A.evaluate("()=>window.__z"); ok("phone: the camera leans in", zz > 1.1, f"{zz:.2f}x"); ok("phone: nothing wider than the screen", await A.evaluate("()=>document.documentElement.scrollWidth<=390")); await A.context.close(); await b.close()
    finally: srv.terminate()
    print(f"{sum(R)} passed, {len(R) - sum(R)} failed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
