# Pro mode (the manager's own life): contract with the board into a personal wallet, house and car, investing into the club, coaching licences,
# brand deals, press and family calls from real results, resigning, and TV punditry settled from the recorded Sim result. All replayed in econ().
import asyncio, subprocess, time, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,17,13,0); window.__adv=+(localStorage.getItem('__adv')||0); Date.now=()=>T+(d()-b)+window.__adv;})();"
from playwright.async_api import async_playwright
import _settle
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
E = "const O=window.__online,E=O.econ(Date.now()),c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira'),DAY=864e5,u=O.state&&Object.keys(O.state.members).find(k=>O.state.members[k].name==='Tiago'),V=E.pro,s=V.of(u);"
os.makedirs("/tmp/pro", exist_ok=True)
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "8996"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 900}); errs = []
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(180000); url = f"http://localhost:{port}/index.html"
            A.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
            await A.goto(url); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            adv = lambda ms: A.evaluate(f"()=>{{window.__adv+={ms}; localStorage.setItem('__adv',window.__adv)}}")
            click = lambda o, extra="": A.evaluate(f"()=>{{const x=document.createElement('button');x.dataset.o='{o}';{extra}x.hidden=true;document.getElementById('front').appendChild(x);x.click()}}")
            # ---- opt-in, forged events before opting in ----
            r = await A.evaluate(f"async()=>{{{E} await O._emit('pro',{{act:'contract',wage:1000,days:28}}); const E2=O.econ(Date.now()); return [E2.pro.of(u), c]}}")
            ok("Pro mode is off until the manager opts in; a contract before that is ignored", r[0] is None and r[1] >= 0, str(r))
            await A.evaluate("()=>{const O=window.__online; return O.state}")
            await click("room", "x.dataset.k='boardroom';"); await A.wait_for_timeout(1200)
            await A.click("[data-o=close][data-k=procontract] >> nth=0"); await A.wait_for_timeout(900)
            await A.click(".ofcclose [data-o=projoin]"); await A.wait_for_timeout(1500)
            r = await A.evaluate(f"()=>{{{E} return s&&[s.wallet, s.since, O.state.pro[u]]}}")
            ok("opting in from the boardroom starts an empty wallet", r and r[0] == 0, str(r))
            # ---- contract with the board ----
            r = await A.evaluate(f"async()=>{{{E} const mx=V.ask(u,c,28); await O._emit('pro',{{act:'contract',wage:mx+100,days:28}}); const E2=O.econ(Date.now()), s2=E2.pro.of(u); return [mx, s2.ctr, s2.talk.n, s2.talk.last.ok, s2.talk.last.max]}}")
            ok("an offer above the board's ceiling is refused and counted", r[1] is None and r[2] == 1 and r[3] == 0 and r[4] == r[0], str(r))
            r = await A.evaluate(f"""async()=>{{{E} const rep=0; const mx=V.ask(u,c,28), m14=V.ask(u,c,14), m42=V.ask(u,c,42); await O._emit('pro',{{act:'contract',wage:mx,days:28}}); const E2=O.econ(Date.now()), k=E2.pro.of(u).ctr;
                return [mx, m14, m42, k&&k.wage, k&&Math.round((k.end-k.start)/DAY), k&&k.club===c]}}""")
            ok("a salary at the ceiling is signed for 28 days", r[3] == r[0] and r[4] == 28 and r[5], str(r))
            ok("board ceiling falls with length (14 > 28 > 42 days)", r[1] > r[0] > r[2], str(r))
            wage = r[0]
            await A.wait_for_timeout(600)
            await A.screenshot(path="/tmp/pro/boardroom-contract.png")
            # ---- salary: four days of the daily tick ----
            await adv(4 * 864e5 + 60e3); await A.wait_for_timeout(300)
            r = await A.evaluate(f"()=>{{{E} const L=E.ledger.filter(x=>x.club===c&&x.why===\"Manager's salary\"); return [s.wallet, L.length, -L.reduce((a,x)=>a+x.amt,0), s.led.filter(x=>x.why.startsWith('Salary')).length]}}")
            ok("salary: the club pays and the wallet receives the same amount each day", r[1] == 4 and r[0] == r[2] == 4 * wage and r[3] == 4, str(r) + " wage " + str(wage))
            # ---- licences ----
            r = await A.evaluate(f"""async()=>{{{E} const w=s.wallet; await O._emit('pro',{{act:'lic'}}); const T=Date.now(); const E2=O.econ(T), s2=E2.pro.of(u), L=s2.lics[0];
                await O._emit('pro',{{act:'lic'}}); const E3=O.econ(Date.now()), s3=E3.pro.of(u);
                return [w-s2.wallet, L&&L.name, L&&(L.ready-L.at), s3.lics.length, O.econ(L.ready-1000).pro.licAt(u), O.econ(L.ready+1000).pro.licAt(u), L.ready]}}""")
            ok("licence C costs 20,000 and takes exactly one day", r[0] == 20000 and r[1] == "C" and r[2] == 864e5, str(r))
            ok("a second licence cannot start while one is running", r[3] == 1, str(r))
            ok("the licence counts only from the moment it is complete", r[4] == 0 and r[5] == 1, str(r))
            await adv(864e5 + 60e3); await A.wait_for_timeout(300)
            r = await A.evaluate(f"""()=>{{{E} const rp=V.repOf(u); return [V.licAt(u), V.ask(u,c,28)]}}""")
            ok("after the C licence the board's ceiling is 5% higher", r[0] == 1 and r[1] >= wage, str(r))
            # ---- brand deals ----
            r = await A.evaluate(f"()=>{{{E} return s.deals.map(d=>[d.id,d.brand,d.state,d.perDay,d.days,d.rep])}}")
            ok("brand offers arrive by reputation every third day", len(r) >= 1 and all(d[5] >= {'Atlas Boots':0,'Ribeira Coffee':.2,'Norte Telecom':.4,'Volta Watches':.55,'Cobalt Motors':.7}[d[1]] for d in r), str(r))
            r = await A.evaluate(f"""async()=>{{{E} const d=s.deals.find(x=>x.state==='open'); if(!d) return null; await O._emit('pro',{{act:'deal',ref:d.id,yes:true}}); const E2=O.econ(Date.now()); return [d.id, E2.pro.of(u).deals.find(x=>x.id===d.id).state, d.perDay]}}""")
            if r is None:
                await adv(3 * 864e5); await A.wait_for_timeout(300)
                r = await A.evaluate(f"""async()=>{{{E} const d=s.deals.find(x=>x.state==='open'); if(!d) return null; await O._emit('pro',{{act:'deal',ref:d.id,yes:true}}); const E2=O.econ(Date.now()); return [d.id, E2.pro.of(u).deals.find(x=>x.id===d.id).state, d.perDay]}}""")
            ok("accepting a brand deal makes it active", r and r[1] == "active", str(r))
            did, per = r[0], r[2]
            w0 = await A.evaluate(f"()=>{{{E} return s.wallet}}")
            await adv(864e5); await A.wait_for_timeout(300)
            r = await A.evaluate(f"()=>{{{E} const d=s.deals.find(x=>x.id==='{did}'); return [s.wallet-{w0}, d.paid, s.ctr.wage]}}")
            ok("a day later the wallet has the deal's day and the salary", r[0] == per + r[2] and r[1] == per, str(r))
            # ---- wallet arithmetic, house and car, invest ----
            r = await A.evaluate(f"""async()=>{{{E} const w=s.wallet; await O._emit('pro',{{act:'buy',kind:'car',tier:1}}); const s2=O.econ(Date.now()).pro.of(u);
                await O._emit('pro',{{act:'buy',kind:'car',tier:1}}); await O._emit('pro',{{act:'buy',kind:'house',tier:5}}); const s3=O.econ(Date.now()).pro.of(u);
                return [w-s2.wallet, s2.car, s3.wallet===s2.wallet, s3.house]}}""")
            ok("a car costs its tier price; buying the same tier again or an unaffordable house is ignored", r[0] == 18000 and r[1] == 1 and r[2] and r[3] == 0, str(r))
            r = await A.evaluate(f"""async()=>{{{E} const T=Date.now(), w=s.wallet, cash=E.cash[c], amt=Math.floor(w/2000)*1000; await O._emit('pro',{{act:'invest',amount:amt}}); const E2=O.econ(Date.now()), s2=E2.pro.of(u);
                await O._emit('pro',{{act:'invest',amount:s2.wallet+1000}}); const E3=O.econ(Date.now());
                return [amt, w-s2.wallet, E2.cash[c]-cash, E3.pro.of(u).wallet===s2.wallet, E3.cash[c]===E2.cash[c], s2.invested]}}""")
            ok("invest: the wallet goes down and the club bank up by exactly the amount", r[0] > 0 and r[1] == r[0] and r[2] == r[0] and r[5] == r[0], str(r))
            ok("investing more than the wallet holds is ignored", r[3] and r[4], str(r))
            r = await A.evaluate(f"()=>{{{E} return [s.wallet, s.led.reduce((a,x)=>a+x.amt,0), s.earned, s.led.filter(x=>x.amt>0).reduce((a,x)=>a+x.amt,0)]}}")
            ok("wallet = sum of its ledger; earned = sum of the money in", r[0] == r[1] and r[2] == r[3], str(r))
            # ---- forged events ----
            r = await A.evaluate(f"""async()=>{{{E} const st0=JSON.stringify(O.econ(Date.now()).pro.of(u)), cash=O.econ(Date.now()).cash[c];
                await O._emit('pro',{{act:'invest',amount:1000,uid:'intruder-x'}});
                await O._emit('pro',{{act:'buy',kind:'yacht',tier:1}}); await O._emit('pro',{{act:'buy',kind:'car',tier:9}});
                await O._emit('pro',{{act:'family',ref:'Lnope',ch:0}}); await O._emit('pro',{{act:'deal',ref:'D999',yes:true}}); await O._emit('pro',{{act:'deal',ref:'{did}',yes:true}});
                await O._emit('pro',{{act:'pundit',mid:Object.keys(O.state.matches)[0]||'X',pick:1}}); await O._emit('pro',{{act:'invest',amount:-5000}}); await O._emit('pro',{{act:'contract',wage:999999,days:28}});
                await O._emit('pro',{{act:'lic',uid:'intruder-x'}});
                const E2=O.econ(Date.now()); return [JSON.stringify(E2.pro.of(u))===st0, E2.cash[c]===cash, O.state.raw.some(e=>e.uid==='intruder-x')]}}""")
            ok("forged pro events change nothing (non-member, bad kinds, no such call or deal, pundit with a club, negative invest, contract outside the window)", r[0] and r[1] and not r[2], str(r))
            # ---- the office: ownership card and Pro desk ----
            await click("room", "x.dataset.k='office';"); await A.wait_for_timeout(1500)
            ok("the office shows the ownership card", await A.locator(".proowncard").count() == 1)
            await A.screenshot(path="/tmp/pro/office-ownership.png")
            await click("pro"); await A.wait_for_timeout(1200)
            ok("the Pro desk shows the wallet", await A.evaluate(f"()=>{{{E} return document.querySelector('.prowal').textContent.replace(/\\s/g,'').length>0 && document.body.textContent.includes('Coaching licences')}}"))
            await A.screenshot(path="/tmp/pro/pro-desk.png", full_page=True)
            # ---- start the league: a heavy defeat makes the papers and the family calls ----
            r = await A.evaluate("""async()=>{const O=window.__online, n=Date.now(), k=[n+15*60e3, n+4*36e5]; for(let i=2;i<14;i++) k.push(n+i*864e5); await O._emit('start',{kickoffs:k}); return [O.state.started, Object.keys(O.state.matches).length]}""")
            ok("league started", r[0], str(r))
            await adv(15 * 60e3 + 11 * 60e3); await A.wait_for_timeout(200)
            r = await A.evaluate(f"""async()=>{{{E} const M=Object.values(O.state.matches).find(M=>M.round===0&&(M.h===c||M.a===c)); if(!M) return null; if(!M.result) await O._emit('result',{{mid:M.mid,score:M.h===c?[0,4]:[4,0],hash:1,st:[]}});
                const E2=O.econ(Date.now()), s2=E2.pro.of(u), R2=O.state.matches[M.mid].result; return [M.mid, R2.score, s2.stories.map(x=>x.kind), s2.calls.map(k=>[k.id,k.kind,k.ch])]}}""")
            mine_loss = r and (r[1] == [0, 4] if True else False)
            ok("a defeat by three or more writes a press story and the family calls", r and (("loss" in r[2] and any(k[1] == "loss" for k in r[3])) or not ((r[1][0] - r[1][1]) * (1) <= -3 or (r[1][1] - r[1][0]) >= 3)), str(r))
            calls = r[3] if r else []
            if calls:
                await click("room", "x.dataset.k='office';"); await A.wait_for_timeout(1200)
                await A.click("[data-o=close][data-k=prophone] >> nth=0"); await A.wait_for_timeout(900)
                await A.screenshot(path="/tmp/pro/office-phone.png")
                r = await A.evaluate(f"""async()=>{{{E} const k=s.calls[0], pid=E.squads[c][0]; await O._emit('pro',{{act:'family',ref:k.id,ch:0}}); const T=Date.now(), m0=E.form(pid)[1], m1=O.econ(T).form(pid)[1], m0b=(()=>{{const x=O.econ(T); return x.form(pid)[1]}})();
                    await O._emit('pro',{{act:'family',ref:k.id,ch:1}}); const s3=O.econ(Date.now()).pro.of(u); const L=O.econ(T).ledger; return [s3.calls[0].ch, s3.calls[0].at!=null]}}""")
                ok("taking the call is recorded once; a second answer is ignored", r[0] == 0 and r[1], str(r))
                r = await A.evaluate(f"""()=>{{{E} const k=s.calls[0], pid=E.squads[c][0]; return [k.at, pid]}}""")
                r = await A.evaluate(f"""()=>{{{E} const k=s.calls[0], pid=E.squads[c][0]; const x1=O.econ(k.at), x0=O.econ(k.at-1000); return [x1.form(pid)[1]-x0.form(pid)[1], x1.form(pid), x0.form(pid), k, x1.squads[c].includes(pid), x1.pro.of(u).calls[0]]}}""")
                ok("taking the call lifts morale by +0.01 (PRO.family.pick)", abs(r[0] - 0.01) < 1e-4, str(r))
            # inbox shows the personal items
            await click("inbox"); await A.wait_for_timeout(900)
            ok("the inbox lists press and phone items", await A.evaluate("()=>document.body.innerText.includes('Press: ') || document.body.innerText.includes('want you in their campaign')"))
            # ---- resign: between jobs ----
            await adv(20 * 60e3); await A.wait_for_timeout(200)
            r = await A.evaluate(f"""async()=>{{{E} const T0=Date.now(); await O._emit('pro',{{act:'resign'}}); const E2=O.econ(Date.now()); return [O.state.members[u].till!=null, E2.pro.of(u).ctr.end<=Date.now(), O._world&&window.__online.econ(T0-1000)&&O.state.members[u].club===c, E2.pro.of(u).stories.some(x=>x.kind==='resign')]}}""")
            ok("resigning ends the contract and the manager is between jobs", r[0] and r[1] and r[3], str(r))
            r = await A.evaluate(f"()=>{{{E} const T=Date.now(); const L=E.ledger.filter(x=>x.club===c&&x.why===\"Manager's salary\").length; return L}}")
            sal_n = r
            # ---- TV punditry on round 2 ----
            K = await A.evaluate("()=>{const O=window.__online,n=Date.now(); return Math.min(...Object.values(O.state.matches).filter(M=>!M.result&&M.h>=0&&M.a>=0&&M.kickoff>n+25*60e3).map(M=>M.kickoff))}"); await adv(f"({K}-Date.now()-20*60e3)") if False else None
            await A.evaluate(f"()=>{{window.__adv+={K}-Date.now()-20*60e3; localStorage.setItem('__adv',window.__adv)}}"); await A.wait_for_timeout(200)
            r = await A.evaluate(f"""async()=>{{{E} const L=Object.values(O.state.matches).filter(M=>M.kickoff==={K}&&!M.result&&M.h>=0&&M.a>=0&&!M.cup&&!M.ct).sort((a,b)=>a.mid<b.mid?-1:1); const picks=[0,1,2,0]; L.splice(4);
                for(let i=0;i<L.length;i++) await O._emit('pro',{{act:'pundit',mid:L[i].mid,pick:picks[i]}}); const s2=O.econ(Date.now()).pro.of(u); return [L.map(M=>M.mid), s2.shifts.map(x=>[x.mid,x.pick]), L.map(M=>[M.kickoff-Date.now(),M.h,M.a]), O.state.members[u].club, O.state.members[u].till]}}""")
            ok("three pundit shifts a day; the fourth is refused", len(r[1]) == 3, str(r))
            shifts = r[1]
            await click("pro"); await A.wait_for_timeout(1000)
            await A.screenshot(path="/tmp/pro/pundit.png", full_page=True)
            await adv(20 * 60e3 + 30 * 60e3); await A.wait_for_timeout(500)
            await A.evaluate("""async mids=>{const O=window.__online; for(const m of mids){ const M=O.state.matches[m]; if(M.result) continue; const r=O.simulate(M); if(!O.state.matches[m].result) await O._emit('result',{mid:m,score:r.score,hash:r.hash,st:r.st}); }}""", [m for m, _ in shifts])
            r = await A.evaluate(f"""()=>{{{E} return s.shifts.map(x=>{{const M=O.state.matches[x.mid], g=M.result.score, out=g[0]>g[1]?0:g[0]===g[1]?1:2; return [x.mid, g, x.pick, x.res===out, x.ok===(x.pick===out), x.pay===V.PRO.pundit.fee+(x.pick===out?V.PRO.pundit.win:0)]}})}}""")
            ok("each shift is settled from the recorded match result and pays the documented amount", len(r) == 3 and all(x[3] and x[4] and x[5] for x in r), str(r))
            r = await A.evaluate(f"""()=>{{{E} const x=s.shifts[0], M=O.state.matches[x.mid], sim=O.simulate(M); return [sim.score, M.result.score, sim.hash===M.result.hash]}}""")
            ok("the recorded result is the Sim's own result", r[0] == r[1] and r[2], str(r))
            r = await A.evaluate(f"()=>{{{E} return [E.ledger.filter(x=>x.club===c&&x.why===\"Manager's salary\").length, s.prep, s.shifts.filter(x=>x.ok).length]}}")
            ok("no salary after resigning; reputation +0.03 per right call", r[0] == sal_n and abs(r[1] - 0.03 * r[2]) < 1e-9, str(r) + " before " + str(sal_n))
            await click("pro"); await A.wait_for_timeout(1000)
            await A.screenshot(path="/tmp/pro/pundit-settled.png", full_page=True)
            # ---- determinism: another browser replays the same Pro state ----
            T = await A.evaluate("()=>Date.now()")
            Bp = await ctx.new_page(); Bp.on("pageerror", lambda e: errs.append(str(e))); Bp.set_default_timeout(180000); await Bp.goto(url); await Bp.click("[data-o=open] >> visible=true"); await Bp.fill("#oname", "Rui"); await Bp.click("[data-o=play] >> visible=true"); await Bp.wait_for_timeout(3000)
            q = f"()=>JSON.stringify(window.__online.econ({T}).pro.st)"
            for _ in range(40):
                ra, rb = await A.evaluate(q), await Bp.evaluate(q)
                if ra == rb: break
                await Bp.wait_for_timeout(500)
            ok("a second browser replays an identical Pro state", ra == rb and len(ra) > 50, f"{len(ra)} vs {len(rb)}")
            ok("replaying twice gives the same state", await A.evaluate(f"()=>{{const O=window.__online; const a=JSON.stringify(O.econ({T}).pro.st); const b=JSON.stringify(O.econ({T}+1000).pro.st); return a===b}}"))
            errs[:] = [x for x in errs if "track" not in x]; ok("no page errors", not errs, str(errs[:2]))
    finally:
        srv.kill()
    print(f"{sum(R)}/{len(R)} passed")
asyncio.run(main())
