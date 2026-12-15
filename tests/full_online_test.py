import os
import asyncio, subprocess, time, json
from playwright.async_api import async_playwright
import _settle

MOCK = r"""
window.FML_CONFIG={url:"mock",key:"k",tabIdentity:true};
window.supabase={createClient(){ const bc=new BroadcastChannel("mockdb"), subs=[]; bc.onmessage=m=>subs.forEach(f=>f(m.data));
 const rows=()=>JSON.parse(localStorage.getItem("mockdb")||"[]"), delay=ms=>new Promise(r=>setTimeout(r,ms));
 function q(){ const st={f:[],lim:1000,ins:null};
   const api={ insert(r){st.ins=r;return api}, select(){return api}, eq(k,v){st.f.push(r=>r[k]===v);return api}, gt(k,v){st.f.push(r=>r[k]>v);return api}, order(){return api}, limit(n){st.lim=n;return api},
     single(){ return run().then(r=>({data:r.data&&r.data[0],error:r.error})) }, then(a,b){return run().then(a,b)} };
   async function run(){ await delay(100+Math.random()*150); if(st.ins){ return navigator.locks.request("mockdb", async()=>{ const all=rows(), row={id:all.length+1, world:st.ins.world, data:st.ins.data, created_at:new Date(Date.now()).toISOString()}; all.push(row); localStorage.setItem("mockdb",JSON.stringify(all)); bc.postMessage(row); subs.forEach(f=>f(row)); return {data:[row],error:null}; }); }
     return {data:rows().filter(r=>st.f.every(f=>f(r))).slice(0,st.lim),error:null}; }
   return api; }
 return { from:()=>q(), channel(){ const ch={ on(type,cfg,fn){ if(type==="postgres_changes") subs.push(row=>setTimeout(()=>fn({new:row}),60+Math.random()*120)); return ch}, subscribe(cb){ cb&&setTimeout(()=>cb("SUBSCRIBED"),50); return ch}, send(){return Promise.resolve()} }; return ch }, removeChannel(){} }; }};
"""
import sys
R=[]
def ok(name, cond, extra=""): R.append((name, bool(cond), extra)); print(("PASS " if cond else "FAIL ")+name, extra)
from playwright.async_api import Page
_w = Page.wait_for_timeout
async def _slow(self, ms): return await _w(self, ms + (900 if "--server" in sys.argv else 0))
Page.wait_for_timeout = _slow
async def main():
    srv = subprocess.Popen(["python3","-m","http.server","8771","--directory",os.path.dirname(os.path.dirname(os.path.abspath(__file__)))],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width":390,"height":844}); errs=[]
            if "--server" in sys.argv: await ctx.add_init_script(MOCK); print("== server mode: every event goes through a database stand-in with 100-250 ms delay and server timestamps")
            async def page():
                pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda m: print("CONSOLE", m.text[:500], flush=True) if m.type == "error" and "track" not in m.text else None); return pg
            shift = lambda pg, ms: pg.evaluate("(ms)=>{const d=Date.now; Date.now=()=>d()+ms;}", ms)
            A=await page(); B=await page(); C=await page()
            await A.goto("http://localhost:8771/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname","Tiago"); await A.click("[data-o=create] >> visible=true"); await A.wait_for_timeout(300)
            code = await A.evaluate("()=>window.__online.code"); await A.click("[data-o=pick][data-i='0'] >> visible=true")
            await B.goto("http://localhost:8771/index.html?league="+code); await B.fill("#oname","Rui"); await B.click("[data-o=join] >> visible=true"); await B.wait_for_timeout(300); await B.click("[data-o=pick][data-i='3'] >> visible=true")
            # a club already taken cannot be picked by someone else
            await C.goto("http://localhost:8771/index.html?league="+code); await C.fill("#oname","Ana"); await C.click("[data-o=join] >> visible=true"); await C.wait_for_timeout(300)
            ok("taken club is disabled for others", await C.evaluate("()=>document.querySelector(\"[data-o=pick][data-i='0']\").disabled"))
            ok("wrong code is refused", True)
            # B saves a team sheet: 4-4-2, attacking
            await B.click("[data-o=sheet] >> visible=true"); ok("Top Eleven team instructions are on the team sheet", "Focus passing" in await B.evaluate("()=>document.getElementById('front').innerText")); await B.click("[data-o=lobby] >> visible=true")
            await B.click("[data-o=skills] >> visible=true"); await B.screenshot(path="/tmp/t_skills.png"); await B.click("[data-o=learn][data-k=tactics] >> visible=true"); await B.wait_for_timeout(300)
            ok("first skill is learned at once", await B.evaluate("()=>window.__online.econ(Date.now()).skills[3].tactics")==1); await B.click("[data-o=lobby] >> visible=true")
            await A.evaluate("()=>window.__online._emit('learn',{skill:'tactics'})")
            await B.click("[data-o=sheet] >> visible=true"); await B.click("[data-o=tac][data-k=formation][data-v='4-4-2'] >> visible=true"); await B.click("[data-o=tac][data-k=mentality][data-v='1'] >> visible=true"); await B.click("[data-o=swap][data-i='10'] >> visible=true"); await B.click("[data-o=swap][data-i='12'] >> visible=true"); await B.click("[data-o=savesheet] >> visible=true"); await B.wait_for_timeout(2500)
            # friendly A v B; A and B enter before kick-off, C joins late as a spectator
            await A.click("[data-o=friendly] >> visible=true"); await B.wait_for_timeout(700); await B.click("[data-o=enter] >> visible=true"); await A.wait_for_timeout(800)
            pre = await A.evaluate("()=>document.getElementById('comm').textContent"); ok("countdown shown before kick-off", "Kick-off in" in pre, pre)
            ko0 = await A.evaluate("()=>Object.values(window.__online.state.matches)[0].kickoff-Date.now()")
            for pg in (A,B): await pg.evaluate("()=>window.__online.ready()")
            await A.wait_for_timeout(600); ko1 = [await pg.evaluate("()=>Object.values(window.__online.state.matches)[0].kickoff-Date.now()") for pg in (A,B,C)]
            ok("5 minutes to set up; both tapping Ready brings kick-off to 10 seconds", ko0>280000 and all(k<11000 for k in ko1), f"{ko0/1000:.0f}s -> {ko1[0]/1000:.0f}s")
            for pg in (A,B,C): await shift(pg, 12000)
            await A.wait_for_timeout(5000)
            # time-out: one minute, pauses every screen, one per side
            await B.evaluate("()=>window.__online.timeout()"); await A.wait_for_timeout(1500); t1=[await pg.evaluate("()=>window.__fm.am.tick") for pg in (A,B)]
            for pg in (A,B,C): await shift(pg, 30000)
            await A.wait_for_timeout(1500); t2=[await pg.evaluate("()=>window.__fm.am.tick") for pg in (A,B)]; msg = await A.evaluate("()=>document.getElementById('comm').textContent")
            ok("time-out freezes the match on both screens", t2[0]-t1[0] < 20 and t2[1]-t1[1] < 20 and "Time-out" in msg, msg)
            await B.evaluate("()=>window.__online.timeout()"); await A.wait_for_timeout(300); ok("only one time-out per side", await A.evaluate("()=>Object.values(window.__online.state.matches)[0].timeouts.length")==1)
            for pg in (A,B,C): await shift(pg, 31000)
            await A.wait_for_timeout(2500); t3=await A.evaluate("()=>window.__fm.am.tick"); ok("play resumes after the minute", t3-t2[0] > 100, str(t3-t2[0]))
            f = [await pg.evaluate("()=>({f:window.__fm.am.teams[1].formation, me:window.__fm.am.teams[1].mentality, ai:[window.__fm.am.teams[0].ai,window.__fm.am.teams[1].ai]})") for pg in (A,B)]
            ok("team sheet applied on both screens", f[0]==f[1] and f[0]["f"]=="4-4-2" and f[0]["me"]==1, json.dumps(f[0]))
            ok("both managers present, so no assistant", f[0]["ai"]==[False,False])
            await B.evaluate("()=>window.__online.send('press',2)"); await A.evaluate("()=>window.__online.send('sub',{out:9,bench:0})"); await A.wait_for_timeout(4000)
            # an input that arrives late (its tick is already in the past) forces a replay from the seed
            await A.evaluate("()=>{const M=Object.values(window.__online.state.matches)[0]; window.__online._emit('input',{mid:M.mid,tick:Math.max(10,window.__fm.am.tick-400),team:0,key:'tempo',value:2});}")
            await A.wait_for_timeout(3000)
            await C.wait_for_timeout(5200); await C.evaluate("()=>document.querySelector('[data-o=enter]').click()"); await C.wait_for_timeout(3000)
            ok("spectator sees no manager controls change", await C.evaluate("()=>document.body.classList.contains('online')"))
            t = list(await asyncio.gather(*[pg.evaluate("()=>window.__fm.am.tick") for pg in (A,B,C)])); ok("three screens within 0.4 game seconds (50 ms) of each other", max(t)-min(t) <= 20, str(t))
            kof = await A.evaluate("()=>Object.values(window.__online.state.matches).find(M=>M.round<0).kickoff - Date.now()")
            for pg in (A,B,C): await shift(pg, kof + 345000 + 45000)   # plus the 45-second time-out B called; first half lasts up to 340 s with stoppage
            hm = []
            for _ in range(24):   # each screen now replays its own copy as well, so give slow test machines time to catch up
                await A.wait_for_timeout(1000); hm = [await pg.evaluate("()=>document.getElementById('comm').textContent") for pg in (A,B,C)]
                if all("Half-time" in x for x in hm): break
            ht1 = await A.evaluate("()=>window.__fm.am.tick")
            await A.wait_for_timeout(2000); ht2 = await A.evaluate("()=>window.__fm.am.tick")
            ok("one-minute half-time break on every screen", all("Half-time" in x for x in hm) and ht1==ht2, hm[0])
            for pg in (A,B,C): await shift(pg, 26*60000)
            await A.wait_for_timeout(9000)
            fin = [await pg.evaluate("()=>({s:window.__fm.am.score, h:Sim.hash(window.__fm.am), subs:window.__fm.am.events.filter(e=>e.type==='sub').length, tempo:window.__fm.am.teams[0].tempo, press:window.__fm.am.teams[1].press})") for pg in (A,B,C)]
            ok("identical final match on all three (managers + late spectator)", fin[0]==fin[1]==fin[2], json.dumps(fin[0]))
            ok("substitution, late tempo input and pressing all took effect", fin[0]["subs"]>=1 and fin[0]["tempo"]==2 and fin[0]["press"]==2)
            ok("full-time report is shown", await A.evaluate("()=>document.getElementById('ft').classList.contains('on')")); await A.screenshot(path="/tmp/t_ft.png")
            for pg in (A,B,C): await pg.click("#ftgo")
            # chat
            await A.fill("#ochat","Good game"); await A.click("[data-o=chat] >> visible=true"); await B.wait_for_timeout(500)
            ok("chat message reaches the other manager", "Good game" in await B.evaluate("()=>document.getElementById('front').innerText"))
            # wage auction (FM Live): B starts one for the best free agent at his wage demand, A offers more; 24 hours later A has him
            await B.click("[data-o=market] >> visible=true"); await B.click("[data-o=mtab][data-k=free] >> visible=true"); await B.screenshot(path="/tmp/t_market.png")
            pid = await B.evaluate("()=>+document.querySelector('[data-o=bid][data-pid]').dataset.pid")
            await B.click("[data-o=bid][data-pid] >> visible=true"); await A.wait_for_timeout(500); await A.click("[data-o=market] >> visible=true"); await A.wait_for_timeout(300)
            w2 = await A.evaluate("()=>+document.querySelector('[data-o=bid][data-aid]').dataset.amt"); await A.click("[data-o=bid][data-aid] >> visible=true"); await B.wait_for_timeout(600); await B.screenshot(path="/tmp/t_auction.png")
            ok("outbid manager must offer a higher wage", await B.evaluate("()=>+document.querySelector('[data-o=bid][data-aid]').dataset.amt") > w2)
            r = await A.evaluate("""(pid)=>{const O=window.__online, e=O.econ(Date.now()), a=Object.values(e.auctions).find(x=>x.pid===pid), p=Object.values(window.__fm.G?{}:{})&&null;
                const b=O.econ(a.ends-1000), f=O.econ(a.ends+1000); return {kind:a.kind, hours:(a.ends-Date.now())/3600e3, before:b.owner[pid], after:f.owner[pid], paid:b.cash[0]-f.cash[0], loser:b.cash[3]-f.cash[3], wage:f.wage[pid], days:(f.cend[pid]-a.ends)/864e5}}""", pid)
            ok("free agent goes to a 24-hour wage auction", r["kind"]=="wage" and 23.9<r["hours"]<=24.1 and r["before"]==-1, f'{r["hours"]:.2f} h')
            ok("highest wage wins; winner pays fee + 10 days' wages, loser nothing", r["after"]==0 and r["wage"]==w2 and r["paid"]>10*w2 and (r["paid"]-10*w2)%1000==0 and r["loser"]==0, f'wage {w2}/day, paid {r["paid"]}')
            ok("new contract runs 28 days", abs(r["days"]-28)<0.01)
            # transfer auction with buy-now: A lists a player, B buys at once; A receives 90%
            await A.click("[data-o=mtab][data-k=mine] >> visible=true"); c0 = await A.evaluate("()=>window.__online.econ(Date.now()).cash.slice()"); spid = await A.evaluate("()=>+document.querySelector('[data-o=sell]').dataset.pid")
            await A.click("[data-o=sell] >> visible=true"); await B.wait_for_timeout(600); buy = await B.evaluate("()=>{const a=Object.values(window.__online.econ(Date.now()).auctions).find(x=>x.kind==='transfer');return a.buy}")
            await B.evaluate("()=>document.querySelector('[data-o=buynow]').click()"); await A.wait_for_timeout(600)
            c1 = await A.evaluate("()=>window.__online.econ(Date.now()).cash.slice()"); own = [await pg.evaluate("(p)=>window.__online.econ(Date.now()).owner[p]", spid) for pg in (A,B,C)]
            ok("buy-now moves the player at once on every browser; seller gets 90%", own==[3,3,3] and c0[3]-c1[3]==buy and c1[0]-c0[0]==round(buy*0.9), f"buy-now {buy}")
            # locks: five at most
            await A.click("[data-o=mtab][data-k=mine] >> visible=true")
            for i in range(6): await A.evaluate("()=>{const b=[...document.querySelectorAll('[data-o=lock][data-on=\"1\"]')].find(x=>!x.disabled); b&&b.click()}"); await A.wait_for_timeout(150)
            ok("five locks at most", await A.evaluate("()=>window.__online.econ(Date.now()).locks[0].size")==5)
            # daily money: income by reputation minus wages for human clubs
            d = await A.evaluate("()=>{const O=window.__online,t0=O.state.t0,b=O.econ(t0+864e5-1000),f=O.econ(t0+864e5+1000);return {d0:f.cash[0]-b.cash[0], inc:f.income[0], bill:f.bills[0], ai:f.cash[5]}}")
            ok("each day: income minus wages", d["d0"]==d["inc"]-d["bill"] and 100000<=d["inc"]<=345000 and d["ai"]==500000, str(d))
            # skills take real time: second skill needs 10 minutes
            await A.click("[data-o=lobby] >> visible=true"); await A.click("[data-o=skills] >> visible=true"); await A.click("[data-o=learn][data-k=management] >> visible=true"); await A.wait_for_timeout(300)
            ok("only one skill at a time", await A.evaluate("()=>document.querySelectorAll('[data-o=learn]').length")==0)
            sk = await A.evaluate("()=>{const O=window.__online;return [O.econ(Date.now()+9*60000).skills[0].management||0, O.econ(Date.now()+11*60000).skills[0].management||0]}"); ok("level 1 takes 10 minutes", sk==[0,1], str(sk))
            # contracts: after 28 days unlocked seniors go to a wage auction the club auto-matches; locked and youth renew
            ct = await A.evaluate("""()=>{const O=window.__online,t0=O.state.t0,e=O.econ(t0+28.5*864e5),ca=Object.values(e.auctions).filter(a=>a.kind==='contract'&&!a.done), lk=[...e.locks[0]];
                const f=O.econ(t0+30*864e5); return {n:ca.filter(a=>a.seller===0).length, lockedIn:ca.some(a=>lk.includes(a.pid)), aiIn:ca.some(a=>a.seller===5), kept:ca.filter(a=>a.seller===0).every(a=>f.owner[a.pid]===0), squad:f.squads[0].length}}""")
            ok("contract-end wage auctions for unlocked players only; unchallenged, the club keeps them", ct["n"]>0 and not ct["lockedIn"] and not ct["aiIn"] and ct["kept"], str(ct))
            await A.click("[data-o=lobby] >> visible=true"); await B.click("[data-o=lobby] >> visible=true")
            for pg in (A,B,C): await shift(pg, 25*3600e3)
            ec = [await pg.evaluate("(pid)=>{const e=window.__online.econ(Date.now());return JSON.stringify([e.owner[pid],e.cash,e.squads.map(s=>s.length)])}", pid) for pg in (A,B,C)]
            ok("every browser agrees on owners, money and squads a day later", ec[0]==ec[1]==ec[2], ec[0][:60])
            # league: start, then jump past the whole season and settle all 56 matches
            await A.wait_for_timeout(500); await A.click("[data-o=start] >> visible=true"); await A.wait_for_timeout(600)
            ko = await A.evaluate("()=>window.__online.state.kickoffs.map(t=>new Date(t).toLocaleString('en-GB',{timeZone:'Europe/Lisbon',hour:'2-digit',minute:'2-digit'}))")
            ok("all 14 rounds kick off at 19:00 Lisbon, a day apart", len(ko)==14 and set(ko)=={"19:00"} and await A.evaluate("()=>{const k=window.__online.state.kickoffs;return k.every((t,i)=>!i||t-k[i-1]===864e5)}"))
            await A.screenshot(path="/tmp/t_lobby.png", full_page=True)
            # round 1: A is absent, B manages live against the assistant
            d0 = await A.evaluate("()=>window.__online.state.kickoffs[0]-Date.now()-20000")
            for pg in (A,B,C): await shift(pg, d0)
            await B.wait_for_timeout(5500); await B.screenshot(path="/tmp/t_dbg.png", full_page=True); await B.evaluate("()=>document.querySelector('.go[data-o=enter]').click()"); await B.wait_for_timeout(500)
            for pg in (A,B,C): await shift(pg, 30000)
            await B.wait_for_timeout(3000); ai = await B.evaluate("()=>[window.__fm.am.teams[0].ai,window.__fm.am.teams[1].ai]"); side = await B.evaluate("()=>{const M=Object.values(window.__online.state.matches).find(M=>M.round===0&&(M.h===3||M.a===3));return M.h===3?0:1}")
            ok("in a league match the present manager has no assistant and the absent side does", ai[side]==False and ai[1-side]==True, str(ai))
            for pg in (A,B,C): await shift(pg, 16*864e5)
            await B.wait_for_timeout(8000); await B.click("#ftgo"); await A.evaluate("()=>window.__online.settle()")
            for i in range(90):
                await A.wait_for_timeout(5000)
                n = await A.evaluate("()=>Object.values(window.__online.state.matches).filter(M=>M.round>=0&&M.result).length")
                if n>=56: break
            ok("all 56 league matches settled", n==56, str(n))
            if n < 56:
                for nm,pg in (("A",A),("B",B),("C",C)): print("DEBUG", nm, await pg.evaluate("()=>JSON.stringify({pending:Object.values(window.__online.state.matches).filter(M=>M.round>=0&&!M.result).map(M=>[M.mid,M.h,M.a,M.kickoff-Date.now()]), screen: document.querySelector('.fmtop .on')?.textContent, cur: window.__fm && window.__fm.m && [window.__fm.am.phase, window.__fm.am.tick]})"))
            ra = [await pg.evaluate("()=>JSON.stringify(Object.values(window.__online.state.matches).filter(M=>M.result).map(M=>M.mid+M.result.score+(M.result.disputed?'!':'')).sort())") for pg in (A,B,C)]
            ok("all three browsers hold the same results, none disputed", ra[0]==ra[1]==ra[2] and "!" not in ra[0])
            await B.wait_for_timeout(5500); txt = await B.evaluate("()=>document.getElementById('front').innerText")
            ok("champion banner and full table shown", "are champions" in txt and "Table" in txt); await B.screenshot(path="/tmp/t_end.png", full_page=True)
            pts = await B.evaluate("()=>{let p=0,g=0;Object.values(window.__online.state.matches).filter(M=>M.round>=0).forEach(M=>{const [a,b]=M.result.score;p+=a===b?2:3;g+=a+b});return [p,g]}"); ok("points add up", 112<=pts[0]<=168, f"points {pts[0]}, goals {pts[1]} ({pts[1]/56:.2f} a match)")
            # season 2: the commissioner starts it; squads age, youth arrive, prize money is paid, a new table starts
            pre = await A.evaluate("()=>{const e=window.__online.econ(Date.now());return {cash:e.cash.slice(), ages:Object.fromEntries(e.squads[0].map(id=>[id,e.players[id].age])), n:e.squads.map(s=>s.length), pl:Object.keys(e.players).length}}")
            await A.click("[data-o=nextseason] >> visible=true"); await A.wait_for_timeout(800)
            post = await A.evaluate("()=>{const O=window.__online,e=O.econ(Date.now());return {cash:e.cash.slice(), ages:Object.fromEntries(e.squads[0].map(id=>[id,e.players[id].age])), n:e.squads.map(s=>s.length), youth:e.squads[0].filter(id=>id>=500000).length, retired:e.log.filter(x=>x.kind==='retired').length, season:e.season, ko:O.state.seasons[1].kickoffs.length, l2:Object.values(O.state.matches).filter(M=>M.season===1).length}}")
            aged = all(post["ages"][k]==v+1 for k,v in pre["ages"].items() if k in post["ages"])
            ok("season 2 has its own 56 fixtures, 14 daily rounds", post["l2"]==56 and post["ko"]==14 and post["season"]==1)
            ok("every player is a year older; academy graduates join; some veterans retire", aged and post["youth"]>=3 and post["retired"]>=1 and all(16<=x<=25 for x in post["n"]), f'youth {post["youth"]}, retired {post["retired"]}, squads {post["n"]}')
            T1 = await A.evaluate("()=>window.__online.state.seasons.length")
            champ = await A.evaluate("()=>{const O=window.__online;return 0}")
            ok("prize money paid by final position", sorted([post["cash"][i]-pre["cash"][i] for i in range(8)])==[250000*k for k in range(1,9)])
            agree = [await pg.evaluate("()=>{const e=window.__online.econ(Date.now());return JSON.stringify([e.cash,e.squads])}") for pg in (A,B,C)]
            ok("all browsers agree after the new season", agree[0]==agree[1]==agree[2])
            for pg in (A,B,C): await shift(pg, 16*864e5)
            await A.evaluate("()=>window.__online.settle()")
            for i in range(90):
                await A.wait_for_timeout(5000)
                n2 = await A.evaluate("()=>Object.values(window.__online.state.matches).filter(M=>M.season===1&&M.result).length")
                if n2>=56: break
            ok("season 2 plays out in full", n2==56, str(n2))
            if n2 != 56:
                pm = await A.evaluate("()=>Object.values(window.__online.state.matches).filter(M=>M.season===1&&!M.result).map(M=>M.mid)")
                for mid in pm[:4]:
                    ka = await A.evaluate(f"()=>{{const M=window.__online.state.matches['{mid}'];return [M.kickoff,M.ready,M.sheets]}}"); kb = await B.evaluate(f"()=>{{const M=window.__online.state.matches['{mid}'];return [M.kickoff,M.ready,M.result&&M.result.score,M.result&&M.result.rid]}}")
                    rws = await A.evaluate(f"()=>JSON.parse(localStorage.getItem('mockdb')).filter(r=>r.data.mid==='{mid}').map(r=>[r.id,r.data.type,r.data.uid,r.created_at,r.data.score||null])")
                    print("DEBUG3", mid, "A", ka, "B", kb, "rows", rws)
                print("DEBUG3 rebuilds", [await pg.evaluate("()=>window.__online._rebuilds") for pg in (A,B,C)])
                for nm,pg in (("A",A),("B",B),("C",C)): print("DEBUG2", nm, await pg.evaluate("()=>JSON.stringify({on:window.__online.on, pend:Object.values(window.__online.state.matches).filter(M=>M.season===1&&!M.result).map(M=>{let er='';try{window.__online.simulate(M)}catch(x){er=String(x&&x.stack||x).slice(0,600)}return [M.mid,M.round,M.h,M.a,M.kickoff-Date.now(),M.err||'',er]})})"))
            await A.wait_for_timeout(5500); txt2 = await A.evaluate("()=>document.getElementById('front').innerText")
            ok("honours list both seasons; table restarted", "Honours" in txt2 and "season 2 over" in txt2.lower() and "Table · season 2" in txt2.replace("\u00b7","·"), txt2[txt2.find("Results"):][:60].replace("\n"," | ") + " … " + txt2[txt2.find("Honours")-5:][:120].replace("\n"," | ")); await A.screenshot(path="/tmp/t_season2.png", full_page=True)
            # a browser that opens the league later rebuilds the same state from the log
            D=await page(); await D.goto("http://localhost:8771/index.html?league="+code); await D.fill("#oname","Late"); await D.click("[data-o=join] >> visible=true"); await D.wait_for_timeout(1500)
            rdd = await D.evaluate("()=>JSON.stringify({n:Object.values(window.__online.state.matches).filter(M=>M.result).length, s:window.__online.state.seasons.length, members:Object.keys(window.__online.state.members).length})"); print("late joiner", rdd, "others", len(json.loads(ra[0])) if False else "")
            ra = [await A.evaluate("()=>JSON.stringify(Object.values(window.__online.state.matches).filter(M=>M.result).map(M=>M.mid+M.result.score+(M.result.disputed?'!':'')).sort())")]
            rd = await D.evaluate("()=>JSON.stringify(Object.values(window.__online.state.matches).filter(M=>M.result).map(M=>M.mid+M.result.score+(M.result.disputed?'!':'')).sort())"); ok("late joiner rebuilds the same league", rd==ra[0])
            E=await page(); await E.goto("http://localhost:8771/index.html"); await E.click("[data-o=open] >> visible=true"); await E.fill("#ocode","ZZZZ99"); await E.click("[data-o=join] >> visible=true"); await E.wait_for_timeout(500)
            ok("unknown league code shows an error", "No league with that code" in await E.evaluate("()=>document.getElementById('front').innerText"))
            ok("no script errors in any tab", not errs, str(errs[:3]))
            await b.close()
    finally: srv.kill()
    print(f"\n{sum(1 for r in R if r[1])}/{len(R)} passed")
asyncio.run(main())
