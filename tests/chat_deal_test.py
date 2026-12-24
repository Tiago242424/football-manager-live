# Deals in chat: two managers propose, counter and accept a transfer inside a DM thread; refusals (fair band, buy-back, cash) and 24 h expiry; AI clubs answer from their asking price.
# Also the chat audit: DM order, no duplicates, unread counts, refused messages shown. Clock: 17 Dec 2026 13:00 UTC (market integrity on). Ports 9821-9830.
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,k=Date.UTC(2026,11,17,13,0)-%d; window.__stRand=()=>0; window.__adv=0; Date.now=()=>d()+k+window.__adv;})();" % int(time.time() * 1000)
SHOTS = "--shots" in sys.argv; OUT = "/tmp/chatdeal"
from playwright.async_api import async_playwright
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
E = "const O=window.__online,E=O.econ(Date.now()),W=O._world().clubs.map(x=>x.name),A=W.indexOf('Atlético Ribeira'),B=W.indexOf('Sporting Douro');"
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].isdigit() else "9822"; os.makedirs(OUT, exist_ok=True)
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1470, "height": 900}); errs = []
            for s in (MOCK, PIN, SHIFT): await ctx.add_init_script(s)
            async def page():
                pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.set_default_timeout(60000); return pg
            PA = await page(); PB = await page(); url = f"http://localhost:{port}/index.html"
            for pg, n, cn in ((PA, "Tiago", "Atlético Ribeira"), (PB, "Rui", "Sporting Douro")):
                await pg.goto(url); await pg.click("[data-o=open] >> visible=true"); await pg.fill("#oname", n); await pg.click("[data-o=play] >> visible=true"); await pg.wait_for_timeout(2500)
                await pg.fill("#lbcname", cn); await pg.click("[data-o=mkclub]"); await pg.wait_for_function(f"()=>window.__online._world().clubs.some(x=>x.name==='{cn}')", timeout=20000)
            await PA.wait_for_timeout(1500)
            uA = await PA.evaluate("()=>sessionStorage.getItem('fml-uid')"); uB = await PB.evaluate("()=>sessionStorage.getItem('fml-uid')")
            go = lambda pg, o, ds: pg.evaluate("a=>window.FMMk.click(a[0],{dataset:a[1],disabled:false})", [o, ds])
            # ---- chat audit: order, duplicates, unread, flood refusal shown ----
            await PA.evaluate("async u=>{const O=window.__online; for (const t of ['one','two','three']) await O._emit('dm',{to:u,text:t});}", uB); await PB.wait_for_timeout(1200)
            r = await PB.evaluate("()=>(window.__online.state.dms||[]).map(m=>m.text).join(',')")
            ok("DMs arrive once, in order, on the other device", r == "one,two,three", r)
            ok("unread count on B is 3", await PB.evaluate("()=>window.FMMk.badge()") == 3)
            await go(PB, "mkdm", {"u": uA}); await PB.wait_for_timeout(300)
            ok("opening the thread clears unread", await PB.evaluate("()=>window.FMMk.badge()") == 0)
            await go(PA, "mkdm", {"u": uB}); await PA.wait_for_timeout(300)
            await PA.fill("#mkdmin", "one"); await PA.click("[data-o=mkdmsend]"); await PA.wait_for_timeout(20)
            ok("own message shows at once while sending", await PA.locator(".mkm.me.pend").count() == 1)
            await PA.wait_for_timeout(1200)
            ok("a repeated message is refused and kept in the box", await PA.input_value("#mkdmin") == "one" and await PA.evaluate("()=>document.body.innerText.includes('Message not sent')"))
            # ---- picker ----
            await PA.fill("#mkdmin", ""); await PA.click("[data-o=mkpick]"); await PA.wait_for_timeout(500)
            n0 = await PA.locator(".mkpc").count(); ok("+ Transfer opens the picker with their squad as cards", n0 >= 16 and await PA.locator(".mkpick").count() == 1, str(n0))
            await PA.click("[data-o=mkpkpos][data-k=DEF]"); await PA.wait_for_timeout(300)
            pos = await PA.evaluate("()=>{const O=window.__online,E=O.econ(Date.now()); return [...document.querySelectorAll('.mkpc [data-pid]')].map(x=>E.players[+x.dataset.pid].pos)}")
            ok("position filter keeps defenders only", pos and all(p in ("CB", "LB", "RB", "DC", "DL", "DR", "WB", "LWB", "RWB", "FB") for p in pos), str(pos[:6]))
            await PA.click("[data-o=mkpkpos][data-k=ALL]"); await PA.wait_for_timeout(300)
            nm = await PA.evaluate("()=>{const O=window.__online,E=O.econ(Date.now()); return E.players[+document.querySelector('.mkpc [data-pid]').dataset.pid].name}")
            await PA.fill("#mkpkq", nm.split(" ")[-1]); await PA.wait_for_timeout(200)
            ok("search narrows the cards", 1 <= await PA.locator(".mkpc").count() < n0)
            await PA.fill("#mkpkq", ""); await PA.evaluate("()=>window.FMMk.pkq('')")
            pid = await PA.evaluate(f"()=>{{{E} return E.squads[B].slice().sort((x,y)=>window.Career.value(E.players[x])-window.Career.value(E.players[y]))[3]}}")
            await PA.click(f".mkpc [data-pid='{pid}']"); await PA.wait_for_timeout(300)
            ok("picking a player shows terms and the fair-price bar", await PA.locator("#mkpkfee").count() == 1 and await PA.locator(".mkpick .mkfair").count() == 1)
            if SHOTS: await PA.screenshot(path=f"{OUT}/picker-1470.png")
            cash0 = await PA.evaluate(f"()=>{{{E} return [E.cash[A],E.cash[B]]}}")
            F = await PA.evaluate(f"a=>window.Career.fair(window.__online.econ(Date.now()).players[a])", pid)
            await PA.fill("#mkpkfee", str(F["fee"])); await PA.click("[data-o=mkpksend]"); await PA.wait_for_timeout(1200)
            D = await PA.evaluate(f"a=>{{{E} const D=Object.values(E.mk.deals).find(D=>D.pid===a&&D.status==='open'); return D&&[D.chat,D.exp-D.at,D.buyer===A,D.seller===B,D.terms.fee]}}", pid)
            ok("proposal posted as a chat deal, 24 h expiry, A buys from B", D and D[0] == 1 and D[1] == 24 * 3600e3 and D[2] and D[3] and D[4] == F["fee"], str(D))
            ok("deal card in A's thread", await PA.locator(".mkmsgs .mkchat").count() == 1 and await PA.locator(".mkmsgs .mksys").count() >= 1)
            await go(PB, "mkdm", {"u": uA}); await PB.wait_for_timeout(500)
            if 0: print("DBG", await PB.evaluate(f"()=>{{{E} return [O.state.raw.filter(e=>e.type==='deal').length, JSON.parse(localStorage.getItem('mockdb')).filter(r=>r.data.type==='deal').length, A,B,JSON.stringify(Object.values(E.mk.deals).map(D=>[D.buyer,D.seller,D.status])), O.state.members[O.uid||'']&&1, JSON.stringify(Object.values(O.state.members).map(m=>m.club))]}}"), await PB.evaluate("()=>document.getElementById('front').dataset.screen"))
            ok("B sees Accept / Decline / Counter on the card", await PB.locator(".mkchat.turn [data-o=mkacc]").count() == 1 and await PB.locator(".mkchat.turn [data-o=mkrej]").count() == 1 and await PB.locator(".mkchat.turn [data-o=mkctr]").count() == 1)
            if SHOTS: await PB.screenshot(path=f"{OUT}/dealcard-1470.png")
            await PB.click(".mkchat.turn [data-o=mkctr]"); await PB.wait_for_timeout(400)
            ok("Counter opens the picker prefilled", await PB.input_value("#mkpkfee") == str(F["fee"]))
            fee2 = int(round(F["fee"] * 1.2 / 1000) * 1000); await PB.fill("#mkpkfee", str(fee2)); await PB.click("[data-o=mkpksend]"); await PB.wait_for_timeout(1200)
            D = await PA.evaluate(f"a=>{{{E} const D=Object.values(E.mk.deals).find(D=>D.pid===a&&D.status==='open'); return D&&[D.by===B,D.terms.fee,D.hist.length]}}", pid)
            ok("counter lands on A's device", D and D[0] and D[1] == fee2 and D[2] == 2, str(D))
            await go(PA, "mkdm", {"u": uB}); await PA.wait_for_timeout(400)
            await PA.click(".mkchat.turn [data-o=mkacc]"); await PA.wait_for_timeout(1500)
            ra = await PA.evaluate(f"a=>{{{E} const D=Object.values(E.mk.deals).find(D=>D.pid===a); return [D.status,E.owner[a]===A,E.cash[A],E.cash[B],E.log.filter(x=>x.pid===a&&x.kind==='deal').length]}}", pid)
            rb = await PB.evaluate(f"a=>{{{E} const D=Object.values(E.mk.deals).find(D=>D.pid===a); return [D.status,E.owner[a]===A,E.cash[A],E.cash[B],E.log.filter(x=>x.pid===a&&x.kind==='deal').length]}}", pid)
            ok("accepted: player moved, fee paid, ledger entry", ra[0] == "done" and ra[1] and cash0[0] - ra[2] >= fee2 * 0.99 and ra[4] == 1, str(ra))
            ok("both devices agree on squads, cash and ledger", ra == rb, f"{ra} {rb}")
            ok("thread shows the deal history", await PA.locator(".mkmsgs .mksys").count() >= 3 and await PA.locator(".mkchat.st-done").count() == 1)
            if SHOTS: await PA.screenshot(path=f"{OUT}/accepted-1470.png")
            # ---- refusals ----
            r = await PA.evaluate(f"async a=>{{{E} const F=window.Career.fair(E.players[a]); const e=await O._emit('deal',{{act:'offer',chat:1,pid:a,fee:F.hi*2,wage:E.wage[a],loan:0,swap:null}}); const E2=O.econ(Date.now()); return [!!E2.mk.deals[e.id], E2.mk.notes[e.id]||'']}}", await PA.evaluate(f"()=>{{{E} return E.squads[B][0]}}"))
            ok("over the fair band: refused with the reason", not r[0] and "at most" in r[1], r[1])
            oid = await PB.evaluate(f"async a=>{{{E} const e=await O._emit('deal',{{act:'offer',chat:1,pid:a,fee:window.Career.fair(E.players[a]).fee,wage:E.wage[a],loan:0,swap:null}}); return e.id}}", pid)
            await PA.wait_for_timeout(1000); await PA.evaluate("async id=>{await window.__online._emit('deal',{act:'accept',ref:id})}", oid); await PA.wait_for_timeout(300)
            r = await PA.evaluate(f"id=>{{{E} const D=E.mk.deals[id]; return [D.status,D.why]}}", oid)
            ok("buy-back within 7 days refused on accept, with the reason", r[0] == "failed" and "7 days" in r[1], str(r))
            await go(PB, "mkdm", {"u": uA}); await PB.wait_for_timeout(400)
            ok("refused card shows why", "7 days" in (await PB.locator(".mkchat.st-failed .mkwhy").first.inner_text()))
            big = await PA.evaluate(f"()=>{{{E} const c=E.cash[A]; const L=E.squads[B].map(i=>[i,window.Career.fair(E.players[i])]).filter(x=>x[1].hi>c).sort((a,b)=>a[1].hi-b[1].hi); return L.length?[L[0][0],Math.max(L[0][1].lo,Math.ceil((c+1)/1000)*1000)]:null}}")
            if big:
                oid = await PA.evaluate(f"async a=>{{{E} const e=await O._emit('deal',{{act:'offer',chat:1,pid:a[0],fee:a[1],wage:E.wage[a[0]],loan:0,swap:null}}); return e.id}}", big)
                await PB.wait_for_timeout(1000); await PB.evaluate("async id=>{await window.__online._emit('deal',{act:'accept',ref:id})}", oid)
                r = await PB.evaluate(f"id=>{{{E} const D=E.mk.deals[id]; return [D.status,D.why]}}", oid)
                ok("no cash: refused on accept, with the reason", r[0] == "failed" and "bank" in r[1], str(r))
            else: ok("no cash case (no player above A's cash)", False)
            # ---- sell from my squad, decline ----
            sp = await PB.evaluate(f"()=>{{{E} return E.squads[B][2]}}")
            oid = await PB.evaluate(f"async a=>{{{E} const e=await O._emit('deal',{{act:'offer',chat:1,sell:1,to:A,pid:a,fee:window.Career.fair(E.players[a]).fee,wage:E.wage[a],loan:0,swap:null}}); const D=O.econ(Date.now()).mk.deals[e.id]; return D?[e.id,D.buyer===A,D.seller===B]:[e.id,0,0]}}", sp)
            ok("Sell: B offers his own player to A", oid[1] and oid[2], str(oid))
            await PA.wait_for_timeout(1000); await PA.evaluate("async id=>{await window.__online._emit('deal',{act:'reject',ref:id})}", oid[0]); await PB.wait_for_timeout(1000)
            ok("Decline closes it on both devices", await PB.evaluate(f"id=>window.__online.econ(Date.now()).mk.deals[id].status", oid[0]) == "rejected")
            # ---- swap via the picker (B's player for mine, they pay) ----
            await go(PA, "mkdm", {"u": uB}); await PA.click("[data-o=mkpick]"); await PA.click("[data-o=mkpkmode][data-k=swap]"); await PA.wait_for_timeout(300)
            await PA.locator(".mkpc [data-pid]").nth(5).click(); await PA.wait_for_timeout(200); await PA.locator(".mkpc [data-pid]").nth(5).click(); await PA.wait_for_timeout(300)
            ok("Swap: both players picked, fee prefilled from the value gap", await PA.locator(".mkpksum .mkx").count() == 1)
            await PA.click("[data-o=mkpksend]"); await PA.wait_for_timeout(1200)
            sw = await PA.evaluate(f"()=>{{{E} const D=Object.values(E.mk.deals).filter(D=>D.chat&&D.terms.swap!=null).pop(); return D?[D.status,D.by===A]:null}}")
            ok("Swap proposal posted (or refused with a shown reason)", (sw and sw[0] == "open") or await PA.evaluate("()=>document.body.innerText.includes('Refused')"), str(sw))
            # ---- expiry ----
            oid = await PA.evaluate(f"async a=>{{{E} const e=await O._emit('deal',{{act:'offer',chat:1,pid:a,fee:window.Career.fair(E.players[a]).fee,wage:E.wage[a],loan:0,swap:null}}); return e.id}}", await PA.evaluate(f"()=>{{{E} return E.squads[B][6]}}"))
            await PA.wait_for_timeout(800)
            for pg in (PA, PB): await pg.evaluate("()=>{window.__adv+=25*3600e3}")
            r = [await pg.evaluate("id=>{const D=window.__online.econ(Date.now()).mk.deals[id]; return [D.status, D.hist.slice(-1)[0].act]}", oid) for pg in (PA, PB)]
            ok("after 24 h the deal is expired in the log on both devices", r[0] == r[1] == ["expired", "expire"], str(r))
            r = await PB.evaluate("async id=>{const O=window.__online; const e=await O._emit('deal',{act:'accept',ref:id}); return O.econ(Date.now()).mk.notes[e.id]||''}", oid)
            ok("accepting an expired deal is refused", "Too late" in r, r)
            # ---- AI club ----
            ai = await PA.evaluate(f"()=>{{{E} const ai=W.map((_,i)=>i).find(i=>i!==A&&i!==B&&!Object.values(O.state.members).some(m=>m.club===i)&&E.squads[i].length>17); const id=E.squads[ai].slice().sort((x,y)=>E.mk.aiAsk(x)-E.mk.aiAsk(y))[0]; return [ai,id,E.mk.aiAsk(id),E.cash[A]]}}")
            await go(PA, "mkbid", {"pid": str(ai[1])}); await PA.wait_for_timeout(400)
            ok("Bid shortcut on an AI player opens the picker with him selected", await PA.locator("#mkpkfee").count() == 1 and await PA.locator(".mkpc.on").count() == 1)
            await PA.fill("#mkpkfee", str(int(ai[2] * 0.3))); await PA.click("[data-o=mkpksend]"); await PA.wait_for_timeout(500)
            ok("AI declines a low bid", "far below" in await PA.locator(".mkmsgs").inner_text())
            await PA.click("[data-o=mkpick]"); await PA.click(f".mkpc [data-pid='{ai[1]}']"); await PA.fill("#mkpkfee", str(int(ai[2] * 0.8))); await PA.click("[data-o=mkpksend]"); await PA.wait_for_timeout(500)
            ok("AI counters at its asking price", await PA.locator("[data-o=mkaiacc]").count() == 1)
            await PA.click("[data-o=mkaiacc]"); await PA.wait_for_timeout(1500)
            r = await PA.evaluate(f"a=>{{{E} return [E.owner[a]===A, E.mk.notes]}}", ai[1])
            ok("accepting the AI counter signs him (or shows why not)", r[0] or "fell through" in await PA.locator(".mkmsgs").inner_text(), str(r[0]))
            if SHOTS:
                for pg, nm in ((PA, "accepted"), (PB, "dealcard")):
                    await pg.set_viewport_size({"width": 390, "height": 844}); await go(pg, "mkdm", {"u": uB if pg is PA else uA}); await pg.wait_for_timeout(600); await pg.screenshot(path=f"{OUT}/{nm}-390.png")
                await go(PA, "mkpick", {}); await PA.wait_for_timeout(500); await PA.click(".mkpc [data-pid] >> nth=2"); await PA.wait_for_timeout(400); await PA.screenshot(path=f"{OUT}/picker-390.png")
            errs2 = [e for e in errs if "track is not a function" not in e]; ok("no page errors", not errs2, "; ".join(errs2[:3]))
            await b.close()
    finally: srv.kill()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
