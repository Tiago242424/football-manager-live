# Launch audit (WLF gaps): tactical systems presets, pitch care (wear trims the gate; turf care / renovation paid up front), post-match press conference (morale, referee fine). All replayed in econ().
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,17,13,0); window.__adv=+(localStorage.getItem('__adv')||0); Date.now=()=>T+(d()-b)+window.__adv;})();"
from playwright.async_api import async_playwright
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
E = "const O=window.__online,E=O.econ(Date.now()),c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira');"
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "8998"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1470, "height": 920}); errs = []
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(120000)
            await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true")
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            adv = lambda ms: A.evaluate(f"()=>{{window.__adv+={ms}; localStorage.setItem('__adv',window.__adv)}}")
            click = lambda o, extra="": A.evaluate(f"()=>{{const x=document.createElement('button');x.dataset.o='{o}';{extra}x.hidden=true;document.getElementById('front').appendChild(x);x.click()}}")
            await A.evaluate("""async()=>{const O=window.__online,n=Date.now(),k=[n+15*60e3,n+4*36e5]; for(let i=2;i<14;i++) k.push(n+i*864e5); await O._emit('start',{kickoffs:k});}""")
            # ---- 1. training delegation ----
            await click("training"); await A.wait_for_timeout(800)
            ok("delegate panel on the training ground", await A.locator(".staffd").count() == 1)
            await A.click(".staffd [data-o=staffd]"); await A.wait_for_timeout(800); await A.screenshot(path="/tmp/la2/staff.png")
            cash0 = await A.evaluate(f"()=>{{{E} return E.cash[c]}}")
            await adv(864e5 + 60e3); await A.wait_for_timeout(200)
            r = await A.evaluate(f"()=>{{{E} const L=E.ledger.filter(x=>x.club===c&&/Staff training/.test(x.why)); return [E.staffOn(O.uid?O.uid():null)!==undefined, L.length, L[0]&&L[0].amt]}}")
            ok("staff run a paid session on a day with no manager session", r[1] >= 1 and r[2] == -5000, str(r))
            # ---- 2. promises ----
            r = await A.evaluate(f"""async()=>{{{E} const pid=E.squads[c][0], m0=E.morale(pid); await O._emit('promise',{{pid}}); await O._emit('promise',{{pid}}); const E2=O.econ(Date.now()); return [pid, E2.morale(pid)-m0, E2.proms.filter(x=>x.pid===pid).length]}}""")
            ok("a promise lifts morale and cannot be doubled", r[1] > 0.05 and r[2] == 1, str(r))
            pid = r[0]
            await click("player", f"x.dataset.pid='{pid}';"); await A.wait_for_timeout(800)
            ok("player page shows the open promise", await A.locator(".promst[data-st=open]").count() == 1); await A.screenshot(path="/tmp/la2/promise.png")
            ms = await A.evaluate(f"()=>{{{E} return Object.values(O.state.matches).filter(M=>M.round>=0&&(M.h===c||M.a===c)&&!M.result).sort((a,b)=>a.kickoff-b.kickoff).slice(0,2).map(M=>[M.mid,M.kickoff])}}")
            await adv(max(0, ms[1][1] - await A.evaluate("()=>Date.now()")) + 30 * 60e3); await A.wait_for_timeout(200)
            r = await A.evaluate(f"""async ms=>{{{E} for(const mid of ms) if(!O.state.matches[mid].result) await O._emit('result',{{mid,score:[1,1],hash:1,st:[]}}); const E2=O.econ(Date.now()); return E2.proms.map(x=>x.out)}}""", [m[0] for m in ms])
            ok("left out of the next two matches: promise broken", r and r[0] == "broken", str(r))
            # ---- 3. touchline discipline ----
            r = await A.evaluate(f"""async()=>{{{E} const M=Object.values(O.state.matches).filter(M=>M.round>=0&&(M.h===c||M.a===c)&&M.kickoff<Date.now()).sort((a,b)=>b.kickoff-a.kickoff)[0]; const side=M.h===c?0:1, cash=E.cash[c];
                for(let i=0;i<4;i++) await O._emit('protest',{{mid:M.mid,side}}); await O._emit('protest',{{mid:M.mid,side:1-side}}); const E2=O.econ(Date.now()); return [E2.protests(M.mid,side), cash-E2.cash[c], E2.protests(M.mid,1-side)]}}""")
            ok("warning, yellow, red: the third protest fines 10,000, a fourth and the other bench are ignored", r[0] == 3 and r[1] == 10000 and r[2] == 0, str(r))
            # ---- 4. mid-match weather (presentational) ----
            r = await A.evaluate("""()=>{const P=window.WXShift.plan; let n=0,ok=true; for(let i=0;i<300;i++){const a=P('clear','K'+i), b=P('clear','K'+i); if(JSON.stringify(a)!==JSON.stringify(b)) ok=false; if(a){n++; if(a.to!=='rain'||a.at<50||a.at>79) ok=false;}} return [ok,n,P('snow','x')]}""")
            ok("weather turns in about a third of matches, deterministically, minute 50-79", r[0] and 60 < r[1] < 140 and r[2] is None, str(r))
            errs = [e for e in errs if "wch.track" not in e]
            ok("no page errors", not errs, str(errs[:2]))
            await b.close()
    finally: srv.terminate()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
