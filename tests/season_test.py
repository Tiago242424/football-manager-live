# Season moments: end-of-season ceremony (awards from the results, trophy lift through Model3D, inbox items), deadline day (weekly market
# close: countdown, live ticker, Market panel), derbies (rivals, +15% gate and a morale swing, both replayed; banner and fixture badge), club history.
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,17,13,0); window.__adv=+(localStorage.getItem('__adv')||0); Date.now=()=>T+(d()-b)+window.__adv;})();"
SHOTS = os.environ.get("SHOTS", "/tmp/season")
from playwright.async_api import async_playwright
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
VEND = os.environ.get("THREE_DIR", os.path.join(HERE, ".vendor", "three-0.128.0"))
def vendor():
    core = os.path.join(VEND, "node_modules/three/build/three.min.js")
    if not os.path.exists(core): subprocess.run(["npm", "install", "--prefix", VEND, "--silent", "three@0.128.0"], check=True)
    return core, os.path.join(VEND, "node_modules/three/examples/js/loaders/GLTFLoader.js")
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "9201"; os.makedirs(SHOTS, exist_ok=True); core, loader = vendor()
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]); errs = []
            ctx = await b.new_context(viewport={"width": 1470, "height": 920})
            async def lib(route): u = route.request.url; await route.fulfill(path=loader if "GLTFLoader" in u else core, content_type="application/javascript")
            await ctx.route("**/three.min.js", lib); await ctx.route("**/GLTFLoader.js", lib)
            await ctx.add_init_script(MOCK); await ctx.add_init_script(SHIFT)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(120000)
            await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago")
            inj = "o=>{const b=document.createElement('button'); b.dataset.o=o[0]; if(o[1]!=null) b.dataset.i=o[1]; document.getElementById('front').appendChild(b); b.click()}"
            await A.evaluate(inj, ["create", None]); await A.wait_for_timeout(800); await A.evaluate(inj, ["pick", "0"]); await A.wait_for_timeout(800)
            await A.evaluate("""async()=>{const O=window.__online,n=Date.now(),k=[n+15*60e3,n+4*36e5]; for(let i=2;i<14;i++) k.push(n+i*864e5); await O._emit('start',{kickoffs:k});}""")
            # ---- rivals: deterministic and mutual ----
            r = await A.evaluate("""()=>{const O=window.__online,Gw=O._world(),R=FMSeason.rivals(Gw),c=0; return [c,R,R.every((x,i)=>x>=0&&x!==i),JSON.stringify(FMSeason.rivals(JSON.parse(JSON.stringify(Gw))))===JSON.stringify(R)]}""")
            c, RV = r[0], r[1]; ok("every club has a rival, never itself", r[2], str(RV)); ok("rivals are deterministic", r[3]); ok("my rival is mutual", RV[RV[c]] == c)
            # ---- play the whole season with crafted results and stats ----
            await A.evaluate("()=>{window.__adv+=15*864e5; localStorage.setItem('__adv',window.__adv)}"); await A.wait_for_timeout(300)
            info = await A.evaluate("""async c=>{const O=window.__online,E0=O.econ(Date.now()),sq=E0.squads,rv=FMSeason.rivalOf(O._world(),c);
                const L=Object.values(O.state.matches).filter(M=>M.season===0&&M.round>=0).sort((a,b)=>a.kickoff-b.kickoff); let dm=null;
                const mine=L.filter(M=>M.h===c||M.a===c), di=mine.findIndex(M=>M.h===c&&FMSeason.isDerby(O._world(),M)), low=new Set(mine.slice(Math.max(0,di-4),Math.max(0,di)).map(M=>M.mid));   // lose the four games before the derby (still scoring 4) so morale is below the cap and the +0.06 is measurable
                for(const M of L){ const isD=FMSeason.isDerby(O._world(),M), me=M.h===c||M.a===c; let s=[(M.mid.length+M.round)%3,(M.round+M.h)%2];
                  if(me&&isD&&M.h===c&&!dm){ s=[3,0]; dm=M.mid; } else if(me&&low.has(M.mid)) s=M.h===c?[4,5]:[5,4]; else if(me) s=M.h===c?[4,1]:[1,4];
                  const st=[]; [[M.h,0,s[0]],[M.a,1,s[1]]].forEach(([cl,tm,g])=>sq[cl].slice(0,11).forEach((pid,k)=>st.push([pid,tm,k===10?g:0,0,k===10?80:k===9?(cl===c?79:70):65])));
                  await O._emit('result',{mid:M.mid,score:s,hash:1,st}); }
                return {dm,rv,n:L.length}}""", c)
            ok("a home derby was played", info["dm"] is not None, str(info))
            # derby money and morale, replayed: compare the same log with derbies switched off
            r = await A.evaluate("""a=>{const [c,dm]=a,O=window.__online,M=O.state.matches[dm],t=M.result.ev.at;
                const run=(on,tt)=>{const f=FMSeason.isDerby; if(!on) FMSeason.isDerby=()=>false; O.econ(1); const E=O.econ(tt), rp=E.squads[M.a][0], hp=E.squads[c][3], r=[E.ledger.filter(x=>x.club===c&&x.kind==='gate'&&x.t===t).map(x=>[x.amt,x.why]), E.form(rp)[1], E.form(hp)[1]]; FMSeason.isDerby=f; return r;};
                const a1=run(true,t), b1=run(false,t), a0=run(true,t-1), b0=run(false,t-1); O.econ(t+5);
                return [a1[0], b1[0].map(x=>x[0]), (a1[1]-b1[1])-(a0[1]-b0[1]), 0, (a1[2]-b1[2])-(a0[2]-b0[2]), 0]}""", [c, info["dm"]])
            print("INFO derby", r)
            ok("derby gate is +15% and says so", len(r[0]) == 1 and "derby +15%" in r[0][0][1] and abs(r[0][0][0] / r[1][0] - 1.15) < 0.02, str(r[:2]))
            ok("losing derby squad drops 0.06 morale", abs(r[2] + 0.06) < 0.011, str(r[2]))
            ok("winning derby squad gains 0.06 morale (below the cap)", abs(r[4] - 0.06) < 0.011, str(r[4]))
            # ---- awards and ceremony ----
            await A.evaluate("()=>{window.__adv+=3600e3; localStorage.setItem('__adv',window.__adv)}")
            r = await A.evaluate("""c=>{const O=window.__online,A=FMSeason.awards(0),st=Object.values(O.seasonStats?O.seasonStats(0):{}); return [A.done,A.champ,A.top,A.best,A.young,A.mgr,A.pts]}""", c)
            print("INFO awards", r)
            ok("season is done and I am champion (won all but the four set-up defeats: 30 points)", r[0] and r[1] == c and r[6] == 30, str(r[:2]))
            ok("top scorer is my striker (4 a game, 3 in the derby)", r[2] and r[2]["club"] == c and r[2]["g"] == 4 * 13 + 3, str(r[2]))
            ok("best player has the top average rating", r[3] and r[3]["avg"] == 8.0, str(r[3]))
            ok("manager of the season is named", r[5] and r[5]["name"] == "Tiago", str(r[5]))
            await A.evaluate("()=>{const b=document.querySelector('[data-o=overview]'); b&&b.click()}")
            await A.wait_for_selector("#sncer", timeout=15000); await A.wait_for_timeout(4500)
            r = await A.evaluate("()=>{const e=document.getElementById('sncer'); return [e.textContent.includes('Champions'), !!e.querySelector('[data-m3d*=trophy-league]'), e.querySelectorAll('.sncard').length, !!e.querySelector('canvas')]}")
            ok("ceremony: champions, 4 award cards, league trophy GLB in Model3D", r[0] and r[1] and r[2] == 4, str(r))
            await A.screenshot(path=f"{SHOTS}/ceremony_1470.png")
            r = await A.evaluate("()=>{const O=window.__online; return FMSeason.inbox(O.state.members?Object.values(O.state.members)[0].club:0).map(x=>x.title)}")
            ok("inbox has an item for each award", sum(1 for x in r if any(k in x for k in ["champions", "Top scorer", "Player of the season", "Manager of the season"])) >= 4, str(r))
            # ---- club history ----
            await A.click("#sncer [data-o=snhist]"); await A.wait_for_timeout(800)
            r = await A.evaluate("""c=>{const H=FMSeason.historyData(c); return [H.rows.length,H.rows[0]&&H.rows[0].pos,H.honours.league,H.win,H.loss,!!document.querySelector('.snhist'),!document.getElementById('sncer')]}""", c)
            ok("history: season 1 finish 1st, a title, biggest win 4-1 or 3-0, worst loss 4-5", r[0] == 1 and r[1] == 1 and r[2] == [1] and r[3]["score"] in ("4–1", "3–0") and r[4] and r[4]["score"] == "4–5" and r[5] and r[6], str(r))
            await A.screenshot(path=f"{SHOTS}/history_1470.png")
            # ---- deadline day: move to 3 hours before the weekly close ----
            await A.evaluate("()=>{const D=FMSeason.deadline(Date.now()); window.__adv+=D.end-3*3600e3-Date.now(); localStorage.setItem('__adv',window.__adv)}")
            r = await A.evaluate("()=>FMSeason.deadline(Date.now())"); ok("deadline day is the last 24h of the week", r["on"] and 2.9 * 3600e3 < r["left"] <= 3 * 3600e3, str(r))
            await A.evaluate("()=>{const b=document.querySelector('.fmtop [data-o=market]'); b&&b.click()}"); await A.wait_for_timeout(1200)
            r = await A.evaluate("()=>[!!document.querySelector('.sndl'), !!document.querySelector('.sntick'), !!document.querySelector('.sndday'), (document.querySelector('.sndl b')||{}).textContent]")
            ok("deadline day: countdown, ticker and market panel", r[0] and r[1] and r[2] and r[3].startswith("2h") , str(r))
            await A.screenshot(path=f"{SHOTS}/deadline_1470.png")
            # ---- fixtures badge + derby intro banner ----
            await A.evaluate("()=>{const b=document.querySelector('.fmtop [data-o=calendar]'); b&&b.click()}"); await A.wait_for_timeout(800)
            await A.evaluate("""c=>{const O=window.__online,M=Object.values(O.state.matches).find(M=>M.round>=0&&FMSeason.isDerby(O._world(),M)&&(M.h===c||M.a===c)); FMSeason.intro(M)}""", c)
            await A.wait_for_timeout(600)
            r = await A.evaluate("()=>[!!document.getElementById('snderby'), document.querySelectorAll('.snrv').length]")
            ok("derby banner shows; fixtures carry a rival badge", r[0] and r[1] >= 1, str(r))
            await A.screenshot(path=f"{SHOTS}/derby_1470.png")
            ok("no page errors", not [e for e in errs if 'wch.track' not in e], str(errs[:3]))   # wch.track: a known error of a world-map module, not this feature
    finally: srv.terminate()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
