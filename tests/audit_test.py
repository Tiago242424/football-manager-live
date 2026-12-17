# Feature audit (docs/audit/feature-audit.md): two managers (Tiago, Miguel) in two pages of one browser context on the MOCK backend, five runs
# (four of Ugandali's leagues when the mod folder is given, plus one no-mod world). Each feature is exercised up to five times per run and every
# attempt is recorded as pass/fail in /tmp/audit/run-<k>.json; tools/audit_report.py turns the runs into the table.
# Clock: league made 20 Dec 2026 13:00 UTC (balanced squads on, before the 21 Dec 18:00 economy gate); later steps move past the gate.
# Usage: python3 tests/audit_test.py <run 0-4> [--mod /path/to/ugandali/folder] [port]   (the mod folder is never copied into the repo)
import asyncio, subprocess, time, sys, os, json, socket
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
RUNS = [("ugandali-nat-esp", "La Liga"), ("ugandali-nat-eng", "Premier League"), ("ugandali-nat-ita", "Serie A"), ("ugandali-nat-ger", "Bundesliga"), (None, "No mod")]
K = int(sys.argv[1]); MODDIR = sys.argv[sys.argv.index("--mod") + 1] if "--mod" in sys.argv else None
LG, LNAME = RUNS[K] if MODDIR else (None, "No mod")
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,20,13,0)+%d*3600e3; window.__adv=window.__adv||0; Date.now=()=>T+(d()-b)+window.__adv;})();" % (K * 7)
SHOTS = os.path.join(ROOT, "shots", "audit"); os.makedirs(SHOTS, exist_ok=True); os.makedirs("/tmp/audit", exist_ok=True)
from playwright.async_api import async_playwright
RES = {}; INFO = {"run": K, "league": LNAME}
def rec(feat, okk, note=""):
    r = RES.setdefault(feat, {"pass": 0, "fail": 0, "notes": []}); r["pass" if okk else "fail"] += 1
    if not okk and note: r["notes"].append(str(note)[:300])
    print(("PASS " if okk else "FAIL ") + feat, str(note)[:200], flush=True)
def save():
    json.dump({"info": INFO, "res": RES}, open(f"/tmp/audit/run-{K}.json", "w"), indent=1)
def free_port():
    for p in range(9960, 9990):
        s = socket.socket()
        try: s.bind(("127.0.0.1", p)); s.close(); return str(p)
        except OSError: s.close()
E = "const O=window.__online,E=O.econ(Date.now()),W=O._world(),me=O._S? O.scan.myClub():-1;"
async def main():
    port = next((a for a in sys.argv[2:] if a.isdigit()), None) or free_port()
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1470, "height": 900}); errs = []
            for s in (MOCK, PIN, SHIFT): await ctx.add_init_script(s)
            async def page(n):
                pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(n + ": " + str(e))); pg.set_default_timeout(120000); return pg
            PT = await page("T"); PM = await page("M"); url = f"http://localhost:{port}/index.html"
            async def shot(pg, feat, okk):
                fn = f"r{K}-{feat}-{'ok' if okk else 'FAIL'}.webp"; path = os.path.join(SHOTS, fn)
                if okk and any(f.startswith("r") and f"-{feat}-ok" in f for f in os.listdir(SHOTS)): return
                tmp = "/tmp/audit/s.png"; await pg.screenshot(path=tmp); Image.open(tmp).save(path, "WEBP", quality=60)
            adv = lambda ms: asyncio.gather(*[pg.evaluate("ms=>{window.__adv+=ms}", ms) for pg in (PT, PM)])
            ev = lambda pg, js, arg=None: pg.evaluate(js, arg)
            go = lambda pg, o, ds={}: pg.evaluate("a=>{const b=document.createElement('button'); b.dataset.o=a[0]; Object.assign(b.dataset,a[1]); b.style.display='none'; document.getElementById('front').appendChild(b); b.click(); b.remove();}", [o, ds])
            INFO["go"] = True
            # ---------- 0. world: mod import ----------
            await PT.goto(url); await PT.click("[data-o=open] >> visible=true"); await PT.fill("#oname", "Tiago")
            if LG:
                t = time.time(); await PT.set_input_files("#ougd", MODDIR); await PT.wait_for_function("()=>window.FMUg&&FMUg.info()&&document.querySelector('.ugrep')", timeout=900000)
                INFO["import_s"] = round(time.time() - t); await PT.click(f"[data-o=ugon][data-id={LG}]"); await PT.wait_for_timeout(2000)
                rec("mods: import + league on", await ev(PT, "()=>!!FMUg.info()"), "")
            await PT.click("[data-o=play] >> visible=true"); await PT.wait_for_timeout(3000)
            await PT.fill("#lbcname", "Atlético Ribeira"); await PT.click("[data-o=mkclub]"); await PT.wait_for_function("()=>window.__online._world().clubs.some(x=>x.name==='Atlético Ribeira')", timeout=60000)
            code = await ev(PT, "()=>window.__online.code"); INFO["code"] = code
            await PM.goto(url + "?league=" + code); await PM.wait_for_timeout(1500)
            if await PM.locator("[data-o=open] >> visible=true").count(): await PM.click("[data-o=open] >> visible=true")
            await PM.fill("#oname", "Miguel")
            if LG and await PM.locator(f"[data-o=ugon][data-id={LG}]").count(): await PM.click(f"[data-o=ugon][data-id={LG}]"); await PM.wait_for_timeout(1500)
            for sel in ("[data-o=join] >> visible=true", "[data-o=play] >> visible=true"):
                if await PM.locator(sel).count(): await PM.click(sel); break
            await PM.wait_for_timeout(3000); await PM.fill("#lbcname", "Sporting Douro"); await PM.click("[data-o=mkclub]")
            await PM.wait_for_function("()=>window.__online._world().clubs.some(x=>x.name==='Sporting Douro')", timeout=60000)
            INFO["codeM"] = await ev(PM, "()=>window.__online.code")
            # ---------- 2. reveal ----------
            for pg, n in ((PT, "T"), (PM, "M")):
                okk = False
                try: await pg.wait_for_selector("#rvl", timeout=8000); okk = True
                except Exception: pass
                rec("starting squad reveal", okk, n + ": no #rvl"); await shot(pg, "reveal", okk)
                try:
                    await pg.click("#rvl [data-rv=skip]"); await pg.wait_for_timeout(600)
                    if await pg.locator("#rvl [data-rv=done]").count(): await pg.click("#rvl [data-rv=done]")
                    await pg.wait_for_selector("#rvl", state="detached", timeout=8000)
                except Exception: pass
            # ---------- 1. balance ----------
            bal = await ev(PT, """()=>{const O=window.__online,W=O._world(),E=O.econ(Date.now()),R=FMBal.report(W),C=window.Career;
              const clubs=R.clubs.map(m=>{const sq=E.squads[m.c]||[],o=sq.map(i=>[C.R(C.ovr(E.players[i])),E.players[i].name]).sort((a,b)=>b[0]-a[0]);return {c:m.c,n:W.clubs[m.c].name,xi:+m.xi.toFixed(1),top:o[0],n85:o.filter(x=>x[0]>=85).length,size:sq.length}});
              return {spread:R.spread,depth:R.depthSpread,nClubs:W.clubs.length,clubs,prod:(W.prodigies||[]).length,on:FMBal.on(O._S())}}""")
            INFO["balance"] = bal; save()
            print("balance spread", bal["spread"], "clubs", bal["nClubs"], "prodigies", bal["prod"], "on", bal["on"], flush=True)
            if "--probe" in sys.argv:
                print(await ev(PT,"()=>{const S=window.__online._S(),M=Object.values(S.matches);return [M.length, M.filter(x=>x.round>=0).slice(0,3).map(x=>[x.kickoff,new Date(x.kickoff).toISOString(),x.h,x.a,x.round]), S.t0]}"))
                t=time.time(); r=await ev(PT,"()=>{const S=window.__online._S(),M=Object.values(S.matches).find(x=>x.round>=0); const t=performance.now(); const r=window.__online.simulate(M); return [performance.now()-t, r.score]}"); print("sim ms", r)
                await adv(30*3600e3); t=time.time()
                for i in range(40):
                    await PT.wait_for_timeout(5000); n=await ev(PT,"()=>{const S=window.__online._S();return Object.values(S.matches).filter(x=>x.result).length}"); print(round(time.time()-t), n, flush=True)
            await b.close()
    finally: srv.kill(); save()
asyncio.run(main())
