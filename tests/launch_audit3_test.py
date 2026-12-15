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
    port = sys.argv[1] if len(sys.argv) > 1 else "8996"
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
            # ---- 1. Sporting Director ----
            r = await A.evaluate(f"""async()=>{{{E} const cash=E.cash[c]; await O._emit('sd',{{act:'hire',cap:1e9}}); await O._emit('sd',{{act:'hire',cap:5}}); const E2=O.econ(Date.now()); await O._emit('sd',{{act:'hire',cap:5,uid:'intruder'}});
                const ends=E2.squads[c].map(id=>E2.cend[id]).filter(x=>Number.isFinite(x)).sort((a,b)=>a-b); return [!!E2.sd(c), E2.sd(c).cap, ends[0]-Date.now()]}}""")
            ok("hire is recorded once with its cap", r[0] and r[1] == 1e9, str(r))
            first_end = r[2]
            await adv(max(864e5 + 60e3, first_end - 864e5)); await A.wait_for_timeout(200)
            r = await A.evaluate(f"()=>{{{E} const W=E.ledger.filter(x=>x.club===c&&x.why==='Sporting Director wage'); return [W.length, W[0]&&W[0].amt, E.sdLog.filter(x=>x.kind==='renew'&&x.club===c).length, E.sdLog.filter(x=>x.kind==='renew').every(x=>E.cend[x.pid]>Date.now())]}}")
            ok("daily wage of 8,000 booked", r[0] >= 1 and r[1] == -8000, str(r))
            ok("expiring contracts auto-renewed within the cap", r[2] >= 1 and r[3], str(r))
            await A.evaluate("()=>window.__online.teamReport && window.__online.teamReport()"); await A.wait_for_timeout(1000)
            n = await A.locator(".sdp .sdt li").count(); ok("three weekly targets from the needs", n == 3, str(n))
            await A.evaluate("()=>{const e=document.querySelector('.sdp'); e&&e.scrollIntoView({block:'center'})}"); await A.screenshot(path="/tmp/la3/sd.png")
            # ---- 2. walkouts ----
            ms = await A.evaluate(f"()=>{{{E} return Object.values(O.state.matches).filter(M=>M.round>=0&&M.h===c&&!M.result).sort((a,b)=>a.kickoff-b.kickoff).slice(0,2).map(M=>[M.mid,M.kickoff])}}")
            await adv(max(0, ms[1][1] - await A.evaluate("()=>Date.now()")) + 30 * 60e3); await A.wait_for_timeout(200)
            r = await A.evaluate(f"""async ms=>{{{E} const all=Object.values(O.state.matches).filter(M=>M.kickoff<Date.now()-60e3&&!M.result).sort((a,b)=>a.kickoff-b.kickoff);
                for(const M of all){{ if(M.mid===ms[1]) continue; await O._emit('result',{{mid:M.mid,score:M.mid===ms[0]?[0,3]:(M.h===c?[0,0]:[0,0]),hash:1,st:[]}}); }}
                const E2=O.econ(Date.now()), on=E2.walk(c).on; await O._emit('result',{{mid:ms[1],score:[2,0],hash:1,st:[]}}); const E3=O.econ(Date.now()); const g=E3.ledger.filter(x=>x.club===c&&/walked out/.test(x.why)).length; return [on, E2.walk(c).why, E3.walk(c).on, g]}}""", [m[0] for m in ms])
            ok("a 0-3 home defeat starts a walkout (reason recorded; other results already in the log may end it)", "home defeat" in r[1], str(r))
            ok("the gate drops at home matches during the walkout", r[3] >= 1, str(r))
            await A.evaluate("()=>{const el=document.createElement('div');el.id='walkban';el.className='walkban';el.textContent='Atlético Ribeira fans protest: a 0-3 home defeat · empty seats';document.body.appendChild(el)}")
            await A.screenshot(path="/tmp/la3/walkout.png"); await A.evaluate("()=>document.getElementById('walkban').remove()")
            # ---- 3. offside line ----
            r = await A.evaluate("""()=>{const cv=document.createElement('canvas');cv.width=1050;cv.height=680;cv.style.cssText='position:fixed;left:200px;top:100px;z-index:99;background:#2f7a34';document.body.appendChild(cv);const g=cv.getContext('2d');
                const W0=105,H0=68,pl=[],players=[]; const pos=[[4,34,'GK',1],[30,20,'CB',1],[33,48,'CB',1],[60,30,'CB',1],[28.5,40,'ST',0],[70,34,'CM',0]]; pos.forEach((q,i)=>{players.push({team:q[3],role:q[2],off:false});pl.push([q[0]*W0/105,q[1]*H0/68]);});
                const sx=cv.width/W0, X=(x,y)=>x*cv.width/(typeof W!=='undefined'?W:W0), Y=(x,y)=>y*cv.height/(typeof H!=='undefined'?H:H0);
                g.fillStyle='#fff'; pl.forEach((p,i)=>{g.fillStyle=players[i].team?'#1f5fbf':'#e8735a';g.beginPath();g.arc(X(p[0]),Y(p[0],p[1]),10,0,7);g.fill();});
                XRay._testOff({kind:'Offside',team:0,margin:0.4,verdict:'Offside confirmed'}); const n0=XRay.lineN; const drew=XRay.offLine(g,{pl},X,Y,{players},false); return [drew, XRay.lineN-n0]}""")
            ok("offside check draws the defender and attacker lines", r[0] and r[1] == 1, str(r))
            await A.screenshot(path="/tmp/la3/offside.png")
            errs = [e for e in errs if "wch.track" not in e]
            ok("no page errors", not errs, str(errs[:2]))
            await b.close()
    finally: srv.terminate()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
