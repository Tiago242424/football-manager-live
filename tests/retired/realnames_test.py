import asyncio, subprocess, time, sys, os, json
ROOT=__import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))); T=ROOT+"/tests"
MOCK=open(T+"/full_online_test.py").read().split('MOCK = r"""')[1].split('"""')[0]; PIN=open(T+"/fair_test.py").read().split('PIN = "')[1].split('"\n')[0]
from playwright.async_api import async_playwright
import _settle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from synth_realnames import make; SYN = make()   # mods/realnames.json is no longer bundled
R=[]
def ok(n,c,x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'),n,x,flush=True)
async def main():
    srv=subprocess.Popen(["python3","-m","http.server","8831","--directory",ROOT],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
    async with async_playwright() as p:
        b=await p.chromium.launch(); ctx=await b.new_context(viewport={"width":390,"height":844},device_scale_factor=2); await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN)
        A=await ctx.new_page(); errs=[]; A.on("pageerror",lambda e: errs.append(str(e))); u="http://localhost:8831/index.html"
        await A.goto(u); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname","Tiago"); await A.wait_for_timeout(800)
        ok("no bundled name file to download (removed, licence)", await A.locator("a[href='mods/realnames.json']").count()==0)
        await A.set_input_files("#omod",SYN); await A.wait_for_timeout(600)
        await A.locator(".modbox").scroll_into_view_if_needed(); await A.screenshot(path="/tmp/r1_home.png")
        await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(3000)
        await A.fill("#lbcname","Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(3000); 
        info=await A.evaluate("""()=>{const O=window.__online,E=O.econ(Date.now()),W=O._world(),C=window.Career; const nC=W.clubs.length;
          const xi=c=>{const v=E.squads[c].map(id=>C.ovr(E.players[id])).sort((a,b)=>b-a).slice(0,11);return v.reduce((s,x)=>s+x,0)/v.length};
          const ov=[...Array(nC).keys()].map(xi); const all=Object.keys(E.mk.wk).map(Number), wk=all.filter(id=>id<950000), lg=all.filter(id=>id>=950000);
          const sq=[...Array(nC).keys()].flatMap(c=>E.squads[c]); const real=sq.filter(id=>E.players[id].real||id>=950000&&E.players[id].gname).length;
          return {spread:Math.max(...ov)-Math.min(...ov), wk:wk.length, wkClubs:new Set(wk.map(id=>E.mk.wk[id].home)).size, lg:lg.length, lgClubs:new Set(lg.map(id=>E.mk.wk[id].home)).size, lgNames:lg.slice(0,8).map(id=>E.players[id].name+' '+E.players[id].age+' pot '+E.players[id].pot+' ovr '+C.ovr(E.players[id]).toFixed(1)), wkNames:wk.slice(0,6).map(id=>E.players[id].name+' '+E.players[id].age), real, sq:sq.length,
            top:sq.map(id=>E.players[id]).sort((a,b)=>C.ovr(b)-C.ovr(a)).slice(0,5).map(p=>p.name)}}""")
        print(info); print(await A.evaluate("()=>{const O=window.__online,E=O.econ(Date.now()),C=window.Career; const sq=Object.values(E.squads).flat(); const top=sq.map(id=>E.players[id]).sort((a,b)=>C.ovr(b)-C.ovr(a)).slice(0,5); return top.map(p=>[p.id,p.name,p.age,C.ovr(p).toFixed(2),(p.real||{}).v])}"))
        ok("one wonderkid per club from day one", info["wk"]==100 and info["wkClubs"]==100, f"{info['wk']} kids, {info['wkClubs']} clubs")
        ok("one reborn legend per club, aged 17, all distinct", info["lg"]==100 and info["lgClubs"]==100, f"{info['lg']} legends")
        ok("every squad player has a real name", info["real"]==info["sq"], f"{info['real']}/{info['sq']}")
        ok("teams level: best-XI spread under 1 point (of 20)", info["spread"]<1, f"{info['spread']:.2f}")
        await A.screenshot(path="/tmp/r2_overview.png")
        await A.get_by_role("button", name="Squad").first.click(); await A.wait_for_timeout(1500); await A.screenshot(path="/tmp/r3_squad.png")
        pl=A.locator("[data-o=player]").first
        if await pl.count(): await pl.click(); await A.wait_for_timeout(1500); await A.screenshot(path="/tmp/r4_player.png")
        ok("no page errors", not [e for e in errs if "track is not a function" not in e], "; ".join(errs[:2]))
        await b.close()
    srv.kill(); print(f"{sum(R)}/{len(R)} passed")
asyncio.run(main())
