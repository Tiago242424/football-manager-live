# Fair market, chat flood control, create-a-club and level groups in a 100-club world. Server stand-in from full_online_test.py.
# Clocks are moved past FAIR_T (10 Dec 2026 15:00 UTC) so the new rules apply.
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
src = open(os.path.join(HERE, 'full_online_test.py')).read(); MOCK = src.split('MOCK = r"""')[1].split('"""')[0]
PIN = "(()=>{let v={url:'mock',key:'k',tabIdentity:true}; Object.defineProperty(window,'FML_CONFIG',{get(){return v},set(x){v=Object.assign({},x,{url:'mock',key:'k',tabIdentity:true})},configurable:true});})();"
SHIFT = "(()=>{const T=Date.UTC(2026,11,10,16,0), d=Date.now, k=T-Date.UTC(2026,11,10,10,0); window.__stRand=()=>0; Date.now=()=>d()+k;})();"
from playwright.async_api import async_playwright
import _settle
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "8793"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1470, "height": 900}); errs = []
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT)
            async def page():
                pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); return pg
            A = await page(); B = await page(); url = f"http://localhost:{port}/index.html"
            await A.goto(url); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago")
            ok("no invite or code shown on the home screen (private leagues sit in a closed panel)", not await A.locator("#ocode").is_visible() and not await A.locator("[data-o=create]").is_visible())
            if "--shots" in sys.argv: await A.set_viewport_size({"width": 390, "height": 844}); await A.wait_for_timeout(600); await A.screenshot(path="/tmp/home390.png"); await A.set_viewport_size({"width": 1470, "height": 900})
            await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            if "--shots" in sys.argv: await A.screenshot(path="/tmp/lobby.png", full_page=True)
            code = await A.evaluate("()=>window.__online.code")
            ok("big world shows the create-a-club form", await A.locator("#lbcname").count() == 1)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_function("()=>{const O=window.__online; return O&&O._world&&O._world().clubs.some(x=>x.name==='Atlético Ribeira')}", timeout=20000); await A.wait_for_timeout(1500)
            ok("divisions are level groups, world auto-started", await A.evaluate("()=>document.body.innerText.includes('Group A') && !document.body.innerText.includes('Segunda Liga')"))   # the world is made with the club now (start wizard), so this is read from Home
            nmA = await A.evaluate("()=>{const O=window.__online, c=O._world().clubs; return c.map(x=>x.name).indexOf('Atlético Ribeira')}")
            ok("created club carries its name", nmA >= 0, str(nmA))
            await B.goto(url); await B.click("[data-o=open] >> visible=true"); await B.fill("#oname", "Rui"); await B.click("[data-o=play] >> visible=true"); await B.wait_for_timeout(2500)
            ok("both managers placed in the same public world", code == "MUNDO1" and await B.evaluate("()=>window.__online.code") == code, code)
            ok("lobby has no invite link", await B.locator("[data-o=copy], [data-o=share], .lbinvite").count() == 0); await B.screenshot(path="/tmp/b.png"); print("UIDS", await A.evaluate("()=>sessionStorage.getItem('fml-uid')"), await B.evaluate("()=>sessionStorage.getItem('fml-uid')"), await B.evaluate("()=>JSON.parse(localStorage.getItem('mockdb')||'[]').map(r=>r.data.type+':'+r.data.uid).join(' ')"))
            await B.fill("#lbcname", "atlético ribeira"); await B.click("[data-o=mkclub]"); await B.wait_for_timeout(600)
            ok("duplicate club name refused", await B.evaluate("()=>!window.__online._world().clubs.some((x,i)=>x.name==='atlético ribeira')"))
            await B.fill("#lbcname", "Sporting Douro"); await B.click("[data-o=mkclub]"); await B.wait_for_timeout(1500)
            cB = await B.evaluate("()=>window.__online._world().clubs.map(x=>x.name).indexOf('Sporting Douro')")
            ok("second manager creates a club in another group", cB >= 0 and cB // 20 != nmA // 20, f"{nmA} {cB}")
            lvl = await A.evaluate("()=>{const W=window.__online._world(), C=window.Career; const r=W.clubs.map((_,i)=>C.teamOvr(W,i)); return Math.max(...r)-Math.min(...r)}")
            ok("every club starts at the same strength (spread < 0.3)", lvl < 0.3, f"{lvl:.3f}")
            await A.wait_for_timeout(1500)
            # fair market: a €1 offer for B's best player is refused, a fair one goes through as an open offer
            pid, fair = await A.evaluate("""()=>{const O=window.__online, E=O.econ(Date.now()), c=O._world().clubs.map(x=>x.name).indexOf('Sporting Douro'); const id=E.squads[c].slice().sort((a,b)=>window.Career.value(E.players[b])-window.Career.value(E.players[a]))[0]; return [id, window.Career.fair(E.players[id])]}""")
            r1 = await A.evaluate("async a=>{const O=window.__online, e=await O._emit('deal',{act:'offer',pid:a[0],fee:1,wage:a[1].wLo,sellon:0,loan:0,swap:null}); const E=O.econ(Date.now()); return [!!E.mk.deals[e.id], E.mk.notes[e.id]||'']}", [pid, fair])
            ok("gift offer (€1) refused", not r1[0], r1[1])
            r2 = await A.evaluate("async a=>{const O=window.__online, e=await O._emit('deal',{act:'offer',pid:a[0],fee:a[1].hi*10,wage:a[1].wLo,sellon:0,loan:0,swap:null}); const E=O.econ(Date.now()); return [!!E.mk.deals[e.id], E.mk.notes[e.id]||'']}", [pid, fair])
            ok("laundering offer (10x ceiling) refused", not r2[0], r2[1])
            r3 = await A.evaluate("async a=>{const O=window.__online, e=await O._emit('deal',{act:'offer',pid:a[0],fee:a[1].fee,wage:a[1].wHi*2,sellon:0,loan:0,swap:null}); const E=O.econ(Date.now()); return [!!E.mk.deals[e.id], E.mk.notes[e.id]||'']}", [pid, fair])
            ok("silly wage refused", not r3[0], r3[1])
            r4 = await A.evaluate("async a=>{const O=window.__online, e=await O._emit('deal',{act:'offer',pid:a[0],fee:a[1].fee,wage:O.econ(Date.now()).wage[a[0]],sellon:0,loan:0,swap:null}); const E=O.econ(Date.now()); return [!!E.mk.deals[e.id] && E.mk.deals[e.id].status, e.id]}", [pid, fair])
            ok("fair offer is open", r4[0] == "open", str(r4[0]))
            await B.wait_for_timeout(1500)
            r5 = await B.evaluate("async id=>{const O=window.__online, e=await O._emit('deal',{act:'counter',ref:id,fee:1,wage:1,sellon:0,loan:0,swap:null}); const E=O.econ(Date.now()); return [E.mk.deals[id].terms.fee, E.mk.notes[e.id]||'']}", r4[1])
            ok("unfair counter refused, terms unchanged", r5[0] == fair["fee"], str(r5))
            r6 = await B.evaluate("async id=>{const O=window.__online; await O._emit('deal',{act:'accept',ref:id}); return O.econ(Date.now()).mk.deals[id].status}", r4[1])
            ok("negotiation completes: accepted", r6 == "done", r6)
            same = await A.evaluate("id=>{const O=window.__online; return O.econ(Date.now()).mk.deals[id].status}", r4[1]); await A.wait_for_timeout(1200)
            same = await A.evaluate("id=>{const O=window.__online; return O.econ(Date.now()).mk.deals[id].status}", r4[1])
            ok("both browsers agree on the deal", same == "done", same)
            # anti-collusion: the player A just bought cannot be sold on (back to B) within 7 days
            r7 = await A.evaluate("async a=>{const O=window.__online, E=O.econ(Date.now()), F=window.Career.fair(E.players[a]); const e=await O._emit('deal',{act:'offer',pid:a,fee:F.fee,wage:E.wage[a],sellon:0,loan:0,swap:null}); return e.id}", pid)
            await B.wait_for_timeout(1500); await B.evaluate("async a=>{const O=window.__online, E=O.econ(Date.now()), F=window.Career.fair(E.players[a]); await O._emit('deal',{act:'offer',pid:a,fee:F.fee,wage:E.wage[a],sellon:0,loan:0,swap:null});}", pid)
            await A.wait_for_timeout(1500)
            st = await A.evaluate("async a=>{const O=window.__online, E=O.econ(Date.now()), D=Object.values(E.mk.deals).find(D=>D.pid===a&&D.status==='open'&&D.seller===E.owner[a]); if(!D) return ['none','']; await O._emit('deal',{act:'accept',ref:D.oid}); const D2=O.econ(Date.now()).mk.deals[D.oid]; return [D2.status, D2.why]}", pid)
            ok("new signing cannot be flipped back within 7 days", st[0] == "failed" and "7 days" in st[1], str(st))
            # buy from a computer-run club: fixed price, weekly limit of two
            ai = await A.evaluate("""async()=>{const O=window.__online, E=O.econ(Date.now()), me=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira'), cs=[5,6,7]; const out=[];
              for (const k of cs) { const E1=O.econ(Date.now()), pid=E1.squads[k].slice().sort((x,y)=>E1.mk.aiAsk(x)-E1.mk.aiAsk(y))[0], cash0=E1.cash[me], ask=E1.mk.aiAsk(pid); const e=await O._emit('deal',{act:'aibuy',pid}); const E2=O.econ(Date.now()); out.push([E2.owner[pid]===me, cash0-E2.cash[me]===ask, E2.mk.notes[e.id]||'']); } return out;}""")
            ok("buy from a computer-run club at its asking price", ai[0][0] and ai[0][1] and ai[1][0], str(ai[:2]))
            ok("third signing from computer-run clubs in a week refused", not ai[2][0] and "a week" in ai[2][2], ai[2][2])
            # auctions: a buy-now far below the floor is ignored
            n0 = await B.evaluate("()=>Object.keys(window.__online.econ(Date.now()).auctions||{}).length")
            await B.evaluate("async a=>{const O=window.__online, E=O.econ(Date.now()), c=O._world().clubs.map(x=>x.name).indexOf('Sporting Douro'); const id=E.squads[c][1]; await O._emit('list',{pid:id,start:1000,buy:1000});}", pid)
            n1 = await B.evaluate("()=>Object.keys(window.__online.econ(Date.now()).auctions||{}).length")
            ok("dump auction (€1k buy-now) refused", n1 == n0, f"{n0}->{n1}")
            await B.evaluate("async a=>{const O=window.__online, E=O.econ(Date.now()), c=O._world().clubs.map(x=>x.name).indexOf('Sporting Douro'); const id=E.squads[c][1], F=window.Career.fair(E.players[id]); await O._emit('list',{pid:id,start:F.fee,buy:F.fee*2});}", pid)
            n2 = await B.evaluate("()=>Object.keys(window.__online.econ(Date.now()).auctions||{}).length")
            ok("fair auction opens", n2 == n0 + 1, f"{n0}->{n2}")
            await A.evaluate("()=>window.__online._emit('chat',{text:'@Rui fancy a friendly?'})"); await A.wait_for_timeout(16000); await A.evaluate("()=>window.__online._emit('chat',{text:'after the pause'})"); await A.wait_for_timeout(1200)
            ok("chat works again after the burst", "after the pause" in await B.evaluate("()=>window.__online._chat().join('|')"))
            # chat flood: 8 messages at once, only 5 land; a repeat is dropped
            for k in range(8): await A.evaluate("k=>window.__online._emit('chat',{text:'spam '+k})", k)
            await A.evaluate("()=>window.__online._emit('chat',{text:'spam 0'})"); await A.wait_for_timeout(1500)
            L = await B.evaluate("()=>window.__online._chat()")
            ok("flood control keeps 5 of the burst and drops the repeat", len([x for x in L if x != 'after the pause']) == 5 and L.count('spam 0') == 1, str(L))
            if "--shots" in sys.argv:
                await B.set_viewport_size({"width": 390, "height": 844}); await B.evaluate("()=>window.FMSoc.lobby()"); await B.wait_for_timeout(800); await B.screenshot(path="/tmp/chat390.png")
                await A.evaluate("()=>{const b=document.createElement('button'); b.dataset.o='mkoffer'; b.dataset.pid=String(window.__online.econ(Date.now()).squads[window.__online._world().clubs.map(x=>x.name).indexOf('Sporting Douro')][2]); b.id='tmpo'; document.querySelector('.front').appendChild(b);}"); await A.click("#tmpo"); await A.wait_for_timeout(800); await A.screenshot(path="/tmp/offer.png")
            await b.close()
            errs = [e for e in errs if "track is not a function" not in e]; ok("no page errors", not errs, "; ".join(errs[:3]))
    finally: srv.kill()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
