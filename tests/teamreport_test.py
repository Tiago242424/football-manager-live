# Team Report (Squad tab): unit strengths and weaknesses against the league average, depth against the formation, age profile,
# expiring contracts and three recruitment needs whose "Search market" opens Market Search pre-filtered. Every number is checked against econ().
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
    port = sys.argv[1] if len(sys.argv) > 1 else "8994"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            for W, H in [(1470, 920), (390, 844)]:
                ctx = await b.new_context(viewport={"width": W, "height": H}); errs = []
                await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT)
                A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(120000)
                await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
                await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
                go = lambda k, extra="": A.evaluate(f"()=>{{const x=document.createElement('button');x.dataset.o='{k}';{extra}x.hidden=true;document.getElementById('front').appendChild(x);x.click()}}")
                await go("squad"); await A.wait_for_timeout(700)
                ok(f"{W}: squad has a Team Report tab", await A.locator("[data-o=flsqv][data-k=report]").count() == 1)
                await A.click("[data-o=flsqv][data-k=report] >> visible=true"); await A.wait_for_timeout(900)
                ok(f"{W}: report shows four units, depth, ages, contracts and three needs", await A.evaluate("()=>[document.querySelectorAll('.trunit').length, !!document.querySelector('.trdepth'), !!document.querySelector('.trage'), !!document.querySelector('.trcon'), document.querySelectorAll('.trneeds li').length].join()") == "4,true,true,true,3")
                await A.screenshot(path=f"/tmp/medteam/teamreport-{W}.png", full_page=True)
                if W != 1470: await ctx.close(); continue
                # independent recomputation of every unit average from econ() attributes
                r = await A.evaluate("""()=>{const O=window.__online,E=O.econ(Date.now()),c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira'),CR=window.Career,f1=v=>(Math.round(v*10)/10).toFixed(1),av=a=>a.length?a.reduce((s,v)=>s+v,0)/a.length:0;
                  const U={GK:['GK'],DEF:['LB','CB','RB'],MID:['DM','CM','AM'],ATT:['LW','RW','ST']}, mine=E.squads[c].map(i=>E.players[i]), lg=[].concat(...E.squads).map(i=>E.players[i]), bad=[]; let n=0;
                  for(const el of document.querySelectorAll('.trunit')){ const P=U[el.dataset.unit], M=mine.filter(p=>P.includes(p.pos)), L=lg.filter(p=>P.includes(p.pos));
                    if(el.querySelector('.trovr').textContent!=String(CR.R(av(M.map(p=>CR.ovr(p)))))||el.querySelector('.trlg').textContent!=String(CR.R(av(L.map(p=>CR.ovr(p)))))) bad.push(el.dataset.unit+' ovr');
                    for(const tr of el.querySelectorAll('.trrow')){ const k=tr.dataset.k, m=av(M.map(p=>p.a[k])), l=av(L.map(p=>p.a[k])); n++;
                      if(tr.querySelector('.trm').textContent!==f1(m)||tr.querySelector('.trl').textContent!==f1(l)) bad.push(el.dataset.unit+':'+k+' '+tr.querySelector('.trm').textContent+'/'+f1(m));
                      if((m-l>=0.5)!==tr.classList.contains('up')||(m-l<=-0.5)!==tr.classList.contains('dn')) bad.push(k+' class'); } }
                  return [n,bad]}""")
                ok("every unit attribute and rating equals the econ() average (mine and league), and strengths/weaknesses follow ±0.5", r[0] == 16 and not r[1], str(r))
                r = await A.evaluate("""()=>{const O=window.__online,E=O.econ(Date.now()),c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira'),mine=E.squads[c].map(i=>E.players[i]),bad=[];
                  for(const tr of document.querySelectorAll('.trdepth tbody tr')){ const n=mine.filter(p=>p.pos===tr.dataset.pos).length; if(+tr.querySelector('.trhave').textContent!==n) bad.push(tr.dataset.pos);} 
                  const F=window.__online._Sim.FORMATIONS['4-3-3'].map(x=>x[0]); const need={}; F.forEach(p=>need[p]=(need[p]||0)+1);
                  const rows=[...document.querySelectorAll('.trdepth tbody tr')].map(t=>t.dataset.pos+':'+t.children[1].textContent).sort().join(), exp=Object.keys(need).map(k=>k+':'+need[k]).sort().join();
                  const ages=[...document.querySelectorAll('.trarow b')].map(b=>+b.textContent), want=[mine.filter(p=>p.age<=21).length,mine.filter(p=>p.age>=22&&p.age<=25).length,mine.filter(p=>p.age>=26&&p.age<=29).length,mine.filter(p=>p.age>=30).length];
                  const ex=mine.filter(p=>E.cend[p.id]!=null&&E.cend[p.id]!==Infinity&&E.cend[p.id]-Date.now()<=7*864e5).length;
                  return [bad, rows===exp, rows, JSON.stringify(ages)===JSON.stringify(want), document.querySelectorAll('.trcon .mnrow').length===ex, ex]}""")
                ok("depth counts are the squad's players per formation position", not r[0] and r[1], str(r))
                ok("age profile and expiring contracts match econ()", r[3] and r[4], str(r))
                r = await A.evaluate("()=>{const b=document.querySelector('.trneeds li button'); return [b.dataset.pos,b.dataset.min,b.dataset.age]}")
                await A.click(".trneeds li:first-child button"); await A.wait_for_timeout(900)
                r2 = await A.evaluate("()=>[document.querySelector('.mnsearch')!=null, (document.querySelector('.mnchip[data-k=pos][aria-pressed=true]')||{}).dataset, (document.querySelector('.mnchip[data-k=who][aria-pressed=true]')||{}).dataset, [...document.querySelectorAll('.mnres tbody tr .posb')].map(x=>x.textContent)]")
                G = {"GK": {"GK"}, "DEF": {"LB", "CB", "RB"}, "MID": {"DM", "CM", "AM"}, "ATT": {"LW", "RW", "ST"}}
                ok("Search market opens Market Search with the need's position filter on", r2[0] and r2[1] and r2[1]["v"] == r[0] and set(r2[3]) <= G[r[0]], str(r) + str(r2[:3]))
                if r[1]: ok("…and the rating filter on", await A.evaluate(f"()=>!!document.querySelector('.mnchip[data-k=min][data-v=\"{r[1]}\"][aria-pressed=true]')"))
                await A.screenshot(path="/tmp/medteam/teamreport-search.png")
                errs[:] = [x for x in errs if "track" not in x]; ok("no page errors", not errs, str(errs[:2]))
                await ctx.close()
    finally:
        srv.kill()
    print(f"{sum(R)}/{len(R)} passed")
asyncio.run(main())
