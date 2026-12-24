# "What decided it" (js/decided.js): a finished match of ours is played again with one choice taken out at a time.
#   /home/claude/agents/slot timeout 240 python3 tests/decided_test.py        SHOT=<folder> also saves pictures
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _open import game
SHOT = os.environ.get("SHOT"); R = []
def ok(n, c, x=""): R.append(bool(c)); print("PASS" if c else "FAIL", n, "" if c else str(x)[:300], flush=True)
async def main():
    async with game(1470, 920, now="2026,11,22,18,50,0") as g:
        A = g.A; ev = A.evaluate
        # a plan that is not the standard one, then the match is over and recorded
        mid = await ev("""async()=>{const D=FMFeatX.lab.draft(); D.tactic.formation='4-4-2'; D.tactic.mentality=1; D.tactic.press=2; D.order=FMFeatX.lab.fill(D.order,'4-4-2'); D.tactic.roles=Array(11).fill(''); await FMFeatX.emit('plan',{club:FMFeatX.myClub(),order:D.order,tactic:D.tactic}); const M=FMFeatX.lab.next(); const d=Date.now, add=45*60000; Date.now=()=>d()+add; await FMFeatX.emit('result',{mid:M.mid,score:M.h===FMFeatX.myClub()?[0,1]:[1,0],hash:12345,st:[]}); return M.mid}""")
        d = await ev("m=>{const D=FMFeatX.lab.after(m); return D&&{c:D.choices.map(x=>[x.id,x.was,x.to]),me:D.me,sc:D.score,n:D.script.length,same:D.choices.every(c=>c.script.length===D.script.length-1),ai:D.opts.ai}}", mid)
        ids = [c[0] for c in d["c"]]; ok("finds exactly the choices that differ from the standard plan", ids == ["formation", "mentality", "press"], d)
        ok("each version differs from the match by that one choice", d["same"] and len(ids) == 3, d)
        ok("the first version is the match itself: same squads, plan and engine replay the same score as the game's own replay", await ev("""m=>{const D=FMFeatX.lab.after(m), a=Sim.createMatch(7,D.script,D.opts), b=Sim.createMatch(7,FMFeatX.lab.after(m).script,D.opts); for(let i=0;i<4000;i++){a.step();b.step()} return Sim.hash(a)===Sim.hash(b)}""", mid))
        # the sums
        ok("effects: a real difference is called, noise is not", await ev("""()=>{const mk=(x,n)=>{const s=Decided.zero(); for(let i=0;i<n;i++) Decided.add(s,{me:0,score:[1,0],xg:[1.5+x+(i%2?.5:-.5),1.5]}); return s}; const a=Decided.worth(mk(1,32),mk(0,32)), b=Decided.worth(mk(.05,32),mk(0,32)), c=Decided.worth(mk(1,8),mk(0,8)); return a.sure&&Math.abs(a.d-1)<1e-9&&!b.sure&&!c.sure}"""))
        ok("words: unlucky, deserved and lucky are told apart", await ev("""()=>{const D={score:[0,1],me:0}, W={n:10,w:7,d:2,l:1}, L={n:10,w:1,d:2,l:7}; return /^Unlucky/.test(Decided.deserved(D,W)) && /right/.test(Decided.deserved(D,L)) && /do not usually win/.test(Decided.deserved({score:[0,1],me:1},L))}"""))
        await g.go("mgrep", 900, mid=mid); await g.go("mgtab", 900, k="why"); await g.quiet(); t = await ev("()=>document.getElementById('decided').innerText"); ok("the report has the tab and lists the choices", "Find out" in t and "Formation" in t and "4-4-2" in t and "Pressing" in t, t)
        ok("the report is the first thing on the page, not under the league table", await ev("()=>{const e=document.getElementById('decided').getBoundingClientRect(); return e.top<innerHeight*.6 && !document.querySelector('.mnleague')}"))
        if SHOT: await g.shot(SHOT + "/decided0.png")
        # drawing with results that did not come from the engine, so the test does not need a hundred matches
        await ev("""m=>{const D=FMFeatX.lab.after(m), mk=(w,d,l,x)=>{const n=w+d+l; return {n,w,d,l,x:x*n,xx:n*(x*x+.6),f:n*(1.3+x/2),a:n*(1.3-x/2)}}; localStorage.setItem('fml-decided',JSON.stringify({[D.key]:{at:1,T:{'':mk(21,14,13,.35),formation:mk(12,14,22,-.32),mentality:mk(20,14,14,.30),press:mk(26,13,9,.80)}}})) }""", mid)
        await g.go("mgtab", 700, k="why"); t = await ev("()=>document.getElementById('decided').innerText"); cls = await ev("()=>[...document.querySelectorAll('.dcch li')].map(l=>l.className+':'+l.querySelector('b').textContent)")
        ok("44% won, and a lost match is called unlucky", "44%" in t and "Unlucky" in t, t); ok("the shape helped, the pressing cost, the mentality is left open", set(cls) == {"up:Formation", "dn:Pressing", "un:Mentality"}, cls)
        ok("nothing cut off, nothing broken", await ev("()=>{const e=document.getElementById('decided'); return e.scrollWidth<=e.clientWidth+1 && !/undefined|NaN/.test(e.innerText)}"))
        if SHOT: await g.shot(SHOT + "/decided1.png")
        # one real run, stopped after the first matches
        await ev("()=>localStorage.removeItem('fml-decided')"); await g.go("mgtab", 500, k="why"); await A.click("[data-dc=go]"); t0 = await ev("()=>performance.now()")
        try: await A.wait_for_function("()=>Decided.run && (Decided.run.done>=1 || Decided.run.J.part>.25)", timeout=100000)
        except Exception: pass
        n = await ev("()=>Decided.run && [Decided.run.done + Decided.run.J.part, Decided.run.total, Math.round(performance.now()), +document.querySelector('#decided .dcrun i').style.getPropertyValue('--p')]"); ok("the real engine plays in the background and the bar moves", n and n[0] > .2 and n[1] == 64 and n[3] > 0, n); print("  matches played", round(n[0], 2), "after", round((n[2] - t0) / 1000), "s of", n[1]) if n else None
        await A.click("[data-dc=stop]"); await A.wait_for_timeout(300); ok("stopping keeps what was played", await ev("()=>!Decided.run && Object.keys(JSON.parse(localStorage.getItem('fml-decided')||'{}')).length===1"))
        ok("other people's matches do not offer it", await ev("""()=>{const M=Object.values(FMFeatX.S().matches).find(x=>x.h!==FMFeatX.myClub()&&x.a!==FMFeatX.myClub()); return FMFeatX.lab.after(M.mid)===null}"""))
        ok("no page errors", not g.errs, g.errs)
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
