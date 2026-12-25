# Transfer talks, bids, one-to-one work, building specialities, the last question to the press, four weeks of money, one player's instructions: through the buttons.
import asyncio, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _open import game
R = []; OUT = os.environ.get("OUT", "/tmp/v/a")
def ok(n, c, x=""): R.append(bool(c)); print("PASS" if c else "FAIL", n, x, flush=True)
async def main():
    async with game(1600, 900, now="2026,11,26,14,0", init=["window.__stRand=()=>0"]) as g:
        a = g.A; await a.wait_for_timeout(5000)
        for t in ("^Skip$", "^Go to my office"): await a.evaluate("r=>{const b=[...document.querySelectorAll('button')].filter(e=>e.offsetParent).find(e=>new RegExp(r).test(e.textContent.trim())); b&&b.click()}", t); await a.wait_for_timeout(1500)
        E = "const X=FMFeatX,E=X.econ(X.now()),c=X.myClub();"
        async def ev(js, arg=None): return await a.evaluate("(p)=>{" + E + js + "}", arg)
        async def until(f, n=60):
            for _ in range(n):
                if await f(): return
                await a.wait_for_timeout(250)
        async def later(ms): await a.evaluate("ms=>{const d=Date.now;Date.now=()=>d.call(Date)+ms}", ms); await a.wait_for_timeout(900)
        async def setv(k, v): await a.evaluate("([k,v])=>{const i=document.querySelector(`#trm [data-t=${k}]`);i.value=v;i.dispatchEvent(new Event('change',{bubbles:true}))}", [k, v]); await a.wait_for_timeout(120)
        # talks
        pid = await ev("return Object.keys(E.players).map(Number).filter(id=>E.owner[id]>=0&&E.owner[id]!==c&&!E.mk.aiWhy(id,c,X.now(),1)&&E.mk.ask2(id).ask<200000&&E.mk.ask2(id).ask>90000).sort((a,b)=>X.CR.ovr(E.players[b])-X.CR.ovr(E.players[a]))[0]")
        await g.go("player", 2000, pid=str(pid)); b = a.locator("#front [data-o=trmopen] >> visible=true").first
        if not await b.count(): await a.evaluate("()=>{const b=[...document.querySelectorAll('#front button')].find(e=>/^Actions/.test(e.textContent.trim()));b&&b.click()}"); await a.wait_for_timeout(500)
        ok("the player's page opens talks", await a.locator("[data-o=trmopen]").count() > 0); await g.go("trmopen", 900, pid=str(pid)); await g.shot(OUT + "/D1.png")
        await a.click("#trm [data-tr=send]"); await a.wait_for_timeout(700); ok("the club answers", await a.locator("#trm article.club").count() > 0)
        await setv("fee", int(await ev("return E.mk.ask2(p,c).ask*1.08", pid))); await a.click("#trm [data-tr=set][data-k=parts][data-v='2']"); await g.shot(OUT + "/D2.png"); await a.click("#trm [data-tr=send]"); await a.wait_for_timeout(700)
        await setv("wage", int(await ev("return E.mk.want2(p,c,{role:'rotate',sign:0})", pid))); await a.click("#trm [data-tr=send]"); await a.wait_for_timeout(900); ok("signed", await ev("return E.owner[p]===c", pid)); await g.shot(OUT + "/D3.png"); await a.keyboard.press("Escape"); await a.wait_for_timeout(400)
        # money
        await g.go("finances", 2500); ok("the four-week view shows the second payment", "Payment for" in (await a.evaluate("()=>(document.querySelector('.dpmon')||{}).innerText||''"))); await g.quiet(); await a.evaluate("()=>document.querySelector('.dpmon')&&document.querySelector('.dpmon').scrollIntoView({block:'center'})"); await g.shot(OUT + "/D4.png")
        # who can leave
        await g.go("mtab", 1500, k="talks"); ids = await ev("return E.squads[c].slice(-6)")
        for k in ids[:2]: await a.locator(f"[data-o=trmav][data-pid='{k}'][data-k=sale]").click(); await a.wait_for_timeout(400)
        for k in ids[2:]: await a.evaluate("p=>FMFeatX.emit('deal',{act:'avail',pid:p,k:'sale'})", k)
        # one-to-one work
        await g.go("training", 2000); await g.quiet(); await a.click("[data-o=dpprog][data-k=open] >> visible=true"); await a.wait_for_timeout(400); await a.evaluate("()=>document.querySelector('.dpprog').scrollIntoView({block:'center'})"); await g.shot(OUT + "/D5.png"); await a.click("[data-o=dpprog][data-k=save]"); await a.wait_for_timeout(700); ok("a programme starts", await ev("return Object.keys(E.prog1(c)).length") == 1)
        await a.evaluate("()=>FMFeatX.emit('econ',{act:'build',fac:'scouting',fund:'loan'})"); q0 = await ev("const id=Object.keys(E.prog1(c))[0];return [id,E.players[id].a[E.prog1(c)[id].a]]")
        await later(864e5 * 1.3); await a.evaluate("()=>FMFeatX.emit('econ',{act:'build',fac:'scouting',fund:'loan'})"); await later(864e5 * 2.2)
        ok("he improves a little every day", (await ev("return E.players[p].a[E.prog1(c)[p].a]", q0[0])) > q0[1], str(q0)); await g.go("training", 1500); await a.evaluate("()=>document.querySelector('.dpprog').scrollIntoView({block:'center'})"); await g.shot(OUT + "/D6.png")
        await g.go("grounds", 3000); await g.go("grsel", 1500, k="scouting"); n = await a.locator("[data-o=dpspec]").count(); ok("a level 2 building offers two specialities", n == 2, str(n) + " level " + str(await ev("return E.fac[c].scouting"))); await a.evaluate("()=>{const e=document.querySelector('.dpspec');e&&e.scrollIntoView({block:'center'})}"); await g.shot(OUT + "/D7.png")
        if n: a0 = await ev("const id=Object.keys(E.players).map(Number).find(id=>E.owner[id]>=0&&E.owner[id]!==c);return [id,E.mk.ask2(id,c).ask]"); await a.click("[data-o=dpspec][data-v=deal]"); await until(lambda: ev("return E.mk.ask2(p[0],c).ask<p[1]", a0)); ok("negotiators bring the price down", (await ev("return E.mk.ask2(p,c).ask", a0[0])) < a0[1])
        # bids
        nb = await ev("return Object.values(E.mk.bids).filter(b=>b.club===c&&b.status==='open'&&b.exp>X.now()).length"); await g.go("mtab", 1500, k="talks"); await g.shot(OUT + "/D8.png"); ok("bids are on the table", nb > 0, nb)
        if nb: cash = await ev("return E.cash[c]"); await a.locator("[data-o=trmbid][data-k=yes]").first.click(); await a.wait_for_timeout(900); ok("one click sells him", (await ev("return E.cash[c]")) > cash)
        # one player's instructions
        await g.go("sheet", 2000); await a.locator("[data-o=rolepick][data-i='9']").first.click(); await a.wait_for_timeout(500); await a.locator("[data-o=ordset][data-v=S]").first.click(); await a.locator("[data-o=ordset][data-v=F]").first.click(); await a.wait_for_timeout(400); await a.evaluate("()=>document.querySelector('.tqord').scrollIntoView({block:'end'})"); await g.shot(OUT + "/D9.png"); await a.locator("[data-o=savesheet] >> visible=true").first.click(); await a.wait_for_timeout(1200)
        ok("instructions are saved with the team sheet", "SF" == await a.evaluate("()=>{const X=FMFeatX,p=(X.S().plans[X.myClub()]||[]).slice(-1)[0];return p&&p.tactic.orders&&p.tactic.orders[9]}"))
        # the press
        await a.evaluate("""async()=>{const X=FMFeatX,c=X.myClub(),E=X.econ(X.now()),M=Object.values(X.S().matches).filter(M=>M.round>=0&&!M.ct&&(M.h===c||M.a===c)).sort((a,b)=>a.kickoff-b.kickoff)[0];window.__M=M.mid;const d=Date.now,ms=Math.max(0,M.kickoff+30*6e4-X.now());Date.now=()=>d.call(Date)+ms;const st=[M.h,M.a].flatMap((k,t)=>E.squads[k].slice(0,11).map((p,i)=>[p,t,i===9&&t===(M.h===c?0:1)?2:0,0,i===9?82:66]));await X.emit('result',{mid:M.mid,score:M.h===c?[2,1]:[1,2],hash:1,st})}"""); await a.wait_for_timeout(1500)
        due = await ev("return !!E.pressDue(c)"); ok("the press waits after the match", due)
        if due:
            await g.go("presser", 2500); await a.keyboard.press("s"); await a.wait_for_timeout(600)
            if not await a.locator("#prs .prs-more").count(): await a.evaluate("()=>{const b=document.querySelector('#prs [data-p=skip]');b&&b.click()}"); await a.wait_for_timeout(900)
            nx = await a.locator("#prs [data-p=x]").count(); ok("one more thing: at least three ways to end it", nx >= 3, nx); 
            if nx: await a.locator("#prs [data-p=x][data-v=vow]").click(); await g.shot(OUT + "/D10.png"); await a.click("#prs [data-p=send]"); await a.wait_for_timeout(2500); ok("the promise is on the record", await ev("return !!E.vow(c)"))
        ok("no page errors", not g.errs, str(g.errs[:3]))
    print(sum(R), "/", len(R)); sys.exit(0 if all(R) else 1)
asyncio.run(main())
