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
    port = sys.argv[1] if len(sys.argv) > 1 else "8997"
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
            # ---- 1. tactical systems ----
            await click("sheet"); await A.wait_for_timeout(800); await click("twopen"); await A.wait_for_timeout(500)
            n = await A.locator(".twsys button").count(); ok("six tactical systems on the tweaks panel", n == 6, str(n))
            await A.click(".twsys [data-n=lowblock]"); await A.wait_for_timeout(500)
            ok("low block loads its shape into the draft", await A.evaluate("()=>document.body.innerText.includes('Low block loaded')"))
            await A.screenshot(path="/tmp/la/systems.png")
            # ---- start the league, play our first home match ----
            await A.evaluate("""async()=>{const O=window.__online,n=Date.now(),k=[n+15*60e3,n+4*36e5]; for(let i=2;i<14;i++) k.push(n+i*864e5); await O._emit('start',{kickoffs:k});}""")
            ko = await A.evaluate(f"()=>{{{E} const M=Object.values(O.state.matches).filter(M=>M.round>=0&&M.h===c).sort((a,b)=>a.kickoff-b.kickoff)[0]; return [M.mid,M.kickoff-Date.now()]}}")
            await adv(ko[1] + 30 * 60e3); await A.wait_for_timeout(200)
            r = await A.evaluate(f"""async mid=>{{{E} const M=O.state.matches[mid]; if(!M.result) await O._emit('result',{{mid,score:[2,1],hash:1,st:[]}}); const E2=O.econ(Date.now()); const g=E2.ledger.filter(x=>x.club===c&&x.kind==='gate'); return [E2.pitch(c), g.length, E2.pressDue(c)&&E2.pressDue(c).mid===mid]}}""", ko[0])
            ok("a home match wears the pitch by 8", r[0] == 8, str(r))
            ok("a press conference is due after the result", r[2], str(r))
            # ---- 2. pitch care ----
            r = await A.evaluate(f"""async()=>{{{E} const cash=E.cash[c]; await O._emit('pitch',{{act:'care'}}); const E2=O.econ(Date.now()); await O._emit('pitch',{{act:'care'}}); const E3=O.econ(Date.now()); await O._emit('pitch',{{act:'bogus'}}); const E4=O.econ(Date.now());
                return [cash-E2.cash[c], E2.pitch(c), E3.cash[c]===E2.cash[c], E4.cash[c]===E2.cash[c], O.econ(Date.now()).pitch(c)===E2.pitch(c)]}}""")
            ok("turf care costs 20,000 and restores the turf", r[0] == 20000 and r[1] == 0, str(r))
            ok("care on a perfect pitch and an unknown act are ignored; replay is stable", r[2] and r[3] and r[4], str(r))
            ok("worn pitch trims the gate by wear/4 %", await A.evaluate(f"()=>{{{E} return E.PITCH.cut(40)===0.9}}"))
            # ---- 3. press conference ----
            await click("presser"); await A.wait_for_timeout(600)
            ok("press screen shows three answers", await A.locator(".presq button").count() == 3)
            await A.screenshot(path="/tmp/la/press.png")
            r = await A.evaluate(f"""async()=>{{{E} const cash=E.cash[c]; document.querySelector('.presq [data-tone=referee]').click(); await new Promise(r=>setTimeout(r,800)); const E2=O.econ(Date.now()); const last=E2.pressLog.slice(-1)[0];
                await O._emit('press',{{mid:last&&last.mid,tone:'praise'}}); const E3=O.econ(Date.now()); return [cash-E2.cash[c], last&&last.tone, E2.pressDue(c), E3.pressLog.length===E2.pressLog.length, E3.cash[c]===E2.cash[c]]}}""")
            ok("blaming the referee books a 15,000 fine and is logged", r[0] == 15000 and r[1] == "referee", str(r))
            ok("one press conference per result: a second answer is ignored", r[2] is None and r[3] and r[4], str(r))
            # pitch panel screenshot
            await click("finances"); await A.wait_for_timeout(1000)
            await A.evaluate("()=>{const el=document.querySelector('.pitchp'); if(el) el.scrollIntoView({block:'center'})}")
            ok("pitch panel on the stadium card", await A.locator(".pitchp").count() >= 1); await A.screenshot(path="/tmp/la/pitch.png")
            errs = [e for e in errs if "wch.track" not in e]   # presence mock has no track(): pre-existing, not ours
            ok("no page errors", not errs, str(errs[:2]))
            await b.close()
    finally: srv.terminate()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
