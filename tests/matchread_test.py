# Why the match ended so, one decision a day, watching someone else's match, and passes that can be read.
import asyncio, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _open import game
R = []; OUT = os.environ.get("OUT", "/tmp/v/a")
def ok(n, c, x=""): R.append(bool(c)); print("PASS" if c else "FAIL", n, x, flush=True)
async def main():
    async def ff(a, ms): await a.evaluate('ms=>{const d=Date.now;Date.now=()=>d.call(Date)+ms}', int(ms))
    async with game(1600, 900, now="2026,11,27,15,0", init=["window.__stRand=()=>0;try{localStorage.setItem('fm-st3d','0')}catch(e){}"]) as g:
        a = g.A; ev = a.evaluate; await a.wait_for_timeout(5000)
        for t in ("^Skip$", "^Go to my office"): await ev("r=>{const b=[...document.querySelectorAll('button')].filter(e=>e.offsetParent).find(e=>new RegExp(r).test(e.textContent.trim())); b&&b.click()}", t); await a.wait_for_timeout(1500)
        await g.quiet(); await g.go("home", 2500); await a.wait_for_timeout(500)
        ok("the home page asks for one decision", await a.locator(".tdx").count() == 1 and await a.locator(".tdx [data-td]").count() >= 2, await ev("()=>(document.querySelector('.td-d')||{}).innerText")); await g.shot(OUT + "/M1.png")
        n0 = await ev("()=>JSON.stringify(FMToday.list().L.map(x=>x.k))"); print(n0)
        k = await ev("()=>{const b=[...document.querySelectorAll('.tdx [data-td]')].find(b=>!b.dataset.o);b.click();return b.innerText}"); await a.wait_for_timeout(1800)
        ok("the answer is kept for today", await a.locator(".td-d.done").count() == 1 and await a.locator(".tdx [data-td]").count() == 0, k); await g.go("home", 1500); ok("and is still there after leaving the page", await a.locator(".td-d.done").count() == 1); await g.shot(OUT + "/M2.png")
        # somebody else's match
        r = await ev("()=>{const X=FMFeatX,c=X.myClub(),L=Object.values(X.S().matches).filter(M=>M.round===0&&!M.ct&&!M.cup).sort((a,b)=>a.kickoff-b.kickoff),o=L.find(M=>M.h!==c&&M.a!==c),m=L.find(M=>M.h===c||M.a===c);return [o.mid,o.kickoff-X.now(),m.mid,m.kickoff-X.now()]}")
        await ff(a, max(0, r[1] - 4000)); await a.wait_for_timeout(800); await g.go("enter", 1500, mid=r[0]); await ff(a, 9000); await a.wait_for_timeout(2500); await ev("()=>{for(const q of ['#intro .iskip','#imskip','#st3skip']){const b=document.querySelector(q);b&&b.click()}}"); await a.wait_for_timeout(1500)
        vis = await ev("()=>[...document.querySelectorAll('button')].filter(e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);return r.width&&r.bottom<=innerHeight+2&&s.visibility!=='hidden'&&+s.opacity}).map(e=>(e.innerText||e.getAttribute('aria-label')||'').trim()).filter(Boolean)"); await g.shot(OUT + "/M3.png")
        ok("a spectator has no manager's buttons", not [v for v in vis if any(w in v for w in ("Tactics", "Team talk", "Ready", "Touchline", "Assistant coach", "Balanced"))], str(vis))
        # my own match, to the end
        await g.go("home", 1200) if False else None; await ev("()=>{const b=document.getElementById('lobby');b&&b.click()}"); await a.wait_for_timeout(1500); await g.go("enter", 2000, mid=r[2]); await a.wait_for_timeout(2000)
        ok("my own match has them", not await ev("()=>document.body.classList.contains('watching')"))
        for i in range(120):
            await ff(a, 45000); await a.wait_for_timeout(1200)
            if await ev("()=>document.getElementById('ft').classList.contains('on')"): break
        await a.wait_for_function("()=>document.querySelector('#wlft .why')", timeout=200000); w = await ev("()=>{const e=document.querySelector('#wlft .why');return e&&e.innerText}"); await g.shot(OUT + "/M4.png"); ok("full time says why", bool(w), str(w))
        await a.click('#ftgo'); await a.wait_for_timeout(1500); ok('Continue closes the full-time page', await ev("()=>!document.getElementById('wlft').classList.contains('on')&&!!document.querySelector('.frhome')")); await ff(a, 60000); await a.wait_for_timeout(1500); await g.go("home", 2500); await a.wait_for_timeout(1500)
        ok("the home page remembers it", await ev("()=>{const e=document.querySelector('.td-w');return !!e&&!e.hidden&&!!e.innerText}"), await ev("()=>(document.querySelector('.td-w')||{}).innerText")); await g.shot(OUT + "/M5.png")
        await ff(a, 20 * 3600e3); await a.wait_for_timeout(2500); await g.go("home", 2500); print(await ev("()=>[document.getElementById('front').dataset.scr,!!document.querySelector('.frhome'),!!document.querySelector('.tdx'),JSON.stringify(FMToday.load()),JSON.stringify(FMToday.list().L.map(x=>x.k))]")); ok("tomorrow asks something new", await a.locator(".tdx [data-td]").count() >= 2, await ev("()=>(document.querySelector('.td-d')||{}).innerText"))
        # a match nobody watched here: worked out in the background
        await ev("()=>localStorage.removeItem('fml-why')"); await g.go("mgrep", 1500, mid=r[2])
        for _ in range(150):
            if await a.locator("#front .why").count(): break
            await a.wait_for_timeout(1000)
        ok("the match report works it out by itself", await a.locator("#front .why").count() == 1, await ev("()=>(document.querySelector('#front .why')||{}).innerText")); await g.shot(OUT + "/M6.png")
        e = [x for x in g.errs if "wch.track" not in x]; ok("no page errors", not e, str(e[:3]))
    print(f"{sum(R)} / {len(R)}"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
