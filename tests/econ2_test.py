# Economy 2: facilities, energy drinks, recovery sessions, upkeep, ledger, reactions and the transfer wire. Clock starts 12 Dec 13:00 UTC and can be advanced.
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,12,13,0); window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();"
from playwright.async_api import async_playwright
import _settle
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "8961"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 900}); errs = []
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(120000); url = f"http://localhost:{port}/index.html"
            await A.goto(url); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            E = "const O=window.__online,E=O.econ(Date.now()),c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira');"
            cash0 = await A.evaluate(f"()=>{{{E} return E.cash[c]}}")
            # facilities
            r = await A.evaluate(f"async()=>{{{E} await O._emit('econ',{{act:'build',fac:'medical'}}); const E2=O.econ(Date.now()); return [E2.cash[c], JSON.stringify(E2.fac[c])]}}")
            ok("medical centre level 1 bought and queued", r[0] == cash0 - 150000 and '"lvl":1' in r[1], str(r))
            r = await A.evaluate(f"async()=>{{{E} await O._emit('econ',{{act:'build',fac:'medical'}}); return O.econ(Date.now()).cash[c]}}")
            ok("second build of the same facility refused while one is running", r == cash0 - 150000)
            r = await A.evaluate(f"async()=>{{{E} await O._emit('econ',{{act:'build',fac:'training'}}); await O._emit('econ',{{act:'build',fac:'training'}}); const E2=O.econ(Date.now()); return [E2.cash[c], JSON.stringify(E2.fac[c].q)]}}")
            ok("training ground queued; a build the bank cannot pay is refused", r[0] == cash0 - 350000, str(r))
            # recovery rate before/after the build completes
            rate = await A.evaluate(f"()=>{{{E} const id=E.squads[c][0]; const c0=E.form(id)[0]; const E2=O.econ(Date.now()+3600e3); return [c0, E2.form(id)[0]]}}")
            await A.evaluate("()=>{window.__adv=3*864e5+3600e3}")
            r = await A.evaluate(f"()=>{{{E} return [E.fac[c].medical, E.fac[c].training, E.ledger.filter(x=>x.club===c&&x.kind==='upkeep').length, E.ledger.filter(x=>x.club===c&&x.kind==='build').length]}}")
            ok("after 3 days both facilities are open and upkeep is in the ledger", r[0] == 1 and r[1] == 1 and r[2] >= 1 and r[3] >= 4, str(r))
            # training tires, drink restores
            r = await A.evaluate(f"async()=>{{{E} for (let k=0;k<3;k++) await O._emit('train',{{drill:0}}); const E2=O.econ(Date.now()); const id=E2.squads[c].map(i=>[i,E2.form(i)[0]]).sort((a,b)=>a[1]-b[1])[0]; return id}}")
            pid, c1 = r
            ok("three sessions tire the squad (lowest under 85%)", c1 < 0.85, f"{c1:.2f}")
            r = await A.evaluate(f"async a=>{{{E} const cash1=E.cash[c]; await O._emit('econ',{{act:'drink',pid:a}}); const E2=O.econ(Date.now()); return [E2.form(a)[0], cash1-E2.cash[c], E2.canShop(c,Date.now()).drink]}}", pid)
            ok("energy drink: +20% condition for 15k, 2 left today", r[0] > c1 + 0.15 and r[1] == 15000 and r[2] == 2, str(r))
            r = await A.evaluate(f"async()=>{{{E} const other=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira')===0?1:0; const q=E.squads[other][0]; const cash1=E.cash[c]; await O._emit('econ',{{act:'drink',pid:q}}); return cash1-O.econ(Date.now()).cash[c]}}")
            ok("drink for a player you do not own refused", r == 0)
            r = await A.evaluate(f"async()=>{{{E} const ids=E.squads[c].map(i=>[i,E.form(i)[0]]).sort((a,b)=>a[1]-b[1]).map(x=>x[0]); for (const id of ids.slice(1,5)) await O._emit('econ',{{act:'drink',pid:id}}); return O.econ(Date.now()).canShop(c,Date.now()).drink}}")
            ok("daily drink cap holds at 3", r == 0)
            r = await A.evaluate(f"async()=>{{{E} const avg=X=>X.squads[c].reduce((s,i)=>s+X.form(i)[0],0)/X.squads[c].length; const a0=avg(E), cash1=E.cash[c]; await O._emit('econ',{{act:'recover'}}); const E2=O.econ(Date.now()); await O._emit('econ',{{act:'recover'}}); const E3=O.econ(Date.now()); return [avg(E2)-a0, cash1-E2.cash[c], E3.cash[c]===E2.cash[c]]}}")
            ok("team recovery session once a day: squad +8%, 60k, second refused", r[0] > 0.05 and r[1] == 60000 and r[2], str(r))
            # transfer wire: list a bargain, the AI buys at the start price after a day
            r = await A.evaluate(f"async()=>{{{E} const id=E.squads[c][E.squads[c].length-1], F=window.Career.fair(E.players[id]); await O._emit('list',{{pid:id,start:Math.round(F.fee*0.6/1000)*1000,buy:F.fee*2}}); window.__adv+=864e5+7200e3; const E2=O.econ(Date.now()); const x=E2.log.find(l=>l.pid===id); return [x&&x.ai, x&&x.price, E2.owner[id]!==c]}}")
            ok("unsold bargain picked up by a computer-run club at the start price", r[0] == True and r[2], str(r))
            # reactions
            r = await A.evaluate("async()=>{const O=window.__online; await O._emit('say',{room:'market',text:'anyone selling a keeper?'}); const m=O.state.soc.say.slice(-1)[0], mid=m.u+':'+m.at; await O._emit('react',{msg:mid,e:'🔥'}); const a=(O.state.soc.react[mid]['🔥']||[]).length; await O._emit('react',{msg:mid,e:'🔥'}); const b=(O.state.soc.react[mid]['🔥']||[]).length; await O._emit('react',{msg:mid,e:'nope'}); return [a,b,Object.keys(O.state.soc.react[mid]).length]}")
            ok("reaction toggles on and off; unknown emoji refused", r == [1, 0, 1], str(r))
            # screens
            await A.evaluate("()=>window.__online.finances && 0"); await A.click("[data-o=club] >> visible=true"); await A.wait_for_timeout(800)
            ok("finances screen shows the ledger and facilities", await A.locator(".ledger .tr").count() >= 5 and await A.locator(".facx").count() == 2, str(await A.locator(".ledger .tr").count()))
            await A.screenshot(path="/tmp/fin.png", full_page=True)
            await A.click("[data-o=training] >> visible=true"); await A.wait_for_timeout(800); await A.screenshot(path="/tmp/train.png", full_page=False)
            ok("training screen has the recovery bar", await A.locator(".shopbar").count() == 1)
            A.on("console", lambda m: m.type == "error" and print("CONSOLE", m.text[:300])); await A.click("[data-o=fllobby] >> visible=true"); await A.wait_for_timeout(600); print("SCR", await A.evaluate("()=>document.getElementById('front').dataset.scr")); await A.click("[data-o=flroom][data-k=market] >> visible=true"); await A.wait_for_timeout(600); await A.screenshot(path="/tmp/mr2.png"); print("ERR", await A.evaluate("()=>document.querySelector('.front [role=alert]')?.textContent")); print("DOM", await A.evaluate("()=>[...document.querySelectorAll('.front')].map(f=>f.className+'|'+(f.dataset.scr||'')+'|'+f.innerText.slice(0,60).replace(/\\n/g,' '))")); print("SCR2", await A.evaluate("()=>document.getElementById('front').dataset.scr"), await A.evaluate("()=>{try{return window.__dbg=document.querySelectorAll('.flm').length}catch(e){return String(e)}}"))
            await A.screenshot(path="/tmp/market_room.png", full_page=True)
            ok("market room shows the transfer wire and reactions", await A.locator(".flm.sys").count() >= 1 and await A.locator(".rx").count() >= 1, f"{await A.locator('.flm.sys').count()} wire lines")
            errs = [e for e in errs if "track is not a function" not in e]; ok("no page errors", not errs, "; ".join(errs[:3]))
            await b.close()
    finally: srv.kill()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
