import asyncio, subprocess, time, json
ROOT=__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))); T=ROOT+"/tests"
MOCK=open(T+"/full_online_test.py").read().split('MOCK = r"""')[1].split('"""')[0]; PIN=open(T+"/fair_test.py").read().split('PIN = "')[1].split('"\n')[0]
from playwright.async_api import async_playwright
JS="""async ()=>{const O=window.__online, S=O.state, DAY=864e5, t0=S.seasons[0].at, out=[]; const me=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira');
 for (const d of [0,1,3,7,14,21,27,28,29,35,38,42]) { const t0b=performance.now(), E=O.econ(t0+d*DAY+3600e3), nC=100, C=window.Career;
   const cash=[...Array(nC).keys()].map(c=>E.cash[c]), wb=[...Array(nC).keys()].map(c=>E.squads[c].reduce((s,id)=>s+(E.wage[id]||0),0)), sq=[...Array(nC).keys()].map(c=>E.squads[c].length);
   const exp=Object.values(E.auctions||{}).filter(a=>a.kind==='contract').length, fa=Object.keys(E.owner).filter(id=>E.owner[id]===-1).length;
   const st=a=>{const s=a.slice().sort((x,y)=>x-y);return [s[0],s[s.length>>1],s[s.length-1]].map(v=>Math.round(v))};
   out.push({d, ms:Math.round(performance.now()-t0b), me:[Math.round(E.cash[me]), wb[me], sq[me]], cash:st(cash), wage:st(wb), squad:st(sq), contractAuctions:exp, freeAgents:fa, neg:cash.filter(x=>x<0).length, played:Object.values(S.matches).filter(M=>M.kickoff<t0+d*DAY && M.round>=0).length}); }
 return out;}"""
async def main():
    srv=subprocess.Popen(["python3","-m","http.server","8911","--directory",ROOT],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
    async with async_playwright() as p:
        b=await p.chromium.launch(); ctx=await b.new_context(viewport={"width":1280,"height":800}); await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN)
        A=await ctx.new_page(); A.on("pageerror",lambda e: print("E",str(e)[:200]))
        await A.goto("http://localhost:8911/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname","Tiago")
        await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(3000); await A.fill("#lbcname","Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(3000)
        A.set_default_timeout(600000)
        r=await A.evaluate(JS)
        for x in r: print(json.dumps(x))
        await b.close()
    srv.kill()
asyncio.run(main())
