# X-Ray panel and broadcast packages: panel numbers equal the Sim's own counts, overlays toggle, the package is stable per league, VAR is presentational, no page errors.
import asyncio, subprocess, time, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHOTS = os.environ.get("SHOTS", "/tmp/xray")
from playwright.async_api import async_playwright
import _settle
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
def three_js():
    d = "/tmp/fml-three"; f = os.path.join(d, "node_modules/three/build/three.module.min.js")
    if not os.path.exists(f):
        os.makedirs(d, exist_ok=True); subprocess.run("npm init -y >/dev/null && npm i three@0.170.0 >/dev/null 2>&1", shell=True, cwd=d)
    return open(f, "rb").read()
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "8995"; os.makedirs(SHOTS, exist_ok=True); lib = three_js()
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]); ctx = await b.new_context(viewport={"width": 1470, "height": 900}); errs = []
            await ctx.route("https://cdn.jsdelivr.net/npm/three@0.170.0/**", lambda r: r.fulfill(body=lib, content_type="text/javascript", headers={"access-control-allow-origin": "*"}))
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(90000)
            await A.goto(f"http://localhost:{port}/index.html")
            # packages: at least 6 distinct, deterministic, stable per league, no real broadcaster names
            r = await A.evaluate("""()=>{const L=Broadcast.list(), k=x=>JSON.stringify(x);
              const lg=['Liga Lusitana','Premier League','La Liga','Bundesliga','Serie A','Ligue 1','Primeira Liga','Mundo X'];
              const ids=lg.map(n=>Broadcast.forLeague(n).id), again=lg.map(n=>Broadcast.forLeague(n).id);
              return [L.length, new Set(L.map(p=>p.id)).size, new Set(L.map(p=>p.sb)).size, new Set(L.map(p=>p.acc)).size, JSON.stringify(ids)===JSON.stringify(again), new Set(ids.slice(0,6)).size, L.map(p=>p.name)]}""")
            bad = [n for n in r[6] if any(w in n.upper() for w in ("SKY", "DAZN", "ESPN", "BEIN", "BT SPORT", "SPORT TV", "CANAL+", "MOVISTAR", "ELEVEN"))]
            ok("8 fictional broadcast packages, 6 scoreboard styles, stable per league, the 6 real-data leagues get 6 different packages", r[0] >= 6 and r[1] == r[0] and r[2] >= 6 and r[3] >= 6 and r[4] and r[5] == 6 and not bad, str(r))
            # into a match
            await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            for attempt in range(4):   # the lobby can take a moment to draw its practice-match button; try again if the friendly does not start
                for k in range(30):
                    if await A.evaluate("()=>!!document.querySelector('[data-o=friendlyai]')"): break
                    await A.evaluate("()=>{const b=document.querySelector('.fmtop [data-o=lobby]')||[...document.querySelectorAll('[data-o=fllobby]')].find(x=>x.offsetParent); b&&b.click()}"); await A.mouse.move(800, 450); await A.wait_for_timeout(1000)
                await A.evaluate("()=>{const b=document.querySelector('[data-o=friendlyai]'); b&&b.click()}")
                for k in range(40):
                    await A.wait_for_timeout(1000); await A.evaluate("()=>{const r=document.getElementById('readyb'); r&&r.offsetParent&&r.click()}")
                    if await A.evaluate("()=>document.body.classList.contains('inmatch')"): break
                if await A.evaluate("()=>document.body.classList.contains('inmatch')"): break
                await A.screenshot(path=f"{SHOTS}/entry-{attempt}.png")
            await A.wait_for_function("()=>document.body.classList.contains('inmatch') && window.__fm.am && window.__fm.am.tick>50", timeout=120000)
            r = await A.evaluate("()=>[document.body.dataset.bc, document.body.dataset.bcs, Broadcast.cur.id, Broadcast.key, !!document.getElementById('bcintro')]")
            ok("the league's package is applied on the match screen (body tags, intro card)", r[0] == r[2] and r[1] and r[4], str(r))
            # run the match to full time on the screen's copy, quickly (no changes to the Sim: only the view is stepped)
            await A.wait_for_function("()=>window.__fm.m && window.__fm.m.events.some(e=>e.type==='shot'||e.type==='header') && window.__fm.m.stats.passes[0]>5", timeout=300000)
            await A.evaluate("()=>XRay.toggle(true)"); await A.wait_for_timeout(1200)
            await A.screenshot(path=f"{SHOTS}/xray-live-1470.png")
            async def counts():
                return await A.evaluate("""()=>{const m=window.__fm.m, S=XRay.summary(), ev=m.events, n=t=>ev.filter(e=>(e.type==='shot'||e.type==='header')&&e.team===t).length;
                  return {S, passes:m.stats.passes, shots:[n(0),n(1)], statShots:m.stats.shots, xg:m.stats.xg.map(v=>+v.toFixed(3)), goals:[0,1].map(t=>ev.filter(e=>e.type==='goal'&&e.team===t).length), same: XRay.data.m===m,
                    dom:[+document.getElementById('xrpass').textContent, +document.getElementById('xrshots').textContent, +document.getElementById('xrxg0').textContent, +document.getElementById('xrxg1').textContent], tm:+document.getElementById('xray').dataset.t}}""")
            c = await counts()
            S = c["S"]
            ok("live: X-Ray passes equal Sim stats.passes, and every pass is an edge of the network", c["same"] and S["passes"] == c["passes"] and S["edgePasses"] == c["passes"] and S["other"] == [0, 0], json.dumps(c))
            ok("live: shot build-ups equal the Sim's shot and header events; xG equals stats.xg; goals equal goal events", S["shots"] == c["shots"] and S["shots"] == c["statShots"] and S["xg"] == c["xg"] and S["goals"] == c["goals"])
            await A.evaluate("()=>XRay.render()")
            c = await counts()
            ok("the panel shows those numbers (tabular figures)", c["dom"][0] == c["passes"][c["tm"]] and c["dom"][1] == sum(c["shots"]) and abs(c["dom"][2] - c["xg"][0]) < 0.006 and abs(c["dom"][3] - c["xg"][1]) < 0.006, str(c["dom"]))
            r = await A.evaluate("()=>{const e=document.getElementById('xray'), cs=getComputedStyle(e); return [e.classList.contains('on'), (cs.backdropFilter||cs.webkitBackdropFilter||'').includes('blur'), !!e.querySelector('#xrnet line'), !!e.querySelector('#xrheat rect'), e.querySelectorAll('.xrgr path').length, getComputedStyle(e.querySelector('.tn')).fontVariantNumeric]}")
            ok("glass panel with pass network, sprint heatmap and two xG race lines", r[0] and r[1] and r[2] and r[3] and r[4] == 2 and "tabular" in r[5], str(r))
            # overlays toggle (2D)
            await A.evaluate("()=>{const r=document.getElementById('rvl'); if(r){const b=[...r.querySelectorAll('button')].filter(b=>b.offsetParent).pop(); b&&b.click(); r.remove()}}")   # the welcome screen: this test walks past it
            await A.evaluate("()=>Stadium.toggle(false)"); await A.wait_for_timeout(500)
            r0 = await A.evaluate("()=>XRay.overlays")
            await A.click("[data-xro=ctrl]"); await A.click("[data-xro=shape]"); await A.wait_for_timeout(800)
            r1 = await A.evaluate("()=>[XRay.overlays, document.querySelector('[data-xro=ctrl]').getAttribute('aria-pressed')]")
            await A.screenshot(path=f"{SHOTS}/overlays-2d-1470.png")
            await A.click("[data-xro=ctrl]"); await A.click("[data-xro=shape]")
            r2 = await A.evaluate("()=>XRay.overlays")
            ok("pitch-control and team-shape overlays toggle on and off from the panel", not r0["ctrl"] and r1[0]["ctrl"] and r1[0]["shape"] and r1[1] == "true" and not r2["ctrl"] and not r2["shape"], str([r0, r1, r2]))
            await A.evaluate("()=>{XRay.setOverlay('ctrl',true)}"); await A.wait_for_timeout(400); await A.screenshot(path=f"{SHOTS}/control-2d-1470.png"); await A.evaluate("()=>{XRay.setOverlay('ctrl',false); XRay.setOverlay('shape',true)}"); await A.wait_for_timeout(400); await A.screenshot(path=f"{SHOTS}/shape-2d-1470.png"); await A.evaluate("()=>XRay.setOverlay('shape',false)")
            # full match, observed tick by tick on a separate copy: counts still equal the Sim at full time, and the result is identical to a clean run
            r = await A.evaluate("""()=>{const L=window.__fm.m; const mk=()=>Sim.createMatch(L.seed, [], {}); const a=mk(), c=mk(); let n=0; while(a.phase!=='full'&&n++<400000){a.step(); XRay.observe(a);} n=0; while(c.phase!=='full'&&n++<400000)c.step();
              const S=XRay.summary(), ev=a.events, k=t=>ev.filter(e=>(e.type==='shot'||e.type==='header')&&e.team===t).length;
              const out=[Sim.hash(a)===Sim.hash(c), a.score.join()===c.score.join(), JSON.stringify(S.passes)===JSON.stringify(a.stats.passes), JSON.stringify(S.edgePasses)===JSON.stringify(a.stats.passes), S.shots[0]===k(0)&&S.shots[1]===k(1), JSON.stringify(S.xg)===JSON.stringify(a.stats.xg.map(v=>+v.toFixed(3))), S, a.stats.passes, a.score];
              XRay.observe(L); return out}""")
            ok("full 90 minutes observed: passes, shots and xG equal the Sim; the result and hash match a clean run (X-Ray never changes the Sim)", all(r[:6]), json.dumps(r))
            await A.wait_for_timeout(1500); await A.evaluate("()=>{XRay.toggle(true); XRay.render()}"); await A.wait_for_timeout(600)
            await A.screenshot(path=f"{SHOTS}/xray-ft-1470.png")
            await A.evaluate("()=>{document.getElementById('xray').dataset.b=0; XRay.render()}"); await A.wait_for_timeout(2600); await A.screenshot(path=f"{SHOTS}/buildup-1470.png")
            # VAR banner is presentational (forced through the same path)
            await A.evaluate("()=>{const D=XRay.data; D.vars.push({kind:'Offside',verdict:'Offside confirmed',team:0,tick:D.m.tick,t:D.m.time,margin:0.42}); XRay.frame(D.m)}"); await A.wait_for_timeout(500)
            r = await A.evaluate("()=>{const v=document.getElementById('xrvar'); return [!!v, v&&v.textContent, XRay.holding(), window.__fm.m.score.join()]}")
            await A.screenshot(path=f"{SHOTS}/var-1470.png"); await A.wait_for_timeout(2600)
            r2 = await A.evaluate("()=>[!!document.getElementById('xrvar'), XRay.holding(), window.__fm.m.score.join()]")
            ok("VAR check: a glass banner and a short hold, then it clears; the score is untouched", r[0] and "VAR" in r[1] and r[2] and not r2[0] and not r2[1] and r[3] == r2[2], str([r, r2]))
            # goal graphic from the package
            await A.evaluate("()=>Broadcast.goal(0,'Test','1–0')"); await A.wait_for_timeout(500)
            r = await A.evaluate("()=>{const g=document.getElementById('bcgl'); return [g.classList.contains('on'), g.querySelector('b').textContent, Broadcast.cur.word]}")
            await A.screenshot(path=f"{SHOTS}/goal-graphic-1470.png")
            ok("goal graphic uses the package word and style", r[0] and r[1] == r[2], str(r))
            # 3D LEDs follow the package
            await A.evaluate("()=>{Stadium.toggle(true); Broadcast.apply('Serie A')}")
            await A.wait_for_function("()=>window.__st3d && window.__st3d.on", timeout=60000); await A.wait_for_timeout(2500)
            r = await A.evaluate("()=>[Broadcast.cur.id, document.body.dataset.bcs]")
            await A.screenshot(path=f"{SHOTS}/package-3d-{r[0]}-1470.png")
            ok("switching league switches the package in 3D (stadium rebuilds with its LED scheme)", r[0] == "mer" and r[1] == "angle", str(r))
            await A.set_viewport_size({"width": 390, "height": 844}); await A.evaluate("()=>{Stadium.toggle(false); XRay.toggle(true)}"); await A.wait_for_timeout(1200); await A.screenshot(path=f"{SHOTS}/xray-390.png")
            errs = [e for e in errs if "wch.track" not in e]   # the test MOCK of Supabase has no presence.track (pre-existing, outside this feature)
            ok("no page errors", not errs, str(errs[:3]))
            await b.close()
    finally:
        srv.terminate()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
