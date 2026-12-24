# The club's grounds. Club > Facilities: the training complex in 3D (js/grounds*.js), signposts with the real levels, the docked board with now/next numbers,
# upgrades paid from the bank or by a board loan repaid daily (replayed `econ` / `academy` events, forged events ignored), preview of any level, time of day, rain,
# zoom, labels, the building site while the real timer runs, budgets for triangles and draw calls, and everything freed on leaving.
# Club > Stadium: seat pattern, colours, lettering, net, mowing, prices and expansion on your own ground, a seat of your own, the picture without WebGL.
# Clock starts 16 Dec 13:00 UTC (after GROUNDS_T). Screenshots: /tmp/grounds/
import asyncio, subprocess, time, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,16,13,0); window.__stRand=()=>0; window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();"
SHOTS = os.environ.get("SHOTS", "/tmp/grounds")
from playwright.async_api import async_playwright
import _settle
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
DAY = 864e5
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "8989"; os.makedirs(SHOTS, exist_ok=True)
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]); ctx = await b.new_context(viewport={"width": 1440, "height": 1000}); errs = []
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT); await ctx.add_init_script("localStorage.setItem('fm-st3q','low')")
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
            # ---- the training complex
            GO = "([o,d])=>{const t=document.createElement('button');t.dataset.o=o;Object.assign(t.dataset,d||{});t.hidden=true;document.getElementById('front').prepend(t);t.click();t.remove()}"
            async def go(o, **d): await A.evaluate(GO, [o, d])
            async def ready(): await A.wait_for_function("()=>{const e=document.querySelector('.gwview'); return e && /ready|fallback/.test(e.dataset.state||'')}", timeout=110000); await A.wait_for_timeout(900)
            DS = "()=>({...document.querySelector('.gwview').dataset})"
            await A.evaluate("()=>document.querySelectorAll('.gp-cm,.gp-cm-ring,#fmlonb,#fmlring').forEach(e=>e.remove())")
            await go("grounds"); await ready(); d = await A.evaluate(DS); lv = await A.evaluate(f"()=>{{{E} return G.lv}}")
            ok("the complex opens in 3D with all five facilities at their levels", d["state"] == "ready" and d["shown"] == "training-0,coaching-1,medical-1,scouting-0,youth-2", str(d))
            SG = "()=>[...document.querySelectorAll('.gwsign')].map(b=>{const r=b.getBoundingClientRect(); return [b.dataset.k, b.querySelectorAll('.gwpips i.on').length, r.left, r.top, r.right, r.bottom, getComputedStyle(b).visibility]})"
            await A.wait_for_function("()=>[...document.querySelectorAll('.gwsign')].filter(b=>getComputedStyle(b).visibility==='visible'&&b.style.transform).length>=5", timeout=60000)
            sg = await A.evaluate(SG); by = {x[0]: x for x in sg}
            ok("a signpost for every facility and the stadium, with the real level", all(by[k][1] == lv[k] for k in lv) and "stadium" in by, str([(x[0], x[1]) for x in sg]))
            vis = [x for x in sg if x[6] == "visible"]; ov = [(a[0], b[0]) for i, a in enumerate(vis) for b in vis[i + 1:] if a[2] < b[4] and b[2] < a[4] and a[3] < b[5] and b[3] < a[5]]
            ok("signposts never overlap and stay on the screen", len(vis) >= 5 and not ov and all(x[2] >= 0 and x[4] <= 1440 and x[3] >= 0 and x[5] <= 1000 for x in vis), str(ov) + str(len(vis)))
            ok("the place fills the screen, edge to edge, and the page does not scroll", await A.evaluate("()=>{const r=document.querySelector('.gwview').getBoundingClientRect(); return r.left<=0&&r.top<=0&&r.width>=innerWidth&&r.height>=innerHeight&&getComputedStyle(document.getElementById('front')).overflowY==='hidden'}"))
            ok("inside the budget: at most 600k triangles and 120 draw calls", 5000 < int(d["tris"]) <= 600000 and int(d["calls"]) <= 120, d["tris"] + " / " + d["calls"])
            await A.screenshot(path=f"{SHOTS}/complex.png")
            await A.click(".gwsign[data-k=medical]"); await A.wait_for_timeout(1500); side = await A.evaluate("()=>document.querySelector('.gwpan').innerText")
            ok("the board: what it does, now and next, price, build time, what is built, both ways to pay", all(x in side for x in ("6.5% an hour", "8.0% an hour", "\u22126%", "\u221212%", "300k", "3 days", "second floor", "Board loan", "Level 1 of 5")), side[:500].replace("\n", " | "))
            ok("exactly one build button", await A.locator(".gwpan .gwgo").count() == 1)
            await A.click(".gwpan [data-o=grlv][data-lvl='4']"); await A.wait_for_function("()=>(document.querySelector('.gwview').dataset.shown||'').includes('medical-4')", timeout=60000)
            ok("looking at level 4 puts it on the ground and says so on the signpost", "Preview of level 4" in await A.evaluate("()=>document.querySelector('.gwsign[data-k=medical]').textContent")); await A.wait_for_timeout(800); await A.screenshot(path=f"{SHOTS}/preview.png")
            await A.click(".gwpan [data-o=grlv][data-lvl='1']"); await A.wait_for_function("()=>(document.querySelector('.gwview').dataset.shown||'').includes('medical-1')", timeout=60000); ok("back to the built level", True)
            cv = await A.evaluate("()=>{const c=document.querySelector('.gwview canvas'); c.__same=1; return true}")
            for o, sel, key, want in (("grnight", "[data-o=grnight]", "time", "night"), ("grtime", "[data-t=dusk]", "time", "dusk"), ("grrain", "[data-o=grrain]", "rain", "1"), ("grzoom", "[data-m=closer]", "zoom", "closer"), ("grzoom", "[data-m=all]", "zoom", "all")):
                await A.click(".gwbar " + sel); await A.wait_for_timeout(700); d = await A.evaluate(DS); ok(f"{o} {want}", d.get(key) == want, str(d.get(key)))
            await A.click(".gwbar [data-o=grrain]"); await A.click(".gwbar [data-t=day]"); await A.click(".gwbar [data-o=grlabels]"); await A.wait_for_timeout(500)
            ok("signposts can be put away", await A.evaluate("()=>getComputedStyle(document.querySelector('.gwsigns')).visibility==='hidden'")); await A.click(".gwbar [data-o=grlabels]"); await A.wait_for_timeout(400)
            ok("one live view through every redraw", await A.evaluate("()=>document.querySelector('.gwview canvas').__same===1 && document.querySelectorAll('.gwview canvas').length===1"))
            P = "()=>document.querySelector('.gwsign[data-k=training]').style.transform"; t0_ = await A.evaluate(P); await A.mouse.move(500, 560); await A.mouse.down(); await A.mouse.move(330, 590, steps=6); await A.mouse.up(); await A.wait_for_timeout(1200)
            ok("dragging turns the camera, signposts follow", t0_ != await A.evaluate(P))
            # click a building: the camera goes there
            await A.keyboard.press("Escape"); await A.wait_for_timeout(1500); ok("Escape closes the board", await A.locator(".gwpan").count() == 0)
            await A.click(".gwbar [data-m=all]"); await A.wait_for_timeout(1200)
            xy = await A.evaluate("()=>{const H=GroundsUI.live().H,b=H.bounds.coaching,p=H.world.toScreen((b.min.x+b.max.x)/2,3,(b.min.z+b.max.z)/2),r=document.querySelector('.gwview').getBoundingClientRect(); return [p[0]+r.left,p[1]+r.top]}"); await A.mouse.click(*xy); await A.wait_for_timeout(1500)
            ok("clicking the coaching building on the ground opens it", await A.evaluate("()=>(document.querySelector('.gwpan h2')||{}).textContent") == "Coaching staff")
            # pay
            await A.click(".gwsign[data-k=scouting]") if await A.evaluate("()=>getComputedStyle(document.querySelector('.gwsign[data-k=scouting]')).visibility==='visible'") else await go("grsel", k="scouting"); await A.wait_for_timeout(900)
            c0 = await A.evaluate(f"()=>{{{E} return E.cash[c]}}"); loanDis = await A.evaluate("()=>document.querySelector('[data-gf=loan]').disabled"); await A.click("[data-o=grbuy]"); await A.wait_for_timeout(2500)
            r = await A.evaluate(f"()=>{{{E} return [E.cash[c], G.q.scouting && G.q.scouting.lvl, document.querySelector('.gwpan').innerText, document.querySelector('.gwview').dataset.build]}}")
            ok("one press starts the scouting network: the bank pays 120k, the board shows the timer, the loan is refused with two running", r[0] == c0 - 120000 and r[1] == 1 and "Level 1 is going up" in r[2] and loanDis, str(r)[:300])
            ok("the building site stands on the ground (scaffolding, crane) from the real timer", r[3] == "scouting", r[3]); await A.wait_for_timeout(900); await A.screenshot(path=f"{SHOTS}/site.png")
            # ---- the stadium page
            await go("fpstad"); await ready(); d = await A.evaluate(DS); ok("the stadium page shows your ground at its level", d["state"] == "ready" and d["shown"] == "level-1", str(d)); await A.screenshot(path=f"{SHOTS}/stadium.png")
            gated = await A.evaluate("()=>document.querySelector('[data-o=fplook]').disabled")   # looks and prices open later in December: move the clock
            if gated: await A.evaluate("()=>{window.__adv+=6*864e5}"); await go("fpstad"); await A.wait_for_timeout(1200)
            px = "()=>{const u=GroundsUI.live().H.G.userData,g=u.canvas.getContext('2d'),d=g.getImageData(0,0,1024,64).data,s=new Set(); for(let i=0;i<d.length;i+=4) s.add(d[i]+','+d[i+1]+','+d[i+2]); return s.size}"
            n1 = await A.evaluate(px); await A.click("[data-o=fplook][data-v=checks]"); await A.wait_for_timeout(1500); n2 = await A.evaluate(px); lk = await A.evaluate(f"()=>{{{E} return E.par.look(c)}}")
            ok("a new seat pattern is saved and painted on the seats at once", n1 == 1 and n2 >= 2 and lk["seat"] == "checks", str([n1, n2, lk]))
            await A.fill("#fptext", "RIBEIRA"); await A.click("[data-o=fplook][data-k=text]"); await A.wait_for_timeout(1200); lk = await A.evaluate(f"()=>{{{E} return E.par.look(c)}}"); ok("stand lettering is saved", lk["text"] == "RIBEIRA", str(lk))
            await A.click("[data-o=fptab][data-k=net]"); await A.wait_for_timeout(900); await A.click("[data-o=fplook][data-v=hex]"); await A.wait_for_timeout(1500); ok("the net tab goes to the goal and the net changes", await A.evaluate("()=>document.querySelector('.gwview').dataset.view") == "goal" and (await A.evaluate(f"()=>{{{E} return E.par.look(c).net}}")) == "hex")
            await A.click("[data-o=fptab][data-k=tix]"); await A.wait_for_timeout(900); a0 = await A.evaluate("()=>document.getElementById('fpfc').textContent"); await A.evaluate("()=>{const e=document.getElementById('fpm'); e.value=1.6; e.dispatchEvent(new Event('input',{bubbles:true}))}"); await A.wait_for_timeout(300)
            ok("ticket prices forecast the crowd and the gate as you move them", a0 != await A.evaluate("()=>document.getElementById('fpfc').textContent"))
            await A.click("[data-o=fptab][data-k=expand]"); await A.wait_for_timeout(900); tx = await A.evaluate("()=>document.querySelector('.gwpan').innerText"); ok("expansion: seats before and after, price and build time", all(x in tx for x in ("4,000", "12,000", "400k", "2 days")), tx[:300].replace("\n", " | "))
            await A.click("[data-gv=next]"); await A.wait_for_function("()=>document.querySelector('.gwview').dataset.shown==='level-2'", timeout=60000); ok("the next level can be seen on the ground", True); await A.wait_for_timeout(700); await A.screenshot(path=f"{SHOTS}/next-level.png"); await A.click("[data-gv=now]")
            await A.click(".gwviews [data-gv=seat]"); await A.wait_for_timeout(1200); st = await A.evaluate("()=>[document.querySelector('.gwview').dataset.view, document.querySelector('.gwseat').textContent, document.querySelector('.gwseat').hidden]"); ok("take a seat: your row and seat number", st[0] == "seat" and "ow" in st[1] and "seat" in st[1] and not st[2], str(st)); await A.screenshot(path=f"{SHOTS}/seat.png")
            await go("club"); await A.wait_for_timeout(2500); ok("leaving frees the 3D", await A.evaluate("()=>!GroundsUI.live() && !document.querySelector('.gwview') && !document.documentElement.classList.contains('gw-on')"))
            # without WebGL: a picture of the same place, the same signposts and board
            await A.evaluate("()=>GroundsUI.noGL(true)"); await go("grounds"); await A.wait_for_timeout(2500)
            f = await A.evaluate("()=>{const v=document.querySelector('.gwview'),i=document.querySelector('.gwstill'); return [v.dataset.state, !!i&&i.complete&&i.naturalWidth, [...document.querySelectorAll('.gwsign')].filter(b=>getComputedStyle(b).visibility==='visible'&&b.style.transform).length]}"); ok("without WebGL: a still picture 1920 wide with the signposts on it", f[0] == "fallback" and f[1] == 1920 and f[2] >= 5, str(f)); await A.screenshot(path=f"{SHOTS}/still.png"); await A.evaluate("()=>GroundsUI.noGL(false)")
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
            await ready()
            ok("the boardroom's site plans open Club > Facilities", True)
            errs2 = [e for e in errs if "track is not a function" not in e]; ok("no page errors", not errs2, "; ".join(errs2[:3]))
            await b.close()
    finally: srv.kill()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
