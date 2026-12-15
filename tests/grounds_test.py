# Club > Facilities: the club's grounds. A 3D campus from the Blender kit (art/3d/campus), glass labels with the real levels,
# the facility list and side panel, upgrades paid from the bank or by a board loan repaid daily (replayed `econ` / `academy` events,
# forged events ignored), preview of the next level, day/night, labels, zoom presets, the boardroom door, determinism, no page errors.
# Clock starts 16 Dec 13:00 UTC (after GROUNDS_T). Screenshots: /tmp/grounds/
import asyncio, subprocess, time, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,16,13,0); window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();"
SHOTS = os.environ.get("SHOTS", "/tmp/grounds")
def vendor():    # three.js r128 + GLTFLoader (the Model3D viewer and Grounds3D), as in asset3d_test
    V = os.environ.get("THREE_DIR", os.path.join(HERE, ".vendor", "three-0.128.0")); core = os.path.join(V, "node_modules/three/build/three.min.js")
    if not os.path.exists(core): subprocess.run(["npm", "install", "--prefix", V, "--silent", "three@0.128.0"], check=True)
    return core, os.path.join(V, "node_modules/three/examples/js/loaders/GLTFLoader.js")
from playwright.async_api import async_playwright
import _settle
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
DAY = 864e5
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "8989"; os.makedirs(SHOTS, exist_ok=True); core, loader = vendor()
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]); ctx = await b.new_context(viewport={"width": 1440, "height": 1000}); errs = []
            async def old(route): await route.fulfill(path=loader if "GLTFLoader" in route.request.url else core, content_type="application/javascript")
            await ctx.route("**/three.min.js", old); await ctx.route("**/GLTFLoader.js", old)
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(120000)
            await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            await A.wait_for_function("()=>window.__online._world().clubs.some(x=>x.name==='Atlético Ribeira')", timeout=30000); await A.wait_for_timeout(500)
            E = "const O=window.__online,E=O.econ(Date.now()),c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira'),G=E.grounds(c);"
            g0, cash0 = await A.evaluate(f"()=>{{{E} return [G, E.cash[c]]}}")
            ok("a new club starts with every facility at its first level", g0["lv"] == {"training": 0, "coaching": 0, "medical": 0, "scouting": 0, "youth": 1} and not any(g0["q"].values()), str(g0["lv"]))
            # forged and invalid events: nothing changes
            bad = ["{act:'build', fac:'__proto__'}", "{act:'build', fac:'stadium'}", "{act:'build', fac:'coaching', uid:'intruder-1'}", "{act:'build', fac:'toString', fund:'loan'}", "{act:'build', fac:'coaching', fund:'loan', uid:'intruder-2'}"]
            r = []
            for ev in bad:
                r.append(await A.evaluate(f"async()=>{{{E} await O._emit('econ',{ev}); const E2=O.econ(Date.now()+1000), G2=E2.grounds(c); return [E2.cash[c], Object.values(G2.q).filter(Boolean).length, G2.loans.length, Number.isFinite(E2.cash[c])]}}"))
            r.append(await A.evaluate(f"async()=>{{{E} await O._emit('academy',{{act:'upgrade', fund:'loan', uid:'intruder-3'}}); const E2=O.econ(Date.now()+1000), G2=E2.grounds(c); return [E2.cash[c], Object.values(G2.q).filter(Boolean).length, G2.loans.length, true]}}"))
            ok("forged uids, unknown and prototype facility names change nothing (bank, builds, loans)", all(x == [cash0, 0, 0, True] for x in r), str(r))
            # pay from the bank
            r = await A.evaluate(f"async()=>{{{E} await O._emit('econ',{{act:'build', fac:'coaching'}}); const E2=O.econ(Date.now()+2000), G2=E2.grounds(c); return [E2.cash[c], G2.q.coaching, E2.ledger.filter(x=>x.club===c&&x.kind==='build').map(x=>x.why)]}}")
            ok("Coaching staff level 1 paid from the bank: the bank pays 180k and the build takes 2 days", r[0] == cash0 - 180000 and r[1] and r[1]["lvl"] == 1 and r[1]["fund"] == "bank" and abs(r[1]["ready"] - r[1]["at"] - 2 * DAY) < 1 and any("Coaching staff level 1" in w for w in r[2]), str(r[:2]))
            cash1 = r[0]
            r = await A.evaluate(f"async()=>{{{E} await O._emit('econ',{{act:'build', fac:'coaching'}}); const E2=O.econ(Date.now()+3000); return [E2.cash[c], E2.grounds(c).q.coaching.lvl]}}")
            ok("one build at a time per facility", r == [cash1, 1], str(r))
            # board loans
            r = await A.evaluate(f"async()=>{{{E} await O._emit('econ',{{act:'build', fac:'medical', fund:'loan'}}); const E2=O.econ(Date.now()+4000), G2=E2.grounds(c); return [E2.cash[c], G2.q.medical, G2.loans, E2.ledger.filter(x=>x.club===c&&x.kind==='loan').map(x=>[x.amt,x.why])]}}")
            L = r[2][0] if r[2] else {}
            ok("Medical centre level 1 on a board loan: the board lends the cost, the bank is unchanged, 20 daily repayments of cost x 1.12", r[0] == cash1 and r[1] and r[1]["fund"] == "loan" and L.get("amt") == 150000 and L.get("daily") == 9000 and L.get("left") == 180000 and r[3] == [[150000, "Board loan · Medical centre level 1"]], str(r[2:]))
            r = await A.evaluate(f"async()=>{{{E} await O._emit('academy',{{act:'upgrade', fund:'loan'}}); const E2=O.econ(Date.now()+5000), G2=E2.grounds(c); return [E2.cash[c], G2.q.youth, G2.loans.length, G2.canLoan]}}")
            ok("Youth academy level 2 on a board loan (the FMMk academy upgrade, same 300k cost)", r[0] == cash1 and r[1] and r[1]["lvl"] == 2 and r[2] == 2 and r[3] is False, str(r))
            r = await A.evaluate(f"async()=>{{{E} await O._emit('econ',{{act:'build', fac:'scouting', fund:'loan'}}); const E2=O.econ(Date.now()+6000), G2=E2.grounds(c); return [E2.cash[c], G2.q.scouting, G2.loans.length]}}")
            ok("a third loan is refused while two are running", r == [cash1, None, 2], str(r))
            # time passes: builds open, loans repay every day
            t0 = await A.evaluate("()=>window.__online.state.t0")
            await A.evaluate("()=>{window.__adv=2*864e5+3600e3}")
            r = await A.evaluate(f"()=>{{{E} return [G.lv, G.loans.map(x=>x.left), E.ledger.filter(x=>x.club===c&&/repayment/.test(x.why)).map(x=>[x.t,x.amt]), E.ledger.filter(x=>x.club===c&&/opens/.test(x.why)).map(x=>x.why)]}}")
            days = len(set(x[0] for x in r[2]))
            ok("the loans repay daily: 9k (medical) and 17k (academy) a day, booked in the ledger", days >= 2 and r[1] == [180000 - 9000 * days, 340000 - 17000 * days] and all(a in (-9000, -17000) for _, a in r[2]), str(r[1:3]))
            ok("after their build days the coaching staff, medical centre and academy have opened", r[0]["coaching"] == 1 and r[0]["medical"] == 1 and r[0]["youth"] == 2, str(r[0]) + str(r[3]))
            r = await A.evaluate(f"()=>{{{E} return [G.fx, G.upkeep, G.repay]}}")
            ok("effects come from econ: recovery 6.5%/h, lay-offs -6%, growth +0.006, academy intake +0.6; upkeep 10k and 26k repayments a day", r[0]["recov"] == 6.5 and r[0]["injCut"] == 6 and abs(r[0]["grow"] - 0.006) < 1e-9 and r[0]["acadQ"] == 0.6 and r[1] == 10000 and r[2] == 26000, str(r))
            # the screen
            for _ in range(4):   # Club, then its Facilities tab (retry: the nav can be busy on a loaded machine)
                await A.click("[data-o=club] >> visible=true"); await A.wait_for_timeout(1200)
                if await A.locator("[data-o=grounds] >> visible=true").count(): break
                await A.screenshot(path=f"{SHOTS}/club-wait.png")
            await A.click("[data-o=grounds] >> visible=true")
            await A.wait_for_function("()=>{const e=document.querySelector('.gr3d'); return e && /ready|fallback/.test(e.dataset.state||'')}", timeout=90000)
            await A.wait_for_function("()=>{const e=document.querySelector('.gr3d'); return e && e.dataset.shown && e.dataset.shown.split(',').length===5 && e.dataset.crest==='1'}", timeout=90000); await A.wait_for_timeout(1500)
            st = await A.evaluate("()=>{const e=document.querySelector('.gr3d'); return [e.dataset.state, e.dataset.shown, [...document.querySelectorAll('.grlab')].map(x=>x.textContent.trim().replace(/\\s+/g,' '))]}")
            lv = (await A.evaluate(f"()=>{{{E} return G.lv}}"))
            want = [f"Training centre {lv['training']}", f"Coaching staff {lv['coaching']}", f"Medical centre {lv['medical']}", f"Scouting network {lv['scouting']}", f"Youth academy {lv['youth']}"]
            ok("the grounds view mounts in 3D with all five facilities at their levels", st[0] == "ready" and st[1] == f"training-0,coaching-1,medical-1,scouting-0,youth-2", str(st[:2]))
            ok("the floating labels show the real levels", st[2] == want, str(st[2]))
            vis = await A.evaluate("()=>{const r=document.querySelector('.gr3d').getBoundingClientRect(); return [...document.querySelectorAll('.grlab')].map(b=>{const q=b.getBoundingClientRect(); return q.left>=r.left-2&&q.right<=r.right+2&&q.top>=r.top-2&&q.bottom<=r.bottom+2})}")
            ok("every label sits inside the map", all(vis), str(vis))
            rows = await A.evaluate("()=>[...document.querySelectorAll('.grrow')].map(x=>[x.querySelector('b').textContent, x.querySelector('.grn').textContent, x.querySelectorAll('.grpips i.on').length])")
            ok("the facility list shows n/5 with matching pips", [r_[1] for r_ in rows] == [f"{lv[k]}/5" for k in ("training", "coaching", "medical", "scouting", "youth")] and all(int(r_[1][0]) == r_[2] for r_ in rows), str(rows))
            await A.screenshot(path=f"{SHOTS}/grounds-day.png")
            await (await A.query_selector(".grmap")).screenshot(path=f"{SHOTS}/map-day.png")
            # side panel: real numbers
            await A.click(".grrow[data-k=medical]"); await A.wait_for_timeout(600)
            side = await A.evaluate("()=>document.querySelector('.grside').innerText")
            ok("side panel: medical effects, this season, the next level's cost and build time, what is added", "6.5% an hour" in side and "−6%" in side and "Injuries" in side and "300" in side and "3 days" in side and "second floor" in side.lower() and "Board loan" in side, side[:400].replace("\n", " | "))
            # preview the next level
            await A.click("[data-o=grprev]")
            try: await A.wait_for_function("()=>{const e=document.querySelector('.gr3d'); return e && (e.dataset.shown||'').includes('medical-2')}", timeout=60000)
            except Exception: await A.screenshot(path=f"{SHOTS}/debug.png"); print("DEBUG", await A.evaluate("()=>[document.querySelector('.front')?.dataset.scr, document.title, location.hash]"), await A.evaluate("()=>{const e=document.querySelectorAll('.gr3d'); return [e.length, [...e].map(x=>JSON.stringify(x.dataset)), !!(e[0]&&e[0].__g3d), document.querySelector('[data-o=grprev]')?.outerHTML]}"), errs); raise
            await A.wait_for_timeout(1200)
            r = await A.evaluate("()=>[document.querySelector('.gr3d').dataset.shown, document.querySelector('.grlab.pv')?.textContent, document.querySelector('[data-o=grprev]').textContent]")
            ok("Preview next level shows medical level 2 in the 3D view, with a preview label", "medical-2" in r[0] and r[1] and "2" in r[1] and "Back to level 1" in r[2], str(r))
            await A.click("[data-o=grzoom][data-m=closer]"); await A.wait_for_timeout(2200)
            await A.screenshot(path=f"{SHOTS}/preview-medical-2.png")
            await A.click("[data-o=grprev]"); await A.wait_for_function("()=>(document.querySelector('.gr3d').dataset.shown||'').includes('medical-1')", timeout=30000)
            ok("leaving the preview returns to the built level", True)
            # zoom presets, night, labels
            for m in ("further", "all", "closer"):
                await A.click(f"[data-o=grzoom][data-m={m}]"); await A.wait_for_timeout(900)
                ok(f"zoom preset {m}", await A.evaluate(f"()=>document.querySelector('.gr3d').dataset.zoom==='{m}'"))
            await A.screenshot(path=f"{SHOTS}/closer.png")
            await A.click("[data-o=grzoom][data-m=all]"); await A.click("[data-o=grnight]"); await A.wait_for_timeout(1800)
            ok("night toggle lights the campus", await A.evaluate("()=>document.querySelector('.gr3d').dataset.night==='1' && document.querySelector('.gr3d').classList.contains('night')"))
            await (await A.query_selector(".grmap")).screenshot(path=f"{SHOTS}/map-night.png")
            await A.click("[data-o=grnight]"); await A.click("[data-o=grlabels]"); await A.wait_for_timeout(500)
            ok("labels toggle hides the labels", await A.evaluate("()=>document.querySelector('.grlabs').classList.contains('off') && getComputedStyle(document.querySelector('.grlabs')).opacity==='0'"))
            await A.click("[data-o=grlabels]")
            # drag orbits slightly
            bx = await (await A.query_selector(".gr3d")).bounding_box(); cx, cy = bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] / 2
            l0 = await A.evaluate("()=>document.querySelector('.grlab').style.transform")
            await A.mouse.move(cx, cy); await A.mouse.down(); await A.mouse.move(cx - 160, cy + 40, steps=8); await A.mouse.up(); await A.wait_for_timeout(500)
            ok("dragging orbits the camera (labels follow)", l0 != await A.evaluate("()=>document.querySelector('.grlab').style.transform"))
            # showcase for review: the campus fully built (level 5 everywhere), day and night; then back to the club's levels
            await A.evaluate("()=>Grounds3D.set(document.querySelector('.gr3d'), {lv:{training:5,coaching:5,medical:5,scouting:5,youth:5}, preview:null})")
            await A.wait_for_function("()=>document.querySelector('.gr3d').dataset.shown==='training-5,coaching-5,medical-5,scouting-5,youth-5'", timeout=60000); await A.wait_for_timeout(1500)
            await (await A.query_selector(".grmap")).screenshot(path=f"{SHOTS}/showcase-level5-day.png")
            await A.evaluate("()=>Grounds3D.set(document.querySelector('.gr3d'), {night:true})"); await A.wait_for_timeout(1500)
            await (await A.query_selector(".grmap")).screenshot(path=f"{SHOTS}/showcase-level5-night.png")
            ok("every level-5 piece loads (contact sheet)", True)
            await A.click("[data-o=grnight]"); await A.wait_for_timeout(300); await A.click("[data-o=grnight]"); await A.wait_for_timeout(800)   # a redraw from econ: the club's own levels again
            # pay from the bank in the panel
            await A.click(".grrow[data-k=scouting]"); await A.wait_for_timeout(500)
            c0 = await A.evaluate(f"()=>{{{E} return E.cash[c]}}")
            loanDis = await A.evaluate("()=>document.querySelector('[data-o=grbuy][data-fund=loan]').disabled")
            await A.click("[data-o=grbuy][data-fund=bank]"); await A.wait_for_timeout(1500)
            r = await A.evaluate(f"()=>{{{E} return [E.cash[c], G.q.scouting && G.q.scouting.lvl, document.querySelector('.grrow[data-k=scouting] small').textContent]}}")
            ok("Pay from the bank in the panel: the scouting network starts, the bank pays 120k; the loan button is off with two loans running", r[0] == c0 - 120000 and r[1] == 1 and "Building level 1" in r[2] and loanDis, str(r) + str(loanDis))
            await A.screenshot(path=f"{SHOTS}/after-buy.png")
            # determinism: a second browser replays the same log to the same grounds and bank
            snap = await A.evaluate(f"()=>{{const O=window.__online,t=Date.now()+60000,X=O.econ(t),c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira'); return JSON.stringify([X.grounds(c).lv, X.grounds(c).q, X.grounds(c).loans, X.cash[c]])}}")
            B = await ctx.new_page(); B.on("pageerror", lambda e: errs.append(str(e))); await B.goto(f"http://localhost:{port}/index.html"); await B.wait_for_timeout(3000)
            adv = await A.evaluate("()=>window.__adv"); await B.evaluate(f"()=>{{window.__adv={adv}}}")
            try:
                await B.click("[data-o=open] >> visible=true", timeout=8000); await B.fill("#oname", "Tiago"); await B.click("[data-o=play] >> visible=true"); await B.wait_for_timeout(2500)
            except Exception: pass
            tA = await A.evaluate("()=>Date.now()+60000")
            snapB = await B.evaluate(f"()=>{{try{{const O=window.__online,X=O.econ({tA}),c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira'); return JSON.stringify([X.grounds(c).lv, X.grounds(c).q, X.grounds(c).loans, X.cash[c]])}}catch(e){{return String(e)}}}}")
            snapA = await A.evaluate(f"()=>{{const O=window.__online,X=O.econ({tA}),c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira'); return JSON.stringify([X.grounds(c).lv, X.grounds(c).q, X.grounds(c).loans, X.cash[c]])}}")
            ok("deterministic: a second browser replays the same grounds, loans and bank", snapA == snapB, snapB[:160])
            await B.close()
            # the boardroom door: site plans on the table open the grounds
            await A.click(".fmtop [data-o=office]"); await A.mouse.move(800, 450); await A.wait_for_timeout(400)
            await A.mouse.move(760, 970); await A.wait_for_timeout(400); await A.click(".ofcdoors button[data-k=boardroom]"); await A.mouse.move(800, 450); await A.wait_for_timeout(2600)
            await A.click(".ofcspot[data-o=grounds]", force=True)
            await A.wait_for_function("()=>{const e=document.querySelector('.grnd .gr3d'); return e && e.dataset.state==='ready'}", timeout=60000)
            ok("the boardroom's site plans open Club > Facilities", True)
            errs2 = [e for e in errs if "track is not a function" not in e]; ok("no page errors", not errs2, "; ".join(errs2[:3]))
            await b.close()
    finally: srv.kill()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
