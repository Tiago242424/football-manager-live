# Menus round 2: every rail screen renders the World-League-style template (context bar · sub-tabs · main · detail panel),
# with no page errors, and the key numbers on it are the econ() values.
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,12,13,0); window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();"
from playwright.async_api import async_playwright
import _settle
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
# 22 Dec 2026 (js/frame.js): on the desktop Home, Squad, Transfers and Inbox are composed screens of their own (.frx); the club, date, next match and bank moved from a strip on each page into the one bar.
COMP = {"overview": [".frhero", ".frtab", ".frneed, .frnone", ".frgames, .frnone"], "squad": [".frpitch", ".frlist table", ".frhead .fmclub", ".frkey"], "market": [".frfilters", ".frlist table", ".frhead .fmclub", ".frdos"], "inbox": [".frmails", ".frletter", ".frhead .fmclub", ".frletter .fracts"]}
RAIL = ["overview", "squad", "sheet", "market", "club", "lobby", "inbox"]
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "8982"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            for W, H in [(1470, 920), (1920, 1080), (390, 844)]:
                ctx = await b.new_context(viewport={"width": W, "height": H}); errs = []
                await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT)
                A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(60000)
                await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
                await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
                E = "const O=window.__online,E=O.econ(Date.now()),CR=window.Career,c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira');"
                go = lambda k: A.evaluate(f"()=>{{const b=document.querySelector('.fmtop nav button[data-o={k}]')||document.querySelector('.tabbar button[data-o={k}]'); if(b) b.click(); else {{const x=document.createElement('button');x.dataset.o='{k}';x.hidden=true;document.getElementById('front').appendChild(x);x.click()}}}}")
                for k in RAIL:
                    await go(k); await A.wait_for_timeout(700)
                    if W > 760 and k in COMP: r = await A.evaluate("L=>{const p=document.querySelector('#front .fw > .frx'); return p&&document.querySelector('.frbar .frbank')?L.map(s=>!!p.querySelector(s)).concat(document.querySelectorAll('.frx').length):null}", COMP[k])
                    else: r = await A.evaluate(f"()=>{{const p=document.querySelector('.mnpage[data-mn={k}]'); return p?[!!p.querySelector('.mnctx'),!!p.querySelector('.mntabs .fmsub'),p.querySelector('.mnmain').children.length>0,!!p.querySelector('.mnside'),document.querySelectorAll('.mnpage').length]:null}}")
                    ok(f"{W}: {k} renders context bar, sub-tabs, main and detail panel", r == [True, True, True, True, 1], str(r))
                    if W == 390: continue
                    r = await A.evaluate("()=>[...document.querySelectorAll(':is(.mntabs,.mnside,.mnleague,.frhead,.frmails,.frneed) :is(button,tr[data-o])')].filter(e=>e.offsetParent&&!e.closest('.mnt thead')&&!e.classList.contains('mnlink')&&!e.closest('.fpteams')).filter(e=>{const r=e.getBoundingClientRect(),s=e.querySelector(':scope > .bt-slop'),h=s?Math.max(r.height,s.getBoundingClientRect().height):r.height;return h<36&&r.width>0}).map(e=>(e.className||e.tagName)+':'+e.textContent.trim().slice(0,20)+':'+Math.round(e.getBoundingClientRect().height))")
                    ok(f"{W}: {k} hit targets are 36px or more for a mouse", not r, str(r[:6]))
                    await A.screenshot(path=f"/tmp/menus/test-{k}-{W}.png")
                if W != 1470: await ctx.close(); continue
                # key numbers against econ()
                await go("overview"); await A.wait_for_timeout(600)
                r = await A.evaluate(f"()=>{{{E} return [CR.fmt(E.cash[c]).replace(/m$/,'M'), document.querySelector('.frbank b').textContent.replace(/m$/,'M')]}}")
                ok("the bank in the bar is econ().cash", r[0] == r[1], str(r))
                r = await A.evaluate("()=>{const O=window.__online,N=Object.values(O.state.matches).filter(M=>!M.result&&(M.h===O.scan.myClub()||M.a===O.scan.myClub())).sort((a,b)=>a.kickoff-b.kickoff)[0],W=O._world().clubs; return [W[N.h].name,W[N.a].name,document.querySelector('.frname.h b').textContent,document.querySelector('.frname.a b').textContent,N.kickoff,+(document.querySelector('[data-frko]')||{dataset:{}}).dataset.frko]}")
                ok("home: the hero is the next match, with its kick-off", r[0] == r[2] and r[1] == r[3] and r[4] == r[5], str(r))
                ok("home is asymmetric: hero and league snapshot differ in width", await A.evaluate("()=>{const a=document.querySelector('.frhero').getBoundingClientRect().width,b=document.querySelector('.frtab').getBoundingClientRect().width; return Math.abs(a-b)>40}"))
                await go("squad"); await A.wait_for_timeout(600)
                ok("squad: pitch shows the eleven", await A.locator(".frpitch .frman").count() == 11)
                r = await A.evaluate(f"()=>{{{E} const b=document.querySelectorAll('.frpitch .frman')[5],p=E.players[+b.dataset.pid],t=document.querySelector(`.frlist tr[data-pid='${{p.id}}']`); return [String(CR.R(CR.ovr(p))), b.querySelector('b').textContent, t.querySelector('.frrt').textContent, t.querySelector('.name').textContent, p.name]}}")
                ok("squad: the shirt on the pitch and the row in the list show the same econ values", r[0] == r[1] == r[2] and r[3] == r[4], str(r))
                await go("market"); await A.wait_for_timeout(600)
                r = await A.evaluate(f"()=>{{{E} const n=Object.values(E.players).filter(p=>E.owner[p.id]===-1).length; return [n, document.querySelector('.frcount').textContent.trim()]}}")
                ok("market: result count is the free agents in econ()", r[1].startswith(f"{r[0]} player"), str(r))
                r = await A.evaluate(f"()=>{{{E} const tr=document.querySelector('.frlist tbody tr'), p=E.players[+tr.dataset.pid]; const M=v=>v.replace(/(€\\d+(?:\\.\\d+)?)m(?![A-Za-z])/g,'$1M'); return [M(CR.fmt(CR.value(p))), tr.children[5].textContent, M(CR.fmt(E.wage[p.id])), tr.lastElementChild.textContent]}}")
                ok("market: value and wage columns are econ values", r[0] == r[1] and r[2] == r[3], str(r))
                await A.click(".mnchip[data-k=pos][data-v=GK]"); await A.wait_for_timeout(500)
                r = await A.evaluate("()=>[...document.querySelectorAll('.frlist tbody tr .posb')].map(x=>x.textContent)")
                ok("market: position filter keeps only goalkeepers", len(r) > 0 and set(r) == {"GK"}, str(r[:5]))
                await A.click(".frlist th button[data-k=age]"); await A.wait_for_timeout(500)
                r = await A.evaluate("()=>[...document.querySelectorAll('.frlist tbody tr')].map(t=>+t.children[2].textContent)")
                ok("market: sortable header sorts by age", r == sorted(r, reverse=True) or r == sorted(r), str(r[:6]))
                await A.click(".frlist tbody tr:nth-child(2)"); await A.wait_for_timeout(500)
                r = await A.evaluate("()=>[document.querySelector('.frlist tbody tr.sel td.l').textContent.trim(), document.querySelector('.frdos h2').textContent]")
                ok("market: clicking a result opens his detail panel", r[0].startswith(r[1]), str(r))
                await go("club"); await A.wait_for_timeout(600)
                ok("club: finances chart and ledger in the main column", await A.locator(".mnmain .plot.fin").count() == 1 and await A.locator(".mnmain .ledger").count() == 1)
                await go("lobby"); await A.wait_for_timeout(600)
                r = await A.evaluate(f"()=>{{{E} return [document.querySelectorAll('.mnleague tbody tr').length, document.querySelector('.mnleague tr.me td.l').textContent]}}")
                ok("league: table lists the clubs with yours highlighted", r[0] >= 8 and r[1] == "Atlético Ribeira", str(r))
                await A.click(".mnleague tbody tr:nth-child(3)"); await A.wait_for_timeout(500)
                r = await A.evaluate("()=>[document.querySelector('.mnleague tr.sel td.l').textContent, document.querySelector('.mnside .mnopph b').textContent]")
                ok("league: clicking a club fills the detail panel", r[0] == r[1], str(r))
                await go("inbox"); await A.wait_for_timeout(600)
                ok("inbox: the list and the letter", await A.locator(".frmails [data-o=isel]").count() >= 1 and await A.locator(".frletter h2").count() == 1)
                errs2 = [e for e in errs if "track is not a function" not in e]; ok(f"{W}: no page errors", not errs2, "; ".join(errs2[:3]))
                await ctx.close()
            await b.close()
    finally: srv.kill()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
