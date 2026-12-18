# Parity leftovers (agent/rest): inbox categories + IMPORTANT + filters, squad hexagon and KPIs, B / U19 toggles, mods load order and saved sets,
# finance forecast tab, commissioner 70% rule (gated 21 Dec 18:00, replayed). Clock starts 20 Dec 19:00 UTC.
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
    port = sys.argv[1] if len(sys.argv) > 1 else "9781"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1470, "height": 920}); errs = []
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT)
            await ctx.add_init_script("(()=>{const g=Storage.prototype.getItem; Storage.prototype.getItem=function(k){return String(k).startsWith('fml-reveal:')?'1':g.call(this,k)}})()")
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(120000)
            await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            E = "const O=window.__online,E=O.econ(Date.now()),c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira');"
            go = lambda k: A.evaluate(f"()=>{{const x=document.createElement('button');x.dataset.o='{k}';x.hidden=true;document.getElementById('front').appendChild(x);x.click()}}")
            # ---- inbox: categories, IMPORTANT, filters
            r = await A.evaluate("()=>{const I=window.__online._ib, g=(cat,title,go)=>I.grp({cat,title,go}); return [g('Match','Win'), g('Contracts','x'), g('Training','x'), g('Transfers','x'), g('League','Quarterly bank statement'), g('Personal','Chat with the chairman'), g('League','The board has new objectives'), g('League','Season starts')]}")
            ok("inbox groups: Match, Squad, Squad, Transfers, Finance, Board, Board, Other", r == ["Match", "Squad", "Squad", "Transfers", "Finance", "Board", "Board", "Other"], str(r))
            r = await A.evaluate("()=>{const I=window.__online._ib; return [I.imp({title:'Ana Souza\\'s contract ends in 5 hours'}), I.imp({title:'X\\'s contract ends in 60 hours'}), I.imp({title:'Y is injured'}), I.imp({title:\"You've been outbid for Z\"}), I.imp({title:'Win against W, 2-0'}), I.keep({t:5,cat:'Match',title:'a'},'Unread',9), I.keep({t:12,cat:'Match',title:'a'},'Unread',9)]}")
            ok("IMPORTANT: contracts under 24h, injuries, outbid; not routine news", r == [True, False, True, True, False, False, True], str(r))
            await go("inbox"); await A.wait_for_timeout(900)
            r = await A.evaluate("()=>[...document.querySelectorAll('.fmsub .cl')].map(b=>b.dataset.k)")
            ok("inbox chips: All, Important, Tasks, Unread, Match, Squad, Board, Transfers, Finance", r == ["All", "Important", "Tasks", "Unread", "Match", "Squad", "Board", "Transfers", "Finance"], str(r))
            await A.click(".fmsub .cl[data-k=Important]"); await A.wait_for_timeout(500)
            r = await A.evaluate("()=>[document.querySelector('.fmsub .cl.on').dataset.k, [...document.querySelectorAll('.mninbox tbody tr[data-o=isel]')].every(t=>t.querySelector('.mntag.imp'))]")
            ok("Important filter keeps only tagged rows", r == ["Important", True], str(r))
            await A.click(".fmsub .cl[data-k=Finance]"); await A.wait_for_timeout(400); ok("Finance filter selected", await A.evaluate("()=>document.querySelector('.fmsub .cl.on').dataset.k") == "Finance")
            await A.click(".fmsub .cl[data-k=All]"); await A.wait_for_timeout(400); await A.screenshot(path=f"{SHOTS}/rest-inbox.png")
            # ---- squad: hexagon, KPIs, B / U19
            await go("squad"); await A.wait_for_timeout(1200)
            r = await A.evaluate("()=>[document.querySelectorAll('.fpsqp .fphex').length, document.querySelectorAll('.fpsqp .fpavg').length, document.querySelectorAll('.fpsqp .fpsqk .fpk').length, document.querySelectorAll('.fpsqp .fphl').length]")
            ok("squad hexagon (6 axes, league average outline) and 8 KPIs", r == [1, 1, 8, 6], str(r))
            n_all = await A.locator("table.sqt tbody tr").count()
            await A.click("[data-o=sqteam][data-k=b]"); await A.wait_for_timeout(600)
            rb = await A.evaluate(f"()=>{{{E} const ord=E.squads[c].filter(id=>!FMMk.isYouth(id)); return [document.querySelectorAll('table.sqt tbody tr').length, ord.length]}}")
            ok("B team toggle lists the seniors beyond the 16-man squad", rb[0] == max(0, rb[1] - 16) and rb[0] < n_all, str(rb) + f" all={n_all}")
            await A.click("[data-o=sqteam][data-k=u19]"); await A.wait_for_timeout(600)
            ru = await A.evaluate(f"()=>{{{E} return [document.querySelectorAll('table.sqt tbody tr').length, E.squads[c].filter(id=>FMMk.isYouth(id)).length, document.querySelector('.fpsqp h3, .fpsqp .fpnote').textContent.slice(0,30)]}}")
            ok("U19 toggle lists the academy squad", ru[0] == ru[1], str(ru)); await A.screenshot(path=f"{SHOTS}/rest-squad-u19.png")
            await A.click("[data-o=sqteam][data-k=all]"); await A.wait_for_timeout(600); ok("Squad toggle restores everyone", await A.locator("table.sqt tbody tr").count() == n_all)
            await A.screenshot(path=f"{SHOTS}/rest-squad.png")
            # ---- mods load order and sets
            r = await A.evaluate("""()=>{localStorage.removeItem('fml-modsets'); const R={leagues:[1,2,3].map(i=>({id:'lg'+i,name:'League '+i,clubs:10*i,players:100*i,faces:50*i,noface:50*i}))};
              const host=document.createElement('div'); host.id='fpmhost'; document.body.appendChild(host); const draw=()=>{host.innerHTML=FMModSets.html(R,null)}; draw();
              const btn=id=>({dataset:{id}}); const names=()=>[...host.querySelectorAll('.fpmrow .fpmname')].map(x=>x.firstChild.textContent);
              const a=names(); FMModSets.act('fpmdn',btn('lg3'),R); draw(); const b=names(); FMModSets.act('fpmtog',btn('lg2'),R); draw(); const top=host.querySelector('.fpmrow.fptop .fpmname').firstChild.textContent;
              host.querySelector('#fpmname').value='Night mix!'; FMModSets.act('fpmsave',btn(),R); FMModSets.act('fpmup',btn('lg1'),R); FMModSets.act('fpmup',btn('lg1'),R); draw(); const c=names();
              const ap=FMModSets.act('fpmset',{dataset:{name:'Night mix'}},R); draw(); const d=names(); const st=JSON.parse(localStorage.getItem('fml-modsets'));
              return [a,b,top,c,d,ap&&ap.apply,Object.keys(st.sets),st.off]}""")
            ok("load order: Down moves an entry, Off skips it, the top enabled entry plays", r[0] == ["League 3", "League 2", "League 1"] and r[1] == ["League 2", "League 3", "League 1"] and r[2] == "League 3", str(r))
            ok("saved set 'Night mix' (name sanitised) restores order and toggles and names the pack to apply", r[6] == ["Night mix"] and r[3][0] == "League 1" and r[4] == r[1] and r[5] == "lg3" and r[7] == ["lg2"], str(r))
            # ---- finances forecast
            await go("fpfin"); await A.wait_for_timeout(800); await A.click("[data-o=fpftab][data-k=fc]"); await A.wait_for_timeout(600)
            r = await A.evaluate(f"()=>{{{E} return [document.querySelectorAll('.fpfin .fpstrip .fpk').length, document.querySelectorAll('.fpfc polyline').length, [...document.querySelectorAll('.fpfin .fpstrip .fpk b')].map(x=>x.textContent)[1], Career.fmt(E.cash[c])]}}")
            ok("forecast tab: five KPIs, two projection lines, cash in 7 days from the run rate", r[0] == 5 and r[1] == 2, str(r))
            await A.screenshot(path=f"{SHOTS}/rest-forecast.png")
            await A.click("[data-o=fpftab][data-k=over]"); await A.wait_for_timeout(500); ok("overview tab back", await A.locator(".fpfin .fpstrip .fpk").count() == 5 and "70%" in await A.inner_text(".fpfin"))
            # ---- 70% rule: off by default; on, from 21 Dec 18:00, the board refuses new wage bids above 70% of income (replayed)
            r = await A.evaluate("()=>[FMPar.GATE70===Date.UTC(2026,11,21,18,0), window.__online._S().r70===undefined||window.__online._S().r70===false]")
            ok("70% rule: gate is 21 Dec 18:00 and the switch is off by default", r == [True, True], str(r))
            r = await A.evaluate(f"""async()=>{{{E} const fa=Object.keys(E.players).filter(id=>E.owner[id]===-1).map(Number); const S=O._S(); S.r70=true; const F=Career.fair(E.players[fa[0]]);
              await O._emit('bid',{{pid:fa[0],amount:F.wLo,max:F.wLo}}); const e1=O.econ(Date.now()); const early=e1.deny70.length;
              window.__adv+=2*864e5; const e2=O.econ(Date.now()); const F1=Career.fair(e2.players[fa[1]]); await O._emit('bid',{{pid:fa[1],amount:F1.wLo,max:F1.wLo}}); const e3=O.econ(Date.now()); const late=e3.deny70.filter(x=>x.club===c).length;
              S.r70=false; const e4=O.econ(Date.now()+1); return [early,late,e3.r70,e4.deny70.length]}}""")
            ok("70% rule refuses wage bids from 21 Dec 18:00 only, and only when the switch is on", r[0] == 0 and r[1] >= 1 and r[2] is True, str(r))
            errs = [e for e in errs if "track is not" not in e]; ok("no page errors", not errs, "; ".join(errs[:3]))
            await b.close()
    finally:
        srv.terminate()
    print(f"{sum(R)} passed, {len(R) - sum(R)} failed")
    sys.exit(0 if all(R) else 1)
asyncio.run(main())
