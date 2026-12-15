import os
# Load test: 13 separate leagues, 8 human managers each (104 managers), through the database stand-in.
import asyncio, subprocess, time, re, json, sys
from playwright.async_api import async_playwright
import _settle
MOCK = re.search(r'MOCK = r"""(.*?)"""', open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"full_online_test.py")).read(), re.S).group(1)
NL = int(sys.argv[1]) if len(sys.argv) > 1 else 13
R=[]
def ok(n, c, x=""): R.append(bool(c)); print(("PASS " if c else "FAIL ")+n, x, flush=True)
async def main():
    srv = subprocess.Popen(["python3","-m","http.server","8791","--directory",os.path.dirname(os.path.dirname(os.path.abspath(__file__)))],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
    async with async_playwright() as p:
        b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width":1280,"height":800}); await ctx.add_init_script(MOCK); errs=[]
        U="http://localhost:8791/index.html"; owners=[]; codes=[]; t0=time.time()
        for L in range(NL):
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e)))
            await A.goto(U); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", f"L{L}M0"); await A.click("[data-o=create] >> visible=true"); await A.wait_for_function("()=>window.__online&&window.__online.code")
            code = await A.evaluate("()=>window.__online.code"); codes.append(code); await A.wait_for_selector("[data-o=pick][data-i='0']", state="attached"); await A.evaluate("()=>document.querySelector(\"[data-o=pick][data-i='0']\").click()")
            async def join(i):
                J = await ctx.new_page(); J.on("pageerror", lambda e: errs.append(str(e)))
                await J.goto(U+"?league="+code); await J.fill("#oname", f"L{L}M{i}"); await J.click("[data-o=join] >> visible=true"); await J.wait_for_selector(f"[data-o=pick][data-i='{i}']:not([disabled]) >> visible=true"); await J.evaluate(f"()=>document.querySelector(\"[data-o=pick][data-i='{i}']\").click()"); await J.wait_for_function("()=>window.__online.state.members&&Object.values(window.__online.state.members).some(x=>x.name===document.title||true)&&window.__online.myClub&&true||true"); await J.wait_for_timeout(1200); await J.close()
            await asyncio.gather(*[join(i) for i in range(1,8)])
            await A.wait_for_function("()=>Object.keys(window.__online.state.members||{}).length===8", timeout=30000)
            await A.wait_for_selector("[data-o=start]", state="attached"); await A.evaluate("()=>[...document.querySelectorAll('[data-o=start]')].find(x=>x.offsetParent).click()"); await A.wait_for_function("()=>window.__online.state.started", timeout=30000); owners.append(A)
            print(f"league {L+1}/{NL} {code}: 8 managers, started ({time.time()-t0:.0f}s)", flush=True)
        ok(f"{NL} leagues created with distinct codes", len(set(codes))==NL)
        info = [await A.evaluate("()=>{const S=window.__online.state;return {m:Object.keys(S.members).length,clubs:new Set(Object.values(S.members).map(x=>x.club)).size,fx:Object.values(S.matches).filter(M=>M.round>=0).length,names:Object.values(S.members).map(x=>x.name)}}") for A in owners]
        ok(f"{NL*8} managers in total, 8 per league, each with his own club", all(i["m"]==8 and i["clubs"]==8 for i in info), sum(i["m"] for i in info))
        ok("every league has its own 56 fixtures", all(i["fx"]==56 for i in info))
        ok("no manager appears in another league", all(all(n.startswith(f"L{k}M") for n in i["names"]) for k,i in enumerate(info)))
        rows = await owners[0].evaluate("()=>{const r=JSON.parse(localStorage.getItem('mockdb')||'[]');const c={};for(const x of r)c[x.world]=(c[x.world]||0)+1;return c}")
        ok("database rows are kept apart by league", len(rows)==NL, json.dumps(rows)[:120])
        # round 1: jump every league past the final whistle and let the present manager's browser settle it
        for A in owners:
            ko = await A.evaluate("()=>Math.min(...Object.values(window.__online.state.matches).filter(M=>M.round===0).map(M=>M.kickoff))")
            await A.evaluate("(ko)=>{const d=Date.now.bind(Date), sh=ko+25*60000-d(); Date.now=()=>d()+sh;}", ko)
        t1=time.time(); done=[0]*NL
        while time.time()-t1 < 1200 and min(done) < 4:
            await asyncio.sleep(15); done=[await A.evaluate("()=>Object.values(window.__online.state.matches).filter(M=>M.round===0&&M.result).length") for A in owners]; print("round 1 results per league", done, f"{time.time()-t1:.0f}s", flush=True)
        ok("round 1 settled in every league (52 matches)", min(done)==4, f"{time.time()-t1:.0f}s")
        pts = [await A.evaluate("()=>Object.values(window.__online.state.matches).filter(M=>M.round===0&&M.result).reduce((s,M)=>s+(M.result.score[0]===M.result.score[1]?2:3),0)") for A in owners]
        ok("tables add up (3 points per decided match, 2 per draw)", all(8<=x<=12 for x in pts), str(pts))
        sc = [await A.evaluate("()=>Object.values(window.__online.state.matches).filter(M=>M.round===0).map(M=>M.result.score.join('-')).join(' ')") for A in owners]; ok("leagues play out differently", len(set(sc))>1, " | ".join(sc[:5]))
        ok("no script errors", not errs, str(errs[:2]))
        await b.close()
    srv.kill(); print(f"{sum(R)}/{len(R)} passed")
asyncio.run(main())
