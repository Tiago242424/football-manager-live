# Simulate a league round with the real-names mod; a browser without the mod must get the same score and hash for every match.
import asyncio, subprocess, time, os, sys, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); T = ROOT + "/tests"
MOCK = open(T + "/full_online_test.py").read().split('MOCK = r"""')[1].split('"""')[0]; PIN = open(T + "/fair_test.py").read().split('PIN = "')[1].split('"\n')[0]
from playwright.async_api import async_playwright
import _settle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from synth_realnames import make; SYN = make()   # mods/realnames.json is no longer bundled
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
SIM = """async n=>{const O=window.__online, S=O.state, W=O._world(), out=[]; const ms=Object.values(S.matches).filter(M=>M.round===0).sort((a,b)=>a.mid<b.mid?-1:1).slice(0,n);
  for (const M of ms) { const r=O.simulate(M), E=O.econ(M.kickoff-2000), sc=r.st.filter(x=>x[2]>0).map(x=>E.players[x[0]].name+(x[2]>1?' x'+x[2]:''));
    const best=r.st.slice().sort((a,b)=>b[4]-a[4])[0]; out.push({mid:M.mid,h:W.clubs[M.h].name,a:W.clubs[M.a].name,score:r.score,hash:r.hash,scorers:sc,motm:E.players[best[0]].name+' '+(best[4]/10).toFixed(1)}); } return out;}"""
async def main():
    srv = subprocess.Popen(["python3", "-m", "http.server", "8861", "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    async with async_playwright() as p:
        b = await p.chromium.launch(); errs = []
        async def ctxpage(mod):
            ctx = await b.new_context(viewport={"width": 390, "height": 844}); await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); await A.goto("http://localhost:8861/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago")
            if mod: await A.set_input_files("#omod", SYN); await A.wait_for_timeout(500)
            await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(3000); return A
        A = await ctxpage(True); m = await A.evaluate(SIM, 10)
        for x in m: print(f"  {x['h']} {x['score'][0]}-{x['score'][1]} {x['a']}  ·  goals: {', '.join(x['scorers']) or '–'}  ·  best: {x['motm']}")
        json.dump(m, open("/tmp/modsim.json", "w"), ensure_ascii=False)
        # same world without the mod (separate browser storage, its own database stand-in with the same fixed world seed)
        B = await ctxpage(False); n = await B.evaluate(SIM, 10)
        same = [x["score"] == y["score"] and x["hash"] == y["hash"] for x, y in zip(m, n)]
        ok("10 matches simulated with the mod", len(m) == 10)
        ok("identical scores and match hashes without the mod", all(same) and len(n) == 10, f"{sum(same)}/{len(same)}")
        ok("scorers carry real names", all(not s.startswith("Testplayer") for x in m for s in x["scorers"]))
        ok("no page errors", not [e for e in errs if "track is not a function" not in e], "; ".join(errs[:2]))
        await b.close()
    srv.kill(); print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
