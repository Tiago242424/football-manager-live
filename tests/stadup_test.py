# Stadium upgrades: five levels from the Blender kit (art/3d/stadium), a replayed `stadium` event (cost, days, one level at a time,
# forged events ignored), capacity x fill feeds the home gate, every level GLB loads in the match view and in the preview,
# the match shows the club's level, the upgrade panel in Club and in the boardroom window, no page errors.
# Clock starts 16 Dec 13:00 UTC (after STAD_T). Contact sheet of the five levels: /tmp/stadup/levels.png
import asyncio, subprocess, time, sys, os, io, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,16,13,0); window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();"
SHOTS = os.environ.get("SHOTS", "/tmp/stadup")
def three_js():   # three.js 0.170 (the match stadium) from a local npm cache, as in stadium3d_test
    d = "/tmp/fml-three"; f = os.path.join(d, "node_modules/three/build/three.module.min.js")
    if not os.path.exists(f): os.makedirs(d, exist_ok=True); subprocess.run("npm init -y >/dev/null && npm i three@0.170.0 >/dev/null 2>&1", shell=True, cwd=d)
    return open(f, "rb").read()
def vendor():    # three.js r128 + GLTFLoader (the Model3D viewer), as in asset3d_test
    V = os.environ.get("THREE_DIR", os.path.join(HERE, ".vendor", "three-0.128.0")); core = os.path.join(V, "node_modules/three/build/three.min.js")
    if not os.path.exists(core): subprocess.run(["npm", "install", "--prefix", V, "--silent", "three@0.128.0"], check=True)
    return core, os.path.join(V, "node_modules/three/examples/js/loaders/GLTFLoader.js")
from playwright.async_api import async_playwright
import _settle
from PIL import Image
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "8988"; os.makedirs(SHOTS, exist_ok=True); lib = three_js(); core, loader = vendor()
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]); ctx = await b.new_context(viewport={"width": 1280, "height": 900}); errs = []
            await ctx.route("https://cdn.jsdelivr.net/npm/three@0.170.0/**", lambda r: r.fulfill(body=lib, content_type="text/javascript", headers={"access-control-allow-origin": "*"}))
            async def old(route): await route.fulfill(path=loader if "GLTFLoader" in route.request.url else core, content_type="application/javascript")
            await ctx.route("**/three.min.js", old); await ctx.route("**/GLTFLoader.js", old)
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(120000)
            await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            E = "const O=window.__online,E=O.econ(Date.now()),c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira');"
            await A.wait_for_function("()=>window.__online._world().clubs.some(x=>x.name==='Atlético Ribeira')", timeout=30000); await A.wait_for_timeout(500)
            r = await A.evaluate(f"()=>{{{E} return [E.stad(c), E.cash[c], E.STAD]}}"); s0, cash0, ST = r
            ok("a new club starts on its base ground (level 1, 4,000 seats)", s0["lvl"] == 1 and s0["cap"] == 4000 and not s0["q"], str(s0))
            # forged and invalid events
            r = []
            for ev, why in (("{lvl:3}", "skips a level"), ("{lvl:2, uid:'intruder-1'}", "forged uid"), ("{lvl:'2x'}", "junk level"), ("{lvl:6}", "past level 5")):
                x = await A.evaluate(f"async()=>{{{E} await O._emit('stadium',{ev}); const E2=O.econ(Date.now()+1000); return [E2.stad(c).lvl, !!E2.stad(c).q, E2.cash[c]]}}"); r.append([why] + x)
            ok("a skipped level, a forged uid, junk and a level past 5 are all ignored", all(x[1] == 1 and not x[2] and x[3] == cash0 for x in r), str(r))
            r = await A.evaluate(f"async()=>{{{E} await O._emit('stadium',{{lvl:2}}); const E2=O.econ(Date.now()+2000); return [E2.stad(c), E2.cash[c], E2.ledger.filter(x=>x.club===c&&x.kind==='build').map(x=>x.why)]}}")
            ok("level 2 bought: cost paid up front, built over its days, a third of the seats shut", r[0]["q"] and r[1] == cash0 - ST["cost"][1] and r[0]["q"]["lvl"] == 2 and abs(r[0]["q"]["ready"] - r[0]["q"]["at"] - ST["days"][1] * 864e5) < 1 and r[0]["cap"] == 2800, str(r))
            r = await A.evaluate(f"async()=>{{{E} await O._emit('stadium',{{lvl:3}}); const E2=O.econ(Date.now()+3000); return [E2.stad(c).q.lvl, E2.cash[c]]}}")
            ok("one level at a time: level 3 refused while level 2 is building", r[0] == 2 and r[1] == cash0 - ST["cost"][1], str(r))
            g1 = await A.evaluate(f"()=>{{{E} return E.gateOf(c, 0.5)}}")
            await A.evaluate("()=>{window.__adv=3*864e5+3600e3}")
            r = await A.evaluate(f"()=>{{{E} return [E.stad(c), E.ledger.filter(x=>x.club===c&&/opens/.test(x.why)).length, E.gateOf(c, 0.5), E.gateOf(c, 1)]}}")
            ok("after its build days level 2 opens with 12,000 seats", r[0]["lvl"] == 2 and r[0]["cap"] == 12000 and not r[0]["q"] and r[1] == 1, str(r[:2]))
            g2, gf = r[2], r[3]
            ok("capacity feeds the gate: capacity x fill x ticket", g2["gate"] > g1["gate"] * 3 and g2["att"] == int(12000 * 0.75) and g2["gate"] in (round(9000 * ST["ticket"] / 1000) * 1000, round(9000 * ST["ticket"] * 0.5 / 1000) * 1000) and gf["att"] == 11400, f"{g1} -> {g2}")
            # determinism: replaying the same log from scratch in a second browser gives the same state
            snap = await A.evaluate(f"()=>{{{E} return JSON.stringify([E.stad(c), E.cash[c], E.STAD])}}")
            r = await A.evaluate(f"()=>{{const O=window.__online; const t=Date.now(); const a=JSON.stringify((X=>[X.stad(0),X.cash])(O.econ(t+5000))); const b2=JSON.stringify((X=>[X.stad(0),X.cash])(O.econ(t+9000))); return a===b2}}")
            B = await ctx.new_page(); B.on("pageerror", lambda e: errs.append(str(e))); await B.goto(f"http://localhost:{port}/index.html"); await B.wait_for_timeout(3000)
            await B.evaluate("()=>{window.__adv=3*864e5+3600e3}")
            try:
                await B.click("[data-o=open] >> visible=true", timeout=8000); await B.fill("#oname", "Tiago"); await B.click("[data-o=play] >> visible=true"); await B.wait_for_timeout(2500)
            except Exception: pass
            snapB = await B.evaluate(f"()=>{{try{{{E} return JSON.stringify([E.stad(c), E.cash[c], E.STAD])}}catch(e){{return String(e)}}}}")
            ok("deterministic: the same log replays to the same stadium and bank in a second browser, at any time key", r and snapB == snap, snapB[:120])
            await B.close()
            # Club screen and boardroom window: the panel with a 3D preview of the next level
            await A.click("[data-o=club] >> visible=true"); await A.wait_for_timeout(800)
            await A.wait_for_function("()=>{const e=document.querySelector('.stadpan .m3d'); return e && /ready|fallback/.test(e.dataset.state||'')}", timeout=60000)
            r = await A.evaluate("()=>{const e=document.querySelector('.stadpan .m3d'); return [e.dataset.state, e.dataset.m3d, document.querySelector('.stadpan [data-o=stadup]')?.dataset.lvl]}")
            ok("Club screen: stadium panel previews level 3 in 3D and offers it", r[0] == "ready" and r[1].endswith("level-3.glb") and r[2] == "3", str(r))
            await A.wait_for_timeout(1500); await (await A.query_selector(".stadpan")).screenshot(path=f"{SHOTS}/club-panel.png")
            await A.click(".fmtop [data-o=office]"); await A.mouse.move(800, 450); await A.wait_for_timeout(400)
            await A.mouse.move(760, 870); await A.wait_for_timeout(400); await A.click(".ofcdoors button[data-k=boardroom]"); await A.mouse.move(800, 450); await A.wait_for_timeout(2600)
            await A.click(".ofcspot[data-k=window]", force=True); await A.wait_for_selector(".ofcclose.in", timeout=20000)
            await A.wait_for_function("()=>{const e=document.querySelector('.ofcclose .stadpan .m3d'); return e && e.dataset.state==='ready'}", timeout=60000); await A.wait_for_timeout(1500)
            await A.screenshot(path=f"{SHOTS}/boardroom.png")
            cash1 = await A.evaluate(f"()=>{{{E} return E.cash[c]}}")
            if cash1 >= ST["cost"][2]:
                await A.click(".ofcclose [data-o=stadup]"); await A.wait_for_timeout(1200)
                r = await A.evaluate(f"()=>{{{E} return [E.stad(c).q && E.stad(c).q.lvl, E.cash[c]]}}")
                ok("boardroom: Build level 3 starts the work and charges its cost", r[0] == 3 and r[1] == cash1 - ST["cost"][2], str(r))
            else:
                ok("boardroom: Build level 3 is disabled when the bank cannot pay", await A.locator(".ofcclose [data-o=stadup][disabled]").count() == 1, str(cash1))
            await A.screenshot(path=f"{SHOTS}/boardroom-after.png")
            # contact sheet: the five levels in the preview viewer, seats in a club red
            await A.keyboard.press("Escape"); await A.wait_for_timeout(400)
            await A.evaluate("""()=>{const w=document.createElement('div'); w.id='stadsheet'; w.style.cssText='position:fixed;inset:0;z-index:99999;background:#10151c;display:grid;grid-template-columns:repeat(3,1fr);gap:6px;padding:6px';
              for(let n=1;n<=5;n++){const d=document.createElement('div'); d.style.cssText='height:420px;position:relative;background:radial-gradient(ellipse at 50% 60%,#2c3746,#10151c 80%)'; d.id='lv'+n; w.appendChild(d);} document.body.appendChild(w);
              for(let n=1;n<=5;n++) Model3D.show(document.getElementById('lv'+n),'art/3d/stadium/level-'+n+'.glb',{tint:{seats:'#c8102e'},elev:0.6,yaw:-0.6,spin:false});}""")
            await A.wait_for_function("()=>[1,2,3,4,5].every(n=>document.getElementById('lv'+n).dataset.state==='ready')", timeout=90000); await A.wait_for_timeout(1500)
            r = await A.evaluate("()=>[1,2,3,4,5].map(n=>+document.getElementById('lv'+n).dataset.tris)")
            ok("each level GLB loads in the viewer and grows level by level", all(r[i] < r[i + 1] for i in range(4)) and all(x > 0 for x in r), str(r))
            tiles = []
            for n in range(1, 6): tiles.append(Image.open(io.BytesIO(await A.locator(f"#lv{n}").screenshot())).convert("RGB"))
            w, h = tiles[0].size; sheet = Image.new("RGB", (w * 3, h * 2), (16, 21, 28))
            for i, t in enumerate(tiles): sheet.paste(t, ((i % 3) * w, (i // 3) * h))
            sheet.save(f"{SHOTS}/levels.png"); await A.evaluate("()=>{const w=document.getElementById('stadsheet'); [1,2,3,4,5].forEach(n=>{try{Model3D.hide(document.getElementById('lv'+n))}catch(e){}}); w.remove()}"); await A.wait_for_function("()=>!document.getElementById('stadsheet')")
            # the match view: the club's level from the economy, then every level through setLook
            await A.evaluate("()=>document.querySelector('.fmtop [data-o=lobby]').click()"); await A.mouse.move(800, 450); await A.wait_for_timeout(800)
            for _ in range(6):   # the lobby can take a while to draw on a busy machine: retry the friendly button
                await A.evaluate("()=>{if(!document.querySelector('[data-o=friendlyai]')){const l=document.querySelector('.fmtop [data-o=lobby]'); l&&l.click()} const b=document.querySelector('[data-o=friendlyai]'); b&&b.click()}")
                try: await A.wait_for_function("()=>document.body.classList.contains('inmatch')", timeout=20000); break
                except Exception: await A.screenshot(path=f"{SHOTS}/lobby-wait.png")
            await A.wait_for_function("()=>document.body.classList.contains('inmatch') && window.__fm.am && window.__fm.am.tick>50", timeout=120000)
            await A.wait_for_function("()=>window.__st3d && window.__st3d.on", timeout=60000)
            for n in range(1, 6):
                await A.evaluate(f"()=>Stadium.setLook(Object.assign({{}}, Stadium.look, {{stad:{n}, bld:{'true' if n == 3 else 'false'}}}))")
                await A.wait_for_function(f"()=>window.__st3d && window.__st3d.on && window.__st3kit && window.__st3kit.level==={n}", timeout=60000); await A.wait_for_timeout(1200)
                k = await A.evaluate("()=>[window.__st3kit, window.__st3d.crowd]")
                ok(f"match view shows level {n} from the kit, crowd on its seat rows" + (" with the construction look" if n == 3 else ""), k[0]["rows"] > 10 and k[1] > 500 and k[0]["building"] == (n == 3), str(k))
                await A.screenshot(path=f"{SHOTS}/match-level-{n}.png")
            errs2 = [e for e in errs if "track is not a function" not in e]; ok("no page errors", not errs2, "; ".join(errs2[:3]))
            await b.close()
    finally: srv.kill()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
