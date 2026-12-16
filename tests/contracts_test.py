# Contract talks: facilities, energy drinks, recovery sessions, upkeep, ledger, reactions and the transfer wire. Clock starts 12 Dec 13:00 UTC and can be advanced.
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
            r = await A.evaluate(f"async()=>{{{E} const ids=E.squads[c].filter(i=>E.players[i].age>19).sort((a,b)=>E.cend[a]-E.cend[b]); const id=ids[0]; await O._emit('renew',{{pid:id,wage:1e6,days:28}}); const E2=O.econ(Date.now()); return [id, E.cend[id], E2.cend[id], E2.talkN(id)]}}")
            pid, end0 = r[0], r[1]
            ok("talks refused more than 7 days before the end", r[1] == r[2] and r[3] == 0, str(r))
            await A.evaluate(f"(e)=>{{window.__adv=Math.max(0,e-3*864e5-Date.now())}}", end0)
            r = await A.evaluate(f"async a=>{{{E} const ask=E.askOf(a,42), w0=E.wage[a]; await O._emit('renew',{{pid:a,wage:Math.round(ask*0.7),days:42}}); const E2=O.econ(Date.now()); return [ask, E2.wage[a]===w0, E2.talkN(a), E2.talk[a].last.ok, E2.askOf(a,42)>ask]}}", pid)
            ok("lowball offer rejected, counted, and he asks a bit more next time", r[1] and r[2] == 1 and r[3] == 0 and r[4], str(r))
            r = await A.evaluate(f"async a=>{{{E} const ask=E.askOf(a,42), cash1=E.cash[c], e1=E.cend[a]; await O._emit('renew',{{pid:a,wage:ask,days:42}}); const E2=O.econ(Date.now()); return [E2.wage[a]===ask, Math.round((E2.cend[a]-e1)/864e5), cash1-E2.cash[c]===(Date.now()>=E2.ECO2_T?3+E2.eco2.renewAgent:3)*ask, E2.talk[a].last.ok]}}", pid)
            ok("fair offer accepted: wage set, +42 days, 3-day signing bonus paid (+1 day agent fee from ECO2_T)", r[0] and r[1] == 42 and r[2] and r[3] == 1, str(r))
            r = await A.evaluate(f"async()=>{{{E} const other=c===0?1:0, q=E.squads[other][0], e1=E.cend[q]; await O._emit('renew',{{pid:q,wage:1e5,days:28}}); return O.econ(Date.now()).cend[q]===e1}}")
            ok("cannot renew another club's player", r)
            r = await A.evaluate(f"async()=>{{{E} const ids=E.squads[c].filter(i=>E.players[i].age>19&&E.cend[i]-Date.now()<7*864e5&&E.cend[i]>Date.now()); const q=ids[0]; if(q==null) return 'none'; for(let k=0;k<4;k++) await O._emit('renew',{{pid:q,wage:100,days:28}}); const E2=O.econ(Date.now()); return [E2.talkN(q), E2.talk[q].last.walk]}}")
            ok("three offers a day, then he stops talking", r == 'none' or (r[0] == 3 and r[1]), str(r))
            await A.click("[data-o=squad] >> visible=true"); await A.wait_for_timeout(800)
            print("rows", await A.locator("[data-o=player]").count()); await A.locator(f'[data-o=player][data-pid="{pid}"]').first.click(); await A.wait_for_timeout(800)
            ok("profile shows the contract talks panel", await A.locator(".talk").count() >= 1)
            await A.screenshot(path="/tmp/talk.png")
            errs[:] = [x for x in errs if "track" not in x]; ok("no page errors", not errs, str(errs[:2]))
    finally:
        srv.kill()
    print(f"{sum(R)}/{len(R)} passed")
asyncio.run(main())
