# Medicals on signings: a deterministic grade from age, injury history, condition and a seeded roll; a failed medical gives the buyer 24 hours to
# withdraw (full refund, player back on the market), renegotiate (rule-based cut; a human seller accepts or rejects) or sign anyway. All replayed in econ().
import asyncio, subprocess, time, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,17,13,0); window.__adv=+(localStorage.getItem('__adv')||0); Date.now=()=>T+(d()-b)+window.__adv;})();"
from playwright.async_api import async_playwright
import _settle
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
E = "const O=window.__online,E=O.econ(Date.now()),c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira'),DAY=864e5;"
# pick a free agent who will fail his medical when the 24-hour wage auction ends, and bid his wage
SIGN = E + """const skip=new Set(arg||[]); const now=Date.now(), end=now+DAY+60e3; const fa=Object.values(E.players).filter(p=>E.owner[p.id]===-1&&!skip.has(p.id)&&!Object.values(E.auctions).some(A=>A.pid===p.id&&!A.done));
  const V=p=>window.Career.value(p)+10*E.wage[p.id]; const cand=fa.map(p=>[p,E.medGrade(p.id,end)]).filter(([p,g])=>g&&g.fail&&V(p)<E.cash[c]*0.6).sort((a,b)=>V(a[0])-V(b[0]));
  if(!cand.length) return null; const p=cand[0][0], g=cand[0][1]; await O._emit('bid',{pid:p.id,amount:E.wage[p.id],max:E.wage[p.id]}); return [p.id, g, E.cash[c]];"""
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "8993"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 900}); errs = []
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(120000); url = f"http://localhost:{port}/index.html"
            await A.goto(url); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            adv = lambda ms: A.evaluate(f"()=>{{window.__adv+={ms}; localStorage.setItem('__adv',window.__adv)}}")
            # ---- 1. a failed medical on a free-agent signing, then withdraw ----
            r1 = await A.evaluate(f"async arg=>{{{SIGN}}}", [])
            ok("found a free agent who will fail his medical", r1 is not None, str(r1 and r1[1]))
            pid, g = r1[0], r1[1]
            await adv(864e5 + 120e3); await A.wait_for_timeout(300)
            r = await A.evaluate(f"(pid)=>{{{E} const m=E.meds[E.medOf[pid]]; return m&&{{buyer:m.buyer===c, own:E.owner[pid]===c, grade:m.grade, score:m.score, fail:m.fail, paid:m.paid, fee:m.fee, wage:m.wage, kind:m.kind}}}}", pid)
            ok("winning the auction runs a medical on the buyer's side", r and r["buyer"] and r["own"] and r["fail"] and r["kind"] == "wage", str(r))
            ok("grade is deterministic: the preview before the auction equals the recorded grade", r and r["grade"] == g["grade"] and abs(r["score"] - g["score"]) < 1e-9, f"{g['grade']} {g['score']} vs {r and r['score']}")
            ok("the paid amount is the fee plus 10 days' wages", r and r["paid"] == r["fee"] + 10 * r["wage"], str(r))
            r = await A.evaluate(f"(pid)=>{{{E} const g=E.medGrade; const M=E.MED; const x=E.meds[E.medOf[pid]]; const s=Math.round((M.base+x.age+x.hist+x.cnd+M.roll*x.roll)*1000)/1000; const E2=O.econ(Date.now()+5000); const y=E2.meds[E2.medOf[pid]]; return [s===x.score, JSON.stringify(x)===JSON.stringify(y), x.age===Math.round(Math.max(0,x.years-M.ageFrom)*M.perYear*1000)/1000]}}", pid)
            ok("score is the sum of its rules, and a second replay gives the same record", all(r), str(r))
            # forged events
            r = await A.evaluate(f"""async pid=>{{{E} const cash=E.cash[c], st=JSON.stringify(E.meds[E.medOf[pid]]);
                await O._emit('medical',{{pid,act:'withdraw',uid:'intruder-x'}});          // not a member: dropped by the allow-list
                await O._emit('medical',{{pid,act:'accept'}});                             // only the seller may accept a cut
                const other=E.squads[c===0?1:0][0]; await O._emit('medical',{{pid:other,act:'withdraw'}});   // no medical for that player
                const E2=O.econ(Date.now()); return [E2.cash[c]===cash, JSON.stringify(E2.meds[E2.medOf[pid]])===st, E2.owner[pid]===c, O.state.raw.some(e=>e.uid==='intruder-x')]}}""", pid)
            ok("forged medical events are ignored (non-member, wrong role, no medical)", r[0] and r[1] and r[2] and not r[3], str(r))
            # inbox + report panel
            await A.evaluate("()=>{const x=document.createElement('button');x.dataset.o='inbox';x.hidden=true;document.getElementById('front').appendChild(x);x.click()}"); await A.wait_for_timeout(800)
            ok("the inbox lists the failed medical", await A.evaluate("()=>document.body.innerText.includes('Medical: ')"))
            await A.evaluate(f"()=>{{const x=document.createElement('button');x.dataset.o='medrep';x.dataset.pid='{pid}';x.hidden=true;document.getElementById('front').appendChild(x);x.click()}}"); await A.wait_for_timeout(2500)
            r = await A.evaluate(f"(pid)=>{{{E} const m=E.meds[E.medOf[pid]]; const el=document.querySelector('.medrep'); return el&&[el.dataset.grade===m.grade, document.querySelector('.medscore').textContent===m.score.toFixed(3), document.querySelectorAll('.medacts button').length, !!document.querySelector('.medrep .m3d')]}}", pid)
            ok("medical report panel shows the econ grade, score, three choices and the treatment bed", r and r[0] and r[1] and r[2] == 3 and r[3], str(r))
            await A.screenshot(path="/tmp/medteam/medical-report.png")
            r = await A.evaluate(f"async pid=>{{{E} const m=E.meds[E.medOf[pid]], cash=E.cash[c]; document.querySelector('.medacts [data-act=withdraw]').click(); await new Promise(r=>setTimeout(r,1500)); const E2=O.econ(Date.now()), m2=E2.meds[E2.medOf[pid]], led=E2.ledger.filter(x=>x.club===c&&x.why.startsWith('Medical failed')); return [m2.outcome, E2.owner[pid], led.length&&led[0].amt===m.paid, E2.cash[c]-cash, m.paid]}}", pid)
            ok("withdraw: full refund booked, player back with the free agents", r[0] == "withdrawn" and r[1] == -1 and r[2], str(r))
            ok("withdraw: cash goes up by exactly what was paid", r[3] == r[4], str(r))
            await A.screenshot(path="/tmp/medteam/medical-withdrawn.png")
            r = await A.evaluate(f"async pid=>{{{E} const cash=E.cash[c]; await O._emit('medical',{{pid,act:'withdraw'}}); return O.econ(Date.now()).cash[c]===cash}}", pid)
            ok("a second withdraw (replayed refund) is ignored", r)
            # ---- 2. renegotiate with no seller: the cut is applied at once by rule ----
            r2 = await A.evaluate(f"async arg=>{{{SIGN}}}", [pid])
            pid2 = r2[0]; await adv(864e5 + 120e3); await A.wait_for_timeout(300)
            r = await A.evaluate(f"async pid=>{{{E} const m=E.meds[E.medOf[pid]]; if(!m) return null; const cash=E.cash[c]; await O._emit('medical',{{pid,act:'renego'}}); const E2=O.econ(Date.now()), m2=E2.meds[E2.medOf[pid]], cut=Math.round(m.fee*E.MED.cut[m.grade]/1000)*1000; return [m2.outcome, m2.ask&&m2.ask.cut, cut, E2.cash[c]-cash, E2.owner[pid]===c]}}", pid2)
            ok("renegotiate: rule-based cut refunded and he signs", r and r[0] == "renegotiated" and r[1] == r[2] and r[3] == r[2] and r[4], str(r))
            # ---- 3. sign anyway, and a decision after the 24 hours is ignored ----
            r3 = await A.evaluate(f"async arg=>{{{SIGN}}}", [pid, pid2])
            pid3 = r3[0]; await adv(864e5 + 120e3); await A.wait_for_timeout(300)
            r = await A.evaluate(f"async pid=>{{{E} const cash=E.cash[c]; await O._emit('medical',{{pid,act:'sign'}}); const E2=O.econ(Date.now()); return [E2.meds[E2.medOf[pid]].outcome, E2.cash[c]===cash, E2.owner[pid]===c]}}", pid3)
            ok("sign anyway: no money moves, he stays", r[0] == "signed" and r[1] and r[2], str(r))
            r4 = await A.evaluate(f"async arg=>{{{SIGN}}}", [pid, pid2, pid3])
            pid4 = r4[0]; await adv(864e5 + 120e3); await adv(864e5 + 60e3); await A.wait_for_timeout(300)
            r = await A.evaluate(f"async pid=>{{{E} const cash=E.cash[c]; await O._emit('medical',{{pid,act:'withdraw'}}); const E2=O.econ(Date.now()); return [E2.meds[E2.medOf[pid]].outcome, E2.cash[c]===cash, E2.owner[pid]===c]}}", pid4)
            ok("after 24 hours a withdraw is ignored: the deal stands", r[0] is None and r[1] and r[2], str(r))
            # ---- 4. a transfer from a human seller: renegotiate, the seller rejects, the buyer withdraws ----
            code = await A.evaluate("()=>window.__online.code")
            B = await ctx.new_page(); B.on("pageerror", lambda e: errs.append(str(e))); B.set_default_timeout(120000); await B.goto(url); await B.click("[data-o=open] >> visible=true"); await B.fill("#oname", "Rui"); await B.click("[data-o=play] >> visible=true"); await B.wait_for_timeout(3000)
            if await B.locator("#lbcname").count(): await B.fill("#lbcname", "Clube Medtest"); await B.click("[data-o=mkclub]"); await B.wait_for_timeout(2500)
            EB = "const O=window.__online,E=O.econ(Date.now()),c=O._world().clubs.map(x=>x.name).indexOf('Clube Medtest'),a=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira');"
            r = await B.evaluate(f"""async()=>{{{EB} if(c<0) return null; const CR=window.Career; const L=E.squads[c].map(id=>E.players[id]).map(p=>[p,CR.fair(p),E.medGrade(p.id,Date.now()+20e3)]).filter(([p,F,g])=>g.fail&&Math.ceil(F.lo/1000)*1000<=F.hi&&Math.ceil(F.lo/1000)*1000<E.cash[a]*0.8).sort((x,y)=>x[1].lo-y[1].lo);
                for(const [p,F] of L.slice(0,6)){{ const st=Math.ceil(Math.max(F.lo, E.eco2&&Date.now()>=E.ECO2_T?E.eco2.minFee(p.id):0)/1000)*1000; await O._emit('list',{{pid:p.id,start:st,buy:st}}); const E2=O.econ(Date.now()); const A=Object.values(E2.auctions).find(x=>x.pid===p.id&&!x.done); if(A) return [p.id, A.aid, st, E2.cash[c]]; }} return 'none'}}""")
            ok("a second manager joins and lists a player who will fail a medical", isinstance(r, list) and r[1], str(r))
            if isinstance(r, list) and r[1]:
                tp, aid, price, bcash0 = r
                await A.wait_for_function("aid=>{const X=window.__online.econ(Date.now()); return !!X.auctions[aid]}", arg=aid, timeout=20000)
                r = await A.evaluate(f"""async([pid,aid])=>{{{E} const cash=E.cash[c]; await O._emit('buynow',{{aid}}); const E2=O.econ(Date.now()), m=E2.meds[E2.medOf[pid]]; return m&&[m.kind, m.fail, m.paid, cash-E2.cash[c], m.got, m.seller]}}""", [tp, aid])
                ok("buy now runs a medical: transfer, failed, buyer paid the price", r and r[0] == "transfer" and r[1] and r[2] == price and r[3] == price, str(r))
                got = r[4] if r else 0
                r = await A.evaluate(f"async pid=>{{{E} const cash=E.cash[c]; await O._emit('medical',{{pid,act:'renego'}}); const E2=O.econ(Date.now()), m=E2.meds[E2.medOf[pid]]; return [m.ask&&m.ask.state, E2.cash[c]===cash, m.outcome]}}", tp)
                ok("renegotiate with a human seller waits for his answer", r[0] == "pending" and r[1] and r[2] is None, str(r))
                await B.wait_for_timeout(1500)
                r = await B.evaluate(f"""async pid=>{{{EB} for(let k=0;k<60;k++){{ const X=O.econ(Date.now()), m=X.meds[X.medOf[pid]]; if(m&&m.ask) break; await new Promise(r=>setTimeout(r,250)); }} await O._emit('medical',{{pid,act:'withdraw'}}); const E1=O.econ(Date.now()); const own=E1.owner[pid]; await O._emit('medical',{{pid,act:'reject'}}); const E2=O.econ(Date.now()); return [own===a, E2.meds[E2.medOf[pid]].ask.state]}}""", tp)
                ok("the seller cannot withdraw for the buyer, but can reject the cut", r[0] and r[1] == "rejected", str(r))
                await A.wait_for_timeout(1500)
                await A.evaluate("async pid=>{const O=window.__online; for(let k=0;k<60;k++){ const X=O.econ(Date.now()), m=X.meds[X.medOf[pid]]; if(m.ask.state==='rejected') break; await new Promise(r=>setTimeout(r,250)); }}", tp)
                r = await A.evaluate(f"""async pid=>{{{E} const s=O._world().clubs.map(x=>x.name).indexOf('Clube Medtest'), ca=E.cash[c], cs=E.cash[s], m=E.meds[E.medOf[pid]]; await O._emit('medical',{{pid,act:'withdraw'}}); const E2=O.econ(Date.now()), back=Object.values(E2.auctions).find(x=>x.pid===pid&&!x.done);
                    return [E2.cash[c]-ca, m.paid, cs-E2.cash[s], m.got, E2.owner[pid]===s, !!back&&back.start===m.start&&back.buy===m.buy]}}""", tp)
                ok("withdraw after a rejection: buyer refunded the full price, seller returns what he received", r[0] == r[1] and r[2] == r[3], str(r))
                ok("the player goes back to the seller and onto the market at the same prices", r[4] and r[5], str(r))
            # ---- 5. another browser replays the same medicals ----
            await A.wait_for_timeout(1500)
            q = "()=>{const E=window.__online.econ(Date.now()); return JSON.stringify(Object.values(E.meds).map(m=>[m.id,m.grade,m.score,m.outcome,m.ask&&m.ask.cut,m.ask&&m.ask.state]))}"
            for _ in range(60):
                ra, rb = await A.evaluate(q), await B.evaluate(q)
                if ra == rb: break
                await B.wait_for_timeout(500)
            ok("a second browser replays identical medicals", ra == rb and len(json.loads(ra)) >= 4, str([x for x in zip(json.loads(ra),json.loads(rb)) if x[0]!=x[1]])+" lens "+str((len(json.loads(ra)),len(json.loads(rb)))))
            errs[:] = [x for x in errs if "track" not in x]; ok("no page errors", not errs, str(errs[:2]))
    finally:
        srv.kill()
    print(f"{sum(R)}/{len(R)} passed")
asyncio.run(main())
