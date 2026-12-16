# Squad chemistry, club philosophy, bot takeover, quick tweaks panel, top-10 league import, GitHub mods (mock server), FM27 export importers.
# python3 tests/scan_test.py [port]     Synthetic fixtures only (tests/fixtures/scan): made-up names, no real data.
import asyncio, subprocess, time, sys, os, json, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); FX = os.path.join(HERE, "fixtures", "scan")
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHOTS = os.environ.get("SHOTS", os.path.join(ROOT, "shots"))
from playwright.async_api import async_playwright
import _settle
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
def three_js():
    d = "/tmp/fml-three"; f = os.path.join(d, "node_modules/three/build/three.module.min.js")
    if not os.path.exists(f):
        os.makedirs(d, exist_ok=True); subprocess.run("npm init -y >/dev/null && npm i three@0.170.0 >/dev/null 2>&1", shell=True, cwd=d)
    return open(f, "rb").read()
def rd(n): return open(os.path.join(FX, n), "rb").read()
# a mock GitHub: two public repos of synthetic files, one licensed
REPOS = {"mockowner/modone": {"lic": "MIT", "files": {"fmlibre_export.json": "fmlibre_export.json", "90000001.png": "face.png", "90000003.png": "face.png"}},
         "mockowner/modtwo": {"lic": None, "files": {"ea_players.csv": "ea_players.csv", "Rolf Vandel 1998-12-20.png": "face.png"}}}
async def gh(route):
    u = route.request.url; hdr = {"access-control-allow-origin": "*"}
    m = re.match(r"https://api\.github\.com/repos/([^/]+/[^/]+)/(license|contents/)", u)
    if m:
        repo = REPOS.get(m.group(1))
        if not repo: return await route.fulfill(status=404, body="{}", headers=hdr, content_type="application/json")
        if m.group(2) == "license":
            if not repo["lic"]: return await route.fulfill(status=404, body="{}", headers=hdr, content_type="application/json")
            return await route.fulfill(body=json.dumps({"license": {"spdx_id": repo["lic"], "name": repo["lic"] + " License"}}), headers=hdr, content_type="application/json")
        return await route.fulfill(body=json.dumps([{"name": n, "type": "file", "size": 1000, "download_url": f"https://raw.githubusercontent.com/{m.group(1)}/main/{n.replace(' ', '%20')}"} for n in repo["files"]]), headers=hdr, content_type="application/json")
    m = re.match(r"https://raw\.githubusercontent\.com/([^/]+/[^/]+)/main/(.+)$", u)
    if m:
        from urllib.parse import unquote
        repo = REPOS.get(m.group(1)); n = unquote(m.group(2).split("?")[0])
        if repo and n in repo["files"]: return await route.fulfill(body=rd(repo["files"][n]), headers=hdr, content_type="image/png" if n.endswith(".png") else "text/plain")
    await route.fulfill(status=404, body="no", headers=hdr)
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "9731"; os.makedirs(SHOTS, exist_ok=True); lib = three_js()
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]); ctx = await b.new_context(viewport={"width": 1470, "height": 900}); errs = []
            await ctx.route("https://cdn.jsdelivr.net/npm/three@0.170.0/**", lambda r: r.fulfill(body=lib, content_type="text/javascript", headers={"access-control-allow-origin": "*"}))
            await ctx.route(re.compile(r"https://(api\.github\.com|raw\.githubusercontent\.com)/.*"), gh)
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(90000)
            await A.goto(f"http://localhost:{port}/index.html"); await A.wait_for_timeout(800)
            await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.wait_for_timeout(300)
            # ---------- top-10 league matching ----------
            r = await A.evaluate("""()=>{const L=FMLg.leagueOf; return {epl:L('English Premier League (1)'), pl:L('Premier League'), lal:L('LaLiga EA Sports'), lal2:L('La Liga'), sea:L('Italian Serie A'), bun:L('German 1. Bundesliga'), l1:L('Ligue 1 Uber Eats'),
              por:L('Liga Portugal Betclic'), por2:L('Primeira Liga'), ned:L('Eredivisie'), bel:L('Belgian Pro League'), bra:L('Campeonato Brasileiro Série A'), tur:L('Trendyol Süper Lig'),
              none:[L('Scottish Premiership'), L('La Liga 2'), L('2. Bundesliga'), L('Serie B'), L('')], seriea_not_brazil: L('Serie A')!==L('Campeonato Brasileiro Série A')}}""")
            ok("league names and aliases map to the 10 leagues; lower divisions and other leagues map to none", r["epl"] == r["pl"] == "epl" and r["lal"] == r["lal2"] == "lal" and r["sea"] == "sea" and r["bun"] == "bun" and r["l1"] == "l1" and r["por"] == r["por2"] == "por" and r["ned"] == "ned" and r["bel"] == "bel" and r["bra"] == "bra" and r["tur"] == "tur" and r["none"] == ["", "", "", "", ""] and r["seriea_not_brazil"], json.dumps(r))
            # ---------- shipped UI: the only real-player entry points are the existing ones; no GitHub loader, no top-10 toggle, no FM27 export importers ----------
            r = await A.evaluate("""()=>({gh:!!document.getElementById('ghurl')||!!document.querySelector('[data-o=ghadd]'), top:!!document.querySelector('[data-o=imptop]'), lg:!!document.querySelector('[data-o=impleague]'), acc:document.getElementById('oimp').accept})""")
            ok("items 6-8 have no entry point in the UI (no GitHub box, no top-10 toggle, no per-league button, ratings input takes csv/html only)", not r["gh"] and not r["top"] and not r["lg"] and "json" not in r["acc"], json.dumps(r))
            # ---------- kept plumbing, called directly: FM27 export readers ----------
            fl, fs_ = open(os.path.join(FX, "fmlibre_export.json")).read(), open(os.path.join(FX, "fmsave_export.csv")).read()
            r = await A.evaluate("""([fl,fs])=>{const a=FMLg.parseExport(fl,'x.json'), b=FMLg.parseExport(fs,'y.csv'); const x=a.rows.find(r=>r.id==='90000001'), y=b.rows.find(r=>r.id==='90000002'), g=b.rows.find(r=>r.id==='90000004');
              return {n:[a.rows.length,b.rows.length], x:[x.fm.fin,x.fm.pac,x.fm.ca,x.fm.pa,x.fm.amb,x.fm.pro,x.fm.imp,x.pos,x.dob], y:[y.fm.fin,y.fm.ca,y.fm.pa,y.pos], gk:g?g.pos:null}}""", [fl, fs_])
            ok("FMLibreEditor JSON and fmsave CSV readers keep the 1-20 attributes exactly, CA/PA, personality, FM unique ID (not reachable from the UI)", r["n"] == [4, 4] and r["x"] == [17, 14, 150, 172, 14, 15, 16, "ST", "2001-05-04"] and r["y"] == [17, 138, 141, "CB"] and r["gk"] == "GK", json.dumps(r))
            # ---------- kept plumbing: GitHub fetch through a mock server, top-10 tagging, id and name+birthdate face matching, report ----------
            r = await A.evaluate("""async()=>{const R=await FMLg.fromUrl('https://github.com/mockowner/modone'); await FMImp.save(FMLg.apply(R.P)); const st=await FMImp.addFaces(R.faces,{names:[],rows:FMLg.apply(R.P).rows,stats:true});
              return {src:R.P.src, n:FMImp.info().n, faces:FMImp.faceCount(), hasFace:FMImp.rows().filter(r=>FMImp.hasFace(r)).map(r=>r.id), top:R.P.top, lg:FMImp.rows().map(r=>r.lgId)}}""")
            ok("fromUrl fetches a repo folder from GitHub's hosts only, reads the licence, keeps the source with the ratings; top-10 filter drops the Scottish club", r["src"]["licence"] == "MIT" and r["src"]["url"].endswith("modone") and r["n"] == 3 and sorted(r["lg"]) == ["epl", "lal", "por"], json.dumps(r))
            ok("faces are matched by FM unique ID (90000001 and 90000003, not the unlisted rest)", sorted(r["hasFace"]) == ["90000001", "90000003"] and r["faces"] == 2, json.dumps(r["hasFace"]))
            r = await A.evaluate("""async()=>{const R=await FMLg.fromUrl('https://github.com/mockowner/modtwo'); await FMImp.save(FMLg.apply(R.P)); await FMImp.addFaces(R.faces,{names:[],rows:FMLg.apply(R.P).rows,stats:true});
              const rows=FMImp.rows(), rep=FMLg.report(rows), by=Object.fromEntries(rep.leagues.map(l=>[l.id,l])); return {n:rows.length, lic:R.P.src.licence, epl:[by.epl.players,by.epl.faces,by.epl.noface], lal:[by.lal.players,by.lal.faces], por:by.por.players, bra:by.bra.players, tur:by.tur.players, other:rep.other, faceNames:rows.filter(r=>FMImp.hasFace(r)).map(r=>r.n)}}""")
            ok("EA CSV: top-10 filter keeps 7 of 8, no licence stated; faces by name + birthdate; the report counts players, faces and unmatched per league", r["n"] == 7 and r["lic"] == "" and r["other"] == 0 and r["epl"] == [2, 1, 1] and r["lal"] == [2, 0] and r["por"] == 1 and r["bra"] == 1 and r["tur"] == 1 and r["faceNames"] == ["R. Vandel"], json.dumps(r))
            r = await A.evaluate("""()=>{const rows=Array.from({length:20},(_,i)=>({n:'P'+i,ln:'',id:'x'+i,ovr:70+i%5,pos:i?'CM':'GK',g:i?'MID':'GK',six:[['PAC',60],['SHO',60],['PAS',60],['DRI',60],['DEF',60],['PHY',60]],club:'Testville FC',age:24,nat:'PT',lgId:'epl'})), pk=FMLg.pack({rows,file:'t.csv'},'epl'); return typeof pk==='string'?pk:[pk.clubs.length,pk.players.length]}""")
            ok("a league becomes a world pack", r == [1, 20], json.dumps(r))
            r = await A.evaluate("""async()=>{const f=async u=>{try{await FMLg.fromUrl(u);return 'ok'}catch(e){return e.message}}; return [await f('https://example.com/x'), await f('https://github.com/mockowner/missing'), FMLg.parseUrl('https://raw.githubusercontent.com/o/r/main/a/b.csv').path, FMLg.parseUrl('https://github.com/o/r/tree/dev/sub/dir').ref]}""")
            ok("bad links give a plain message; raw and tree URLs parse; no default URL list", "GitHub" in r[0] and "404" in r[1] and r[2] == "a/b.csv" and r[3] == "dev", json.dumps(r))
            # ---------- into a league ----------
            await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            ok("club creation offers four philosophies, none preselected", await A.evaluate("()=>document.querySelectorAll('.philc').length===4 && !document.querySelector('input[name=lbphil]:checked')"))
            await A.fill("#lbcname", "Atlético Ribeira"); await A.check("input[name=lbphil][value=possession]"); await A.screenshot(path=f"{SHOTS}/scan-philosophy-1470.png")
            await A.click("[data-o=mkclub]"); await A.wait_for_function("()=>{const o=__online.scan; return o.myClub()>=0 && FMSoc.debug.reduce().custom[o.myClub()]}", timeout=60000); await A.wait_for_timeout(1500)
            r = await A.evaluate("""()=>{const o=__online.scan, c=o.myClub(), e=o.econ(o.now()); const v=e.phil(c); return {c, v:v&&[v.id,v.name,v.obj,v.bonus,v.hit,v.miss], custom: FMSoc.debug.reduce().custom[c]&&FMSoc.debug.reduce().custom[c].phil}}""")
            ok("the chosen philosophy is stored with the club and gives a board objective", r["v"] and r["v"][0] == "possession" and r["custom"] == "possession" and r["v"][3] > 0, json.dumps(r))
            r = await A.evaluate("""()=>{const o=__online.scan, c=o.myClub(), q=o.chemOf(c); return q&&{s:q.score, w:q.parts.reduce((a,x)=>a+x.w,0), n:q.parts.length, ok:q.parts.every(x=>x.v>=0&&x.v<=1), word:q.word}}""")
            ok("chemistry is one 0-100 score from five weighted parts", r and 0 <= r["s"] <= 100 and abs(r["w"] - 1) < 1e-9 and r["n"] == 5 and r["ok"], json.dumps(r))
            await A.evaluate("()=>{const b=[...document.querySelectorAll('[data-o=squad]')].find(x=>x.offsetParent); b&&b.click()}"); await A.wait_for_timeout(2500)
            r = await A.evaluate("""()=>{const e=document.querySelector('.chem'); return e&&[e.dataset.chem, e.querySelectorAll('.chr').length, !!document.querySelector('.botb')]}""")
            ok("the club status bar (every main screen) shows the chemistry ring and a five-row breakdown", r and int(r[0]) >= 0 and r[1] == 5, json.dumps(r))
            await A.hover(".chem", timeout=5000) if r else None; await A.wait_for_timeout(500); await A.screenshot(path=f"{SHOTS}/scan-chemistry-1470.png")
            vis = await A.evaluate("()=>getComputedStyle(document.querySelector('.chem .chtip')).opacity")
            ok("the breakdown opens on hover", float(vis) > 0.9, vis)
            await A.evaluate("()=>{const b=[...document.querySelectorAll('[data-o=squad]')].find(x=>x.offsetParent); b&&b.click()}"); await A.wait_for_timeout(1500)
            ok("squad screen shows the same chemistry chip", await A.evaluate("()=>!!document.querySelector('.chem') && !!document.querySelector('.sqt')"))
            # ---------- bot takeover: pure function of the log ----------
            r = await A.evaluate("""()=>{const o=__online.scan, S=o.S(), c=o.myClub(), T=o.BOT_T, N=o.BOT_N; const mk=(i,k)=>({mid:'Z'+i,h:c,a:(c+1)%8===c?0:(c+1)%8,kickoff:T+(3000+k)*864e5+19*36e5,round:i,season:0,inputs:[],sheets:{},ready:{},timeouts:[],result:{score:[0,0]}});
              const before=o.botOf(c, T-1); for (const k of Object.keys(S.matches)) if (S.matches[k].h===c||S.matches[k].a===c) delete S.matches[k];   // only the synthetic matches count below
              const ms=[1,2,3,4].map(i=>mk(i,i)); ms.forEach(M=>S.matches[M.mid]=M);
              const kick=T+3005*864e5+19*36e5, away=o.botOf(c,kick), at3=o.botOf(c,ms[2].kickoff);
              ms[1].sheets[0]=true; const checked=o.botOf(c,kick+1); ms[1].sheets[0]=false; ms.forEach(M=>M.sheets={}); 
              (S.plans[c]=S.plans[c]||[]).push({at:kick-3600e3,rid:0,order:[],tactic:{}}); const saved=o.botOf(c,kick+2);
              S.plans[c].pop(); const M5=mk(5,5); const plan=o.botPlan(c,M5), E=o.econ(M5.kickoff-2000);
              return {before, at3, away, checked, saved, bot:plan.bot, xi:plan.order.slice(0,11).length, uniq:new Set(plan.order).size===plan.order.length, gk:E.players[plan.order[0]].pos, fm:plan.tactic.formation, badge:o.botBadge(c).length}}""")
            ok("bot takeover: off before its date and after only 2 missed matches; on after 3; a dugout check-in or a saved sheet switches it off", r["before"] is False and r["at3"] is False and r["away"] is True and r["checked"] is False and r["saved"] is False, json.dumps(r))
            ok("the assistant's plan is a full XI with no duplicates, keeper first", r["bot"] and r["xi"] == 11 and r["uniq"] and r["gk"] == "GK" and r["fm"] == "4-3-3", json.dumps(r))
            r = await A.evaluate("""()=>{const paid=[], mk=id=>{const P={1:{age:19,pos:'CM'},2:{age:20,pos:'ST'},3:{age:21,pos:'CB'},4:{age:30,pos:'GK'}}; const E=FMPhil.econ({P,cash:{0:1e6,1:1e6},bill:()=>1000,pay:(c,t,a,w)=>paid.push([c,a,w]),human:()=>true,group:Sim.group}); E.take({act:'club',phil:id},0,0); return E};
              const E=mk('youth'), M={round:3,h:0,a:1}; E.result({score:[1,0],st:[[1,0,0,0,70,0],[2,0,0,0,70,0],[3,0,0,0,70,0],[4,1,0,0,70,0]]},M,5);
              const hit=paid.length, v1=E.view(0); E.result({score:[0,0],st:[[4,0,0,0,70,0]]},M,6); E.result({score:[0,0],st:[[4,0,0,0,70,0]]},M,7); const v2=E.view(0);
              const none=FMPhil.econ({P:{},cash:{},bill:()=>0,pay:()=>paid.push('x'),human:()=>true,group:Sim.group}); none.result({score:[1,0],st:[]},M,1);
              const away=mk('counter'); away.result({score:[0,1],st:[]},M,9); const awayH=paid.length;
              return {hit, amt:paid[0]&&paid[0][1], why:paid[0]&&paid[0][2], note1:v1.kind, note2:v2.kind, miss:v2.miss, nothing:paid.filter(x=>x==='x').length, counterHome:awayH===hit}}""")
            ok("philosophy objective: pays once on a hit with a fans' note, a board note after two misses, nothing for a club without one", r["hit"] == 1 and r["amt"] == 20000 and "Youth development" in r["why"] and r["note1"] == "fans" and r["note2"] == "board" and r["miss"] == 2 and r["nothing"] == 0 and r["counterHome"], json.dumps(r))
            errs = [e for e in errs if "wch.track" not in e]
            ok("no page errors", not errs, str(errs[:3]))
            await b.close()
    finally:
        srv.terminate()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
