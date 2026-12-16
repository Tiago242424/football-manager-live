# Old worlds (legends drawn before 17 Dec 2026) must replay identically after the legends were given fictional names: a match played by the
# reborn legends, with team talks (temperament comes from the name), hashes the same on this build and on a reference build (argv[2], default: none -> skipped).
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REF = sys.argv[2] if len(sys.argv) > 2 else os.environ.get("REF_ROOT", "")
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,12,13,0); Date.now=()=>T+(d()-b);})();"
from playwright.async_api import async_playwright
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
RUN = """()=>{const O=window.__online,E=O.econ(Date.now()),L=Object.keys(E.players).map(Number).filter(i=>i>=950000).sort((a,b)=>a-b).slice(0,22).map(i=>E.players[i]);
  const sq=t=>({players:L.slice(t*11,t*11+11).map(p=>({num:p.num||1,name:p.name,hk:p.gname||'',a:Object.assign({},p.a)})),bench:[]});
  const script=[]; for(let k=1;k<12;k++) script.push({tick:k*12000,team:k%2,key:'talk',value:k%6});
  const m=O._Sim.createMatch(4242,script,{squads:{0:sq(0),1:sq(1)}}); let n=0; while(m.phase!=='full'&&n++<400000) m.step();
  return {n:L.length, hash:O._Sim.hash(m), score:m.score, names:L.slice(0,3).map(p=>p.name)}}"""
async def run(p, root, port):
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", root], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        b = await p.chromium.launch(); ctx = await b.new_context(); await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT)
        A = await ctx.new_page(); A.set_default_timeout(120000); await A.goto(f"http://localhost:{port}/index.html")
        await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(3000)
        r = await A.evaluate(RUN); await b.close(); return r
    finally: srv.terminate()
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "9759"
    async with async_playwright() as p:
        mine = await run(p, ROOT, port)
        ok("old world has reborn legends with fictional names on screen", mine["n"] >= 22, str(mine["names"]))
        if REF:
            ref = await run(p, REF, str(int(port) + 1))
            ok("old-world legends match hashes the same as the reference build", mine["hash"] == ref["hash"] and mine["score"] == ref["score"], f'{mine["hash"]} vs {ref["hash"]}')
            ok("names on screen differ from the reference (renamed)", mine["names"] != ref["names"])
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
