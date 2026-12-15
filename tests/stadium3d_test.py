# 3D stadium: mounts on the match screen, deterministic spec, Classic 2D toggle, no page errors, frame time, screenshots (day / night / rain at 1470 and 390).
# Round 2: one-draw-call crowd, mowing patterns, rigged players with numbers, net ripple, goal replay, half-time bench camera, glass scoreboard, High-preset frame time.
import asyncio, subprocess, time, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHOTS = os.environ.get("SHOTS", "/tmp/stadium2")
from playwright.async_api import async_playwright
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
def three_js():   # the page loads three.js from cdn.jsdelivr; tests serve the same pinned file from a local npm cache
    d = "/tmp/fml-three"; f = os.path.join(d, "node_modules/three/build/three.module.min.js")
    if not os.path.exists(f):
        os.makedirs(d, exist_ok=True); subprocess.run("npm init -y >/dev/null && npm i three@0.170.0 >/dev/null 2>&1", shell=True, cwd=d)
    return open(f, "rb").read()
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "8981"; os.makedirs(SHOTS, exist_ok=True); lib = three_js()
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]); ctx = await b.new_context(viewport={"width": 1470, "height": 900}); errs = []
            await ctx.route("https://cdn.jsdelivr.net/npm/three@0.170.0/**", lambda r: r.fulfill(body=lib, content_type="text/javascript", headers={"access-control-allow-origin": "*"}))
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(90000)
            await A.goto(f"http://localhost:{port}/index.html")
            # deterministic spec and plan
            r = await A.evaluate("""()=>{const a=Stadium.spec({idx:4,short:'CVE',level:2,a:'#123456',b:'#ffffff'}), b=Stadium.spec({idx:4,short:'CVE',level:2,a:'#123456',b:'#ffffff'}), c=Stadium.spec({idx:5,short:'MDO',level:3});
              return [JSON.stringify(a)===JSON.stringify(b), Stadium.build(a).hash===Stadium.build(b).hash, JSON.stringify(a)!==JSON.stringify(c), Stadium.spec({idx:4,short:'CVE',level:1}).capacity<a.capacity&&a.capacity<Stadium.spec({idx:4,short:'CVE',level:3}).capacity, a]}""")
            ok("same seed gives the same stadium spec and plan; clubs differ; a higher ground level is bigger", r[0] and r[1] and r[2] and r[3], json.dumps(r[4]))
            r = await A.evaluate("()=>{const s=new Set();for(let i=0;i<40;i++){const x=Stadium.spec({idx:i,short:'C'+i,level:1+i%3});s.add(x.tiers+x.roof+x.floodlights)}return s.size}")
            ok("the clubs' grounds vary (tiers, roof, floodlights)", r >= 4, str(r))
            r = await A.evaluate("()=>{const s=new Set();for(let i=0;i<40;i++)s.add(Stadium.spec({idx:i,short:'C'+i,level:2}).mow);return [...s]}")
            ok("mowing patterns vary by club (stripes, checks and more)", len(r) >= 3 and "stripes" in r and "checks" in r, str(r))
            # into a match
            await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            await A.evaluate("()=>document.querySelector('.fmtop [data-o=lobby]').click()"); await A.mouse.move(800, 450); await A.wait_for_timeout(800)
            await A.evaluate("()=>{const b=document.querySelector('[data-o=friendlyai]'); b&&b.click()}")
            await A.wait_for_function("()=>document.body.classList.contains('inmatch') && window.__fm.am && window.__fm.am.tick>50", timeout=120000)
            await A.wait_for_function("()=>window.__st3d && window.__st3d.on", timeout=30000)
            r = await A.evaluate("()=>{const c=document.getElementById('c3d');return [!!c, c&&c.width>0, window.__st3d]}")
            ok("the 3D canvas mounts on the match screen", r[0] and r[1], json.dumps(r[2])[:300])
            await A.wait_for_timeout(2500)
            ms = await A.evaluate("()=>Stadium.frameMs"); avg = sum(ms) / max(1, len(ms)); p90 = sorted(ms)[int(len(ms) * 0.9)] if ms else 99
            ok("frame time under 20 ms (update + render, sampled)", len(ms) > 20 and avg < 20, f"avg {avg:.1f} ms, p90 {p90:.1f} ms over {len(ms)} frames, quality {await A.evaluate('()=>Stadium.quality')}")
            # ---- round 2 ----
            r = await A.evaluate("()=>[window.__st3d.crowdDraws, window.__st3d.crowd, Stadium.stats]")
            ok("the crowd is one draw call and fills the ground", r[0] == 1 and r[1] > 3000, str(r))
            r = await A.evaluate("""()=>{const s=document.querySelector('.score'), b=s.getBoundingClientRect(), e=document.elementFromPoint(b.left+b.width/2, b.top+b.height/2), cs=getComputedStyle(s), tm=getComputedStyle(s.querySelector('.team')||s);
              return [b.width>0&&b.height>0, !!e&&s.contains(e), (cs.backdropFilter||cs.webkitBackdropFilter||'').includes('blur'), tm.backgroundColor, document.body.classList.contains('st3d'), +cs.zIndex]}""")
            ok("the glass scoreboard shows over the 3D view (on top, blurred glass, no white plates)", r[0] and r[1] and r[2] and r[4] and "238, 241, 246" not in r[3], str(r))
            await A.wait_for_timeout(5000); await A.evaluate("()=>Stadium.goal(0, 1)"); await A.wait_for_timeout(300)
            r = await A.evaluate("()=>[window.__st3d.mode, Stadium.mode, Stadium.debug]"); ok("a goal keeps the broadcast camera live first", r[1] == "broadcast", str(r))
            await A.wait_for_function("()=>Stadium.mode==='replay'", timeout=15000)
            r = await A.evaluate("()=>{const t=document.getElementById('st3rp');return [Stadium.mode, !!t&&t.textContent, t&&getComputedStyle(t).backdropFilter]}")
            ok("then the goal replays from the low end-line camera with a glass Replay tag", r[0] == "replay" and r[1] == "Replay" and "blur" in (r[2] or ""), str(r))
            await A.wait_for_timeout(700); await A.screenshot(path=f"{SHOTS}/replay-1470.png")
            await A.wait_for_function("()=>Stadium.mode==='broadcast'", timeout=20000)
            ok("the replay ends and the tag goes", await A.evaluate("()=>!document.getElementById('st3rp')"))
            await A.evaluate("()=>Stadium.bench(6)"); await A.wait_for_timeout(1200)
            ok("half time cuts to the bench camera", await A.evaluate("()=>Stadium.mode") == "bench"); await A.screenshot(path=f"{SHOTS}/bench-1470.png")
            await A.evaluate("()=>Stadium.bench(0)")
            # High preset frame time on a big ground (swiftshader: CPU rasteriser, so the budget is loose; real GPUs are far faster)
            await A.evaluate("()=>{Stadium.setQualityTo('high'); Stadium.setLook(Object.assign({}, Stadium.look, {level:3, idx:5, short:'BIG'}))}")
            await A.wait_for_function("()=>window.__st3d && window.__st3d.on && window.__st3d.quality==='high'", timeout=30000); await A.wait_for_timeout(3000)
            ms = await A.evaluate("()=>Stadium.frameMs"); avg = sum(ms) / max(1, len(ms)); um = await A.evaluate("()=>Stadium.updateMs"); uavg = sum(um) / max(1, len(um)); st = await A.evaluate("()=>[Stadium.stats, window.__st3d.crowd, window.__st3d.crowdDraws, window.__st3d.spec]")
            ok("High preset on a 3-tier ground: crowd one draw call, under 120 draw calls, under 600k triangles, per-frame JS under 12 ms even on a loaded CPU rasteriser", st[2] == 1 and st[0]["calls"] < 120 and st[0]["triangles"] < 600000 and uavg < 12, f"update {uavg:.2f} ms, update+render {avg:.1f} ms (swiftshader) over {len(ms)} frames; {json.dumps(st)[:300]}")
            async def shot(name, tod, wx):
                await A.evaluate(f"()=>{{Stadium.setTime('{tod}'); Stadium.setWeather('{wx}')}}"); await A.wait_for_function("()=>window.__st3d && window.__st3d.on", timeout=30000); await A.wait_for_timeout(1500)
                await A.screenshot(path=f"{SHOTS}/{name}.png")
            for vw, vh in ((1470, 900), (390, 844)):
                await A.set_viewport_size({"width": vw, "height": vh}); await A.wait_for_timeout(400)
                await A.evaluate("()=>{Stadium.setTime('night'); Stadium.setWeather('clear')}"); await A.wait_for_function("()=>window.__st3d && window.__st3d.on", timeout=30000); await A.wait_for_timeout(7000)
                await A.evaluate("()=>Stadium.replay()"); await A.wait_for_timeout(1500); await A.screenshot(path=f"{SHOTS}/replay-night-{vw}.png")
                await A.wait_for_function("()=>Stadium.mode!=='replay'", timeout=20000)
                for tod, wx in (("day", "clear"), ("night", "clear"), ("dusk", "rain")): await shot(f"{tod}-{wx}-{vw}", tod, wx)
            await A.set_viewport_size({"width": 1470, "height": 900})
            r = await A.evaluate("()=>window.__st3d.wx"); ok("rain follows the match weather setting", r == "rain")
            # a big ground with corner pylons, at night and by day, late in the season (worn goal mouths)
            await A.evaluate("()=>{let i=0;for(;i<200;i++){const x=Stadium.spec({idx:i,short:'P'+i,level:3});if(x.floodlights==='corner'&&x.roof==='full'&&x.tiers===3)break}Stadium.setLook(Object.assign({},Stadium.look,{level:3,idx:i,short:'P'+i,wear:0.9,wx:'clear'}))}")
            for tod in ("night", "day"):
                await A.evaluate(f"()=>Stadium.setTime('{tod}')"); await A.wait_for_function("()=>window.__st3d && window.__st3d.on", timeout=30000); await A.wait_for_timeout(1500)
                await A.screenshot(path=f"{SHOTS}/{tod}-bigground-1470.png")
            ok("late-season wear and the club's mowing pattern reach the 3D view", await A.evaluate("()=>window.__st3d.wear>0.8 && !!window.__st3d.mow"))
            # toggle back to 2D and on again
            await A.click("#st3b"); await A.wait_for_timeout(500)
            r = await A.evaluate("()=>[!!document.getElementById('c3d'), document.getElementById('st3b').textContent, Stadium.enabled, document.getElementById('c').offsetWidth>0]")
            ok("the toggle returns to Classic 2D (3D canvas removed, 2D canvas shown)", not r[0] and r[1] == "Classic 2D" and r[3], str(r))
            await A.screenshot(path=f"{SHOTS}/classic2d-1470.png")
            await A.click("#st3b"); await A.wait_for_function("()=>window.__st3d && window.__st3d.on", timeout=30000)
            ok("and back to 3D", await A.evaluate("()=>!!document.getElementById('c3d')"))
            r = await A.evaluate("()=>{try{return localStorage.getItem('fm-st3d')}catch(e){return 'x'}}"); ok("choice saved in localStorage", r == "1", str(r))
            await A.click("#st3q"); await A.wait_for_function("()=>window.__st3d && window.__st3d.on", timeout=30000)
            r = await A.evaluate("()=>[Stadium.quality, localStorage.getItem('fm-st3q'), window.__st3d.quality]"); ok("quality setting cycles and is saved", r[0] == r[1] == r[2], str(r))
            # leaving the match screen disposes of the scene
            await A.click("#lobby"); await A.wait_for_timeout(1500)
            r = await A.evaluate("()=>[!!document.getElementById('c3d'), Stadium.on]"); ok("leaving the match screen disposes of the 3D view", r == [False, False], str(r))
            errs = [e for e in errs if "wch.track" not in e and "track is not a function" not in e]; ok("no page errors", not errs, "; ".join(errs[:3]))
            await b.close()
    finally: srv.kill()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
