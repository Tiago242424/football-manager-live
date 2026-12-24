# ECO2 market UI (FMMx): sealed-bid sheet with the next clearing time and countdown, only your own bid shown, winner + second price after
# clearing; release-clause confirm sheet with fee, levy, wages and refusal reasons; "Bid" on transfer rows opens the chat picker; the
# "Where the money goes" panel and levy lines in the finances ledger. Clock: 22 Dec 2026 09:00 UTC (ECO2 on). Ports 9861-9870.
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,k=Date.UTC(2026,11,22,9,0)-%d; window.__stRand=()=>0; window.__adv=0; Date.now=()=>d()+k+window.__adv;})();" % int(time.time() * 1000)
SHOTS = "--shots" in sys.argv; OUT = os.path.join(ROOT, "shots", "mkt")
from playwright.async_api import async_playwright
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
E = "const O=window.__online,E=O.econ(Date.now()),W=O._world().clubs.map(x=>x.name),A=W.indexOf('Atlético Ribeira');"
CLICK = "o=>{const b=document.createElement('button'); for (const [k,v] of Object.entries(o)) b.dataset[k]=v; document.getElementById('front').appendChild(b); b.click(); b.remove();}"
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1].isdigit() else "9861"; os.makedirs(OUT, exist_ok=True)
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1470, "height": 900}); errs = []
            for s in (MOCK, PIN, SHIFT): await ctx.add_init_script(s)
            PA = await ctx.new_page(); PA.on("pageerror", lambda e: errs.append(str(e))); PA.set_default_timeout(60000)
            await PA.goto(f"http://localhost:{port}/index.html"); await PA.click("[data-o=open] >> visible=true"); await PA.fill("#oname", "Tiago"); await PA.click("[data-o=play] >> visible=true"); await PA.wait_for_timeout(2500)
            await PA.fill("#lbcname", "Atlético Ribeira"); await PA.click("[data-o=mkclub]"); await PA.wait_for_function("()=>window.__online._world().clubs.some(x=>x.name==='Atlético Ribeira')", timeout=20000); await PA.wait_for_timeout(1500)
            click = lambda o: PA.evaluate(CLICK, o)
            for k in ("skip", "done"):
                if await PA.locator("#rvl [data-rv=%s]" % k).count(): await PA.click("#rvl [data-rv=%s]" % k); await PA.wait_for_timeout(800)
            # ---- sealed bid on a free agent ----
            fa = await PA.evaluate(f"()=>{{{E} const L=Object.values(E.players).filter(p=>E.owner[p.id]===-1).sort((a,b)=>window.Career.wage(a)-window.Career.wage(b)); return [L[0].id, window.Career.wage(L[0])]}}")
            await click({"o": "bid", "pid": str(fa[0]), "amt": str(fa[1])}); await PA.wait_for_timeout(400)
            ok("Start wage auction after ECO2 opens the sealed-bid sheet", await PA.locator(".mxsheet").count() == 1)
            txt = await PA.locator(".mxsheet").inner_text()
            ok("the sheet shows the Lisbon clearing time, a countdown and the cost lines", "Lisbon" in txt and await PA.locator(".mxsheet [data-mxcd]").count() == 1 and "Agent commission" in txt and "12% levy" in txt and "Wage cap" in txt and "Luxury tax" in txt, txt[:160])
            await PA.fill("#mxamt", str(fa[1] - 1)); await PA.wait_for_timeout(100)
            ok("a bid under the asking wage is refused with a reason", await PA.locator(".mxsheet [data-mx=yes]").is_disabled() and "asking wage" in await PA.locator(".mxwhy").inner_text())
            if SHOTS: await PA.screenshot(path=f"{OUT}/sealed-sheet-1470.png")
            amt = fa[1] + 2000; await PA.fill("#mxamt", str(amt)); await PA.wait_for_timeout(100); await PA.click(".mxsheet [data-mx=yes]"); await PA.wait_for_timeout(1200)
            r = await PA.evaluate(f"()=>{{{E} const a=Object.values(E.auctions).find(x=>x.pid==={fa[0]}); return a?[a.sealed,a.bids.length,a.bids[0].amount,a.aid,a.ends]:null}}")
            ok("the bid is in a sealed auction", r and r[0] and r[2] == amt, str(r)); aid = r[3]
            # a rival's higher bid (as the log would carry it) must not show in the UI
            await PA.evaluate(f"()=>{{{E} const a=E.auctions['{aid}']; a.bids.push({{club:(A+1)%W.length, amount:{amt + 7777}, at:Date.now()}});}}")
            await click({"o": "market"}); await click({"o": "mtab", "k": "auctions"}); await PA.wait_for_timeout(500)
            row = await PA.locator(".mklist").inner_text()
            ok("auction row: Sealed, clears time, your bid, never another bid", "Sealed" in row and "Your bid" in row and "Lisbon" in row and str(amt + 7777)[:2] + "," + str(amt + 7777)[2:5] not in row, row[:200])
            if SHOTS: await PA.screenshot(path=f"{OUT}/sealed-row-1470.png")
            await PA.evaluate(f"()=>{{window.__adv+= {r[4]} - Date.now() + 60000}}"); await click({"o": "market"}); await click({"o": "mtab", "k": "auctions"}); await PA.wait_for_timeout(500)
            r2 = await PA.evaluate(f"()=>{{{E} const a=E.auctions['{aid}']; return [a.done, a.winner===A, a.price]}}")
            row = await PA.locator(".mklist").inner_text()
            ok("after clearing: winner and second price shown", r2[0] and r2[1] and "won · paid" in row and "second price" in row, str(r2))
            # ---- release clause ----
            cl = await PA.evaluate(f"()=>{{{E} const e2=E.eco2; const L=Object.keys(E.players).map(Number).filter(id=>E.owner[id]>=0&&E.owner[id]!==A&&e2.clauseOf(id)>0&&e2.clauseOf(id)<E.cash[A]&&E.players[id].age<22).sort((x,y)=>e2.clauseOf(x)-e2.clauseOf(y)); return L.length?[L[0],e2.clauseOf(L[0]),E.owner[L[0]]]:null}}")
            ok("an eligible clause player exists", cl is not None, str(cl))
            await click({"o": "player", "pid": str(cl[0])}); await PA.wait_for_timeout(500); await PA.click(".wpact > summary")   # the WLF player page keeps the actions in its Actions menu
            ok("player profile shows Trigger release clause with the price", await PA.locator("[data-o=mxclause]").count() == 1 and "Trigger release clause" in await PA.locator("[data-o=mxclause]").inner_text())
            await PA.click("[data-o=mxclause]"); await PA.wait_for_timeout(300); txt = await PA.locator(".mxsheet").inner_text()
            ok("clause sheet shows fee, levy and wages", "Release clause" in txt and "levy" in txt and "/day" in txt, txt[:120])
            if SHOTS: await PA.screenshot(path=f"{OUT}/clause-sheet-1470.png")
            await PA.click(".mxsheet [data-mx=yes]"); await PA.wait_for_timeout(1200)
            r = await PA.evaluate(f"()=>{{{E} return [E.owner[{cl[0]}]===A, E.ledger.some(x=>x.club==={cl[2]}&&x.kind==='levy'&&x.levy>0)]}}")
            ok("clause paid: he is ours and the seller's ledger has the levy line", r[0] and r[1], str(r))
            cl2 = await PA.evaluate(f"()=>{{{E} const e2=E.eco2; return Object.keys(E.players).map(Number).find(id=>E.owner[id]>=0&&E.owner[id]!==A&&e2.clauseOf(id)>0)}}")
            await click({"o": "player", "pid": str(cl2)}); await PA.wait_for_timeout(400); await PA.click(".wpact > summary")
            ok("a second clause in the week shows a clear refusal", "One release clause a week" in await PA.locator("body").inner_text())
            # ---- transfer auction row Bid opens the chat picker ----
            PB = await ctx.new_page(); PB.set_default_timeout(60000); await PB.goto(f"http://localhost:{port}/index.html"); await PB.click("[data-o=open] >> visible=true"); await PB.fill("#oname", "Rui"); await PB.click("[data-o=play] >> visible=true"); await PB.wait_for_timeout(2500)
            await PB.fill("#lbcname", "Sporting Douro"); await PB.click("[data-o=mkclub]"); await PB.wait_for_function("()=>window.__online._world().clubs.some(x=>x.name==='Sporting Douro')", timeout=20000); await PB.wait_for_timeout(1500)
            await PB.evaluate("async()=>{const O=window.__online,E=O.econ(Date.now()),B=O._world().clubs.map(x=>x.name).indexOf('Sporting Douro'),id=E.squads[B].slice().sort((x,y)=>window.Career.value(E.players[y])-window.Career.value(E.players[x]))[3]; await O._emit('list',{pid:id,start:window.Career.fair(E.players[id]).fee,buy:0});}")
            await PA.wait_for_timeout(2500)
            await click({"o": "market"}); await click({"o": "mtab", "k": "auctions"}); await PA.wait_for_timeout(300)
            ok("transfer auction row has a Bid button for the chat deal", await PA.locator(".mklist [data-o=mkbid]").count() >= 1)
            await PA.click(".mklist [data-o=mkbid] >> nth=0"); await PA.wait_for_timeout(500)
            ok("Bid opens the chat picker with the player selected", await PA.locator(".mkpick").count() == 1 and await PA.locator(".mkpc.on").count() == 1)
            # ---- picker: minimum fee inline, draft kept on re-render, typing ignores match hotkeys ----
            await PA.fill("#mkpkfee", "1000"); await PA.wait_for_timeout(200)
            ok("a below-minimum fee disables the proposal and shows the minimum", await PA.locator(".mkmin").count() == 1 and await PA.locator("[data-o=mkpksend]").is_disabled())
            await PA.fill("#mkpkfee", "987000"); await PA.evaluate("()=>window.FMMk.click('mkpkpos',{dataset:{k:'ALL'},disabled:false})"); await PA.wait_for_timeout(300)
            ok("an unsent fee survives a re-render", await PA.input_value("#mkpkfee") == "987000", await PA.input_value("#mkpkfee"))
            ok("the picker has a sell-on % field", await PA.locator("#mkpkso").count() == 1)
            r = await PA.evaluate("()=>{const i=document.getElementById('mkpkfee'); i.focus(); const e=new KeyboardEvent('keydown',{key:' ',bubbles:true,cancelable:true}); i.dispatchEvent(e); return e.defaultPrevented}")
            ok("space typed in an input is not swallowed by the match hotkeys", r is False)
            # ---- chat deal writes ledger lines for both clubs ----
            r = await PA.evaluate(f"""async()=>{{{E} const B=W.indexOf('Sporting Douro'), id=E.squads[B].find(x=>!Object.values(E.auctions).some(a=>a.pid===x&&!a.done)); const fee=Math.round(Math.max(E.eco2.minFee(id), window.Career.fair(E.players[id]).fee)*1.05); const e=await O._emit('deal',{{act:'offer',chat:1,pid:id,fee,wage:E.wage[id],sellon:10}}); return [e.id,id,B]}}""")
            await PB.evaluate("a=>{window.__adv=a}", await PA.evaluate("()=>window.__adv")); await PB.wait_for_function("ref=>!!window.__online.econ(Date.now()).mk.deals[ref]", arg=r[0], timeout=20000); await PB.evaluate("async ref=>{await window.__online._emit('deal',{act:'accept',ref})}", r[0]); await PA.wait_for_timeout(2000)
            led = await PA.evaluate(f"()=>{{{E} return [E.owner[{r[1]}]===A, E.ledger.some(x=>x.club===A&&/Signed \\(deal\\)/.test(x.why)&&x.amt<0), E.ledger.some(x=>x.club==={r[2]}&&/Sold \\(deal\\)/.test(x.why)&&x.amt>0), E.ledger.some(x=>x.club==={r[2]}&&x.kind==='levy')]}}")
            ok("an accepted chat deal books fee lines for buyer and seller, and the levy line", all(led), str(led))
            # ---- finances ----
            await click({"o": "finances"}); await PA.wait_for_timeout(600); txt = await PA.locator("body").inner_text()
            ok("finances: where the money goes (luxury tax, levy, agent, wage cap)", all(k.lower() in txt.lower() for k in ("Where the money goes", "Luxury tax", "Transfer levy", "Agent commissions", "Wage cap")), txt[:300].replace("\n"," | "))
            if SHOTS: await PA.screenshot(path=f"{OUT}/finances-1470.png")
            errs = [e for e in errs if "wch.track" not in e]   # presence channel of the MOCK with two pages
            ok("no page errors", not errs, "; ".join(errs[:2]))
            await b.close()
    finally: srv.terminate()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
