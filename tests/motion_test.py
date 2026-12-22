# The menu motion system (js/motion.js, css/motion.css) on desktop: transitions really run, go the right way, never swallow a click, keep the bars still, stay out of the way with reduced motion.
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); PORT = sys.argv[1] if len(sys.argv) > 1 else "9760"
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]; PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,22,13,0); Date.now=()=>T+(d()-b);})();"
from playwright.async_api import async_playwright
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
SCR = "()=>document.getElementById('front').dataset.scr"
async def enter(b, **kw):
    ctx = await b.new_context(viewport={"width": 1470, "height": 920}, **kw)
    for s in (MOCK, PIN, SHIFT): await ctx.add_init_script(s)
    A = await ctx.new_page(); A.errs = []; A.on("pageerror", lambda e: A.errs.append(str(e))); A.set_default_timeout(30000)
    await A.goto(f"http://localhost:{PORT}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
    await A.fill("#lbcname", "Atletico Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_selector(".rvbt button", timeout=30000)
    await A.click(".rvbt button >> text=Skip"); await A.click(".rvsum .go"); await A.wait_for_selector("#rvl", state="detached", timeout=15000); await A.wait_for_timeout(900)
    await A.evaluate("()=>{window.__vt=[]; const o=document.startViewTransition&&document.startViewTransition.bind(document); if(o) document.startViewTransition=f=>{const v=o(f); const r={mo:document.documentElement.dataset.mo,dx:document.documentElement.style.getPropertyValue('--mo-dx'),end:0}; window.__vt.push(r); v.ready.then(()=>r.ready=1).catch(()=>{}); v.finished.then(()=>r.end=1).catch(()=>{}); return v}}")
    return A
async def go(A, o, wait=900): await A.click(f".wssec [data-o={o}]"); await A.wait_for_timeout(wait); return await A.evaluate(SCR)
async def main():
    srv = subprocess.Popen(["python3", "-m", "http.server", PORT, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); A = await enter(b); L = "()=>window.__vt[window.__vt.length-1]"
            ok("the squad reveal hands over to the club", await A.evaluate(SCR) == "overview", await A.evaluate(SCR))
            s = await go(A, "market"); v = await A.evaluate(L); ok("a section change runs a transition, to the right", s == "market" and v and v.get("ready") and v["dx"] == "34px", v)
            s = await go(A, "squad"); v = await A.evaluate(L); ok("going back along the menu runs to the left", s == "squad" and v["dx"] == "-34px", v)
            n = await A.evaluate("()=>window.__vt.length"); await A.click("#front .mnpage tr[data-o=player], #front .mnpage [data-o=player]"); await A.wait_for_timeout(900); v = await A.evaluate(L); ok("opening a player goes deeper", v["mo"] == "deep" and await A.evaluate("()=>window.__vt.length") == n + 1, v)
            X = []
            for o in ("overview", "office", "squad", "lobby", "market", "club"): await go(A, o, 700); X.append(await A.evaluate("()=>{const r=document.querySelector('#front .fmtop').getBoundingClientRect(); return [Math.round(r.left),Math.round(r.top),Math.round(r.width)]}"))
            ok("the top bar keeps one place on every section", all(x == X[0] for x in X), X)
            for o in ("overview", "squad", "market", "club", "lobby"): await A.click(f".wssec [data-o={o}]"); await A.wait_for_timeout(60)
            await A.wait_for_timeout(1000); ok("five quick clicks: the last one wins, none is lost", await A.evaluate(SCR) == "lobby", await A.evaluate(SCR))
            await A.wait_for_timeout(2500); ok("nothing is left behind after a change", await A.evaluate("()=>!document.documentElement.classList.contains('mo-nav')&&!document.querySelector('[style*=view-transition-name]')"))
            await go(A, "squad"); await A.evaluate("()=>{const p=document.querySelector('#front .mnpage [data-o=player]').dataset.pid; const t=document.createElement('button'); t.dataset.o='player'; t.dataset.pid=p; t.hidden=true; document.getElementById('front').prepend(t); t.click(); t.remove()}"); await A.wait_for_timeout(500); ok("a scripted click on a throw-away button still opens the player", await A.locator(".wpact > summary").count() == 1)
            await go(A, "office"); ok("the office fills the window", await A.evaluate("()=>{const r=document.querySelector('.ofcroom').getBoundingClientRect(); return r.left<=0&&r.right>=innerWidth}"))
            await go(A, "squad"); ok("the room behind the page is visible", await A.evaluate("()=>{const e=document.querySelector('#front>.fmscene.feel .fsimg'); return !!e&&getComputedStyle(e).visibility==='visible'}"))
            c = await A.evaluate("()=>{const L=c=>{const v=c.map(x=>{x/=255;return x<=.03928?x/12.92:Math.pow((x+.055)/1.055,2.4)});return .2126*v[0]+.7152*v[1]+.0722*v[2]}; const e=document.querySelector('#front .mnpage th')||document.querySelector('#front .mnpage small'); const m=getComputedStyle(e).color.match(/[\\d.]+/g).map(Number); return (L(m.slice(0,3))+.05)/(L([40,44,48])+.05)}"); ok("quiet labels stay readable over the room (3:1 or better on the lightest panel)", c >= 3, round(c, 2))
            ok("sounds: a press and a move are heard", await A.evaluate("()=>{const l=MO.log||[]; return l.includes('press')&&l.includes('next')&&l.includes('back')}"))
            k = await A.evaluate("()=>{localStorage.setItem('fml-uisnd','0'); const n=MO.log.length; MO.sound('ok'); const q=MO.log.length===n; localStorage.setItem('fml-uisnd','1'); return q}"); ok("the sound switch silences them", k)
            await A.evaluate("()=>document.activeElement&&document.activeElement.blur()"); await A.keyboard.press("Tab"); await A.keyboard.press("Tab"); await A.keyboard.press("Tab"); await A.wait_for_timeout(500); r = True
            try: await A.wait_for_function("()=>{const g=document.querySelector('#moring.on'),a=document.activeElement; if(!g||a===document.body) return false; const r=g.getBoundingClientRect(),q=a.getBoundingClientRect(); return Math.abs(r.left-q.left)<6&&Math.abs(r.top-q.top)<6}", timeout=6000)
            except Exception: r = False
            ok("the keyboard ring sits on the focused control", r)
            await go(A, "overview"); await A.click("#front .mnpage [data-o=enter] >> visible=true"); await A.wait_for_timeout(330); w = await A.evaluate("()=>document.getElementById('mowipe').classList.contains('on')"); await A.wait_for_timeout(2200); ok("into a match behind the match-day sheet, which leaves", w and await A.evaluate("()=>document.body.classList.contains('inmatch')&&!document.getElementById('mowipe').classList.contains('on')"))
            ok("no page errors", not [e for e in A.errs if "wch.track" not in e], A.errs[:3]); await A.context.close()
            A = await enter(b, reduced_motion="reduce"); s = await go(A, "market"); ok("reduced motion: the page changes with no transition and no sheet", s == "market" and await A.evaluate("()=>window.__vt.length===0&&!document.getElementById('mowipe')")); await A.context.close(); await b.close()
    finally: srv.terminate()
    print(f"{sum(R)} passed, {len(R) - sum(R)} failed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
