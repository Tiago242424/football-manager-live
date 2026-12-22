# WLF parity (FMPar): sections over the rail, extra sponsor slots (negotiate, accept, board), tickets and attendance, stadium look, finances strip,
# player profile, home presets, commissioner band and fair draft, and the 20 Dec 18:00 gate. Clock starts 20 Dec 19:00 UTC.
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,20,19,0); window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();"
SHOTS = os.path.join(ROOT, "shots"); os.makedirs(SHOTS, exist_ok=True)
from playwright.async_api import async_playwright
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "9771"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1470, "height": 920}); errs = []
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT)
            await ctx.add_init_script("(()=>{const g=Storage.prototype.getItem; Storage.prototype.getItem=function(k){return String(k).startsWith('fml-reveal:')?'1':g.call(this,k)}})()")   # the starting squad reveal is bal_ui_test's
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(120000); url = f"http://localhost:{port}/index.html"
            await A.goto(url); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            E = "const O=window.__online,E=O.econ(Date.now()),c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira');"
            go = lambda k: A.evaluate(f"()=>{{const x=document.createElement('button');x.dataset.o='{k}';x.hidden=true;document.getElementById('front').appendChild(x);x.click()}}")
            # sections: every rail screen belongs to exactly one section
            await go("overview"); await A.wait_for_timeout(900)
            r = await A.evaluate("()=>{const rail=[...document.querySelectorAll('.fmtop nav button')].map(b=>b.dataset.o), S=FMPar.SECT; return [rail.filter(k=>S.filter(s=>s[2].includes(k)).length!==1), S.map(s=>s[1]), document.querySelectorAll('.fpsec .fpsecs button').length]}")
            ok("every rail screen sits in exactly one section", r[0] == [] and len(r[1]) == 6, str(r))
            ok("sections: Home / My office / Team / World / Transfers / Club", r[1] == ["Home", "My office", "Team", "World", "Transfers", "Club"])
            await A.screenshot(path=f"{SHOTS}/parity-home-sections.png")
            # sponsors: negotiate once, accept, money through the ledger
            r = await A.evaluate(f"async()=>{{{E} const V=E.par, O0=V.offers(c,'back')[2]; await O._emit('par',{{act:'xneg',slot:'back',i:2,w:O0.w}}); await O._emit('par',{{act:'xneg',slot:'back',i:1,w:O0.w}}); const V2=O.econ(Date.now()).par.offers(c,'back'); return [O0.day, V2[2].day, V2[2].neg, V2[1].neg]}}")
            ok("negotiate: one counter per slot a week, fee up 12% or offer withdrawn", r[2] in ("up", "gone") and r[3] == "" and (r[2] == "gone" or r[1] > r[0]), str(r))
            r = await A.evaluate(f"async()=>{{{E} const w=E.par.week; await O._emit('par',{{act:'xsign',slot:'sleeve',i:0,w}}); await O._emit('par',{{act:'xsign',slot:'sleeve',i:1,w}}); const D=O.econ(Date.now()).par.active(c,'sleeve'); return D&&[D.style,D.how]}}")
            ok("accept signs the offer; a second deal on the same slot refused", r == ["Steady", "you"], str(r))
            r = await A.evaluate(f"async()=>{{{E} await O._emit('par',{{act:'board',on:true}}); window.__adv+=864e5+3600e3; const E2=O.econ(Date.now()); return [Object.keys(E2.par.XS).filter(s=>E2.par.active(c,s)).length, E2.ledger.filter(x=>x.club===c&&/Shirt sleeve/.test(x.why)).length]}}")
            ok("board handles empty slots; sleeve deal pays daily into the ledger", r[0] == 5 and r[1] >= 1, str(r))
            await go("fpspons"); await A.wait_for_timeout(900); ok("kit and sponsors screen", await A.locator(".fpspons .fpcard").count() >= 6); await A.screenshot(path=f"{SHOTS}/parity-sponsors.png")
            # tickets: dearer tickets thin the crowd; the gate only uses prices set before kick-off
            r = await A.evaluate("()=>{const a=FMPar.model(20000,.8,.5,1,1,8), b=FMPar.model(20000,.8,.5,2,1,8), s=FMPar.model(20000,.8,.5,1,2,8); return [a.att>b.att, a.hold>s.hold, a.gate>0]}")
            ok("attendance falls with price; season tickets fall with their price", r == [True, True, True], str(r))
            r = await A.evaluate("()=>{const H={t0:0,seed:1,pub:false,nC:2,book(){},human:()=>true,rep:()=>[.5,.5],place:()=>null,season:()=>0}, P=FMPar.econ(H); P.take({act:'tix',m:2,s:2},0,FMPar.GATE-1); P.take({act:'xsign',slot:'back',i:0,w:0},0,FMPar.GATE-1); const G={cap:1e4,fill:.8,att:8000,gate:64000}; return [P.gate(0,FMPar.GATE+1,G,.5,8)===G, P.view(FMPar.GATE+1).active(0,'back')]}")
            ok("before 20 Dec 18:00 nothing counts (replay-safe)", r == [True, None], str(r))
            await A.evaluate("async()=>{await window.__online._emit('par',{act:'tix',m:1.5,s:0.8}); await window.__online._emit('par',{act:'look',seat:'stripes',text:'RIBEIRA',net:'hex'})}")
            r = await A.evaluate(f"()=>{{{E} return [E.par.tix(c), E.par.look(c).text, E.par.look(c).seat]}}")
            ok("ticket prices and stadium look stored", r[0]["m"] == 1.5 and r[1] == "RIBEIRA" and r[2] == "stripes", str(r))
            await go("fpstad"); await A.wait_for_timeout(700); await A.click("[data-o=fptab][data-k=tix]"); await A.wait_for_timeout(500)
            a0 = await A.inner_text("#fpfc"); await A.evaluate("()=>{const m=document.getElementById('fpm'); m.value=2; m.dispatchEvent(new Event('input',{bubbles:true}))}"); await A.wait_for_timeout(200)
            ok("slider forecast updates live", a0 != await A.inner_text("#fpfc")); await A.screenshot(path=f"{SHOTS}/parity-stadium-tickets.png")
            await A.click("[data-o=fptab][data-k=seats]"); await A.wait_for_timeout(400); ok("stadium lettering in the editor, with a swatch for every seat pattern", await A.input_value("#fptext") == "RIBEIRA" and await A.locator(".gwed .pat svg").count() == 5); await A.screenshot(path=f"{SHOTS}/parity-stadium.png")
            await go("fpfin"); await A.wait_for_timeout(700); ok("finances KPI strip with the 70% rule", await A.locator(".fpstrip .fpk").count() == 5 and "70%" in await A.inner_text(".fpfin")); await A.screenshot(path=f"{SHOTS}/parity-finances.png")
            pid = await A.evaluate(f"()=>{{{E} return E.squads[c][0]}}")
            await A.evaluate(f"()=>{{const x=document.createElement('button');x.dataset.o='fpprof';x.dataset.pid='{pid}';document.getElementById('front').appendChild(x);x.click()}}"); await A.wait_for_timeout(800)
            ok("player profile: hexagon, positions, attribute groups", await A.locator(".fphex").count() == 1 and await A.locator(".fppos").count() == 1 and await A.locator(".fpattg").count() >= 3); await A.screenshot(path=f"{SHOTS}/parity-profile.png")
            await go("sheet"); await A.wait_for_timeout(800); ok("lineup pitch chips carry position colours", await A.locator(".txc[class*=pk-]").count() >= 11); await A.screenshot(path=f"{SHOTS}/parity-lineup.png")
            # home presets
            await go("overview"); await A.wait_for_timeout(800); await A.click("[data-o=hpedit] >> visible=true"); await A.wait_for_timeout(400); await A.click("[data-o=hppre][data-k=money]"); await A.wait_for_timeout(300)
            await A.click("[data-o=hpsz][data-k=fin]"); await A.click("[data-o=hpdone]"); await A.wait_for_timeout(600)
            r = await A.evaluate("()=>{const k=Object.keys(localStorage).find(x=>x.startsWith('fml-home-')); const L=JSON.parse(localStorage.getItem(k)).L; return [L[0].k, L[0].sz, L.filter(x=>x.on).map(x=>x.k).join(',')]}")
            ok("money preset saved per user, card resized", r[0] == "fin" and r[1] == "l" and "bud" in r[2], str(r))
            ok("home shows the money cards", await A.locator(".fphc").count() == 3); await A.screenshot(path=f"{SHOTS}/parity-home-money.png")
            # commissioner: band and fair draft
            r = await A.evaluate("()=>{const W=window.Career.create(12345,{mine:0,size:8,equal:true}), S0={t0:FMBal.BAL_T+1,band:[64,70],draft:true}, G=FMBal.apply(W,S0), R=p=>Career.R(Career.ovr(p)); const ids=G.clubs.map((C,i)=>i).filter(i=>!G.clubs[i].foreign&&Array.isArray(G.clubs[i].squad)); const all=ids.flatMap(i=>G.clubs[i].squad.map(id=>R(G.players[id]))); return [Math.min(...all), Math.max(...all), FMBal.report(G).spread]}")
            ok("strength band holds every starter in 64-70; fair draft keeps the spread small", r[0] >= 64 and r[1] <= 70 and r[2] <= 1.5, str(r))
            errs = [e for e in errs if "track is not" not in e]; ok("no page errors", not errs, "; ".join(errs[:3]))
            await b.close()
    finally:
        srv.terminate()
    print(f"{sum(R)} passed, {len(R) - sum(R)} failed")
    sys.exit(0 if all(R) else 1)
asyncio.run(main())
