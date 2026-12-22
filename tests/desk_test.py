# js/desk.js in a browser: options, controller, connection line, clear kits, calm motion; and nothing asks another server for code or fonts.
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); PORT = sys.argv[1] if len(sys.argv) > 1 else "9771"; SHOT = os.environ.get("SHOT")
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]; PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,22,13,0); Date.now=()=>T+(d()-b);})();"
PAD = """(()=>{const g={id:'Xbox Wireless Controller (045e)',index:0,connected:true,mapping:'standard',buttons:Array.from({length:17},()=>({pressed:false,value:0})),axes:[0,0,0,0]};let on=false;
 navigator.getGamepads=()=>on?[g]:[]; window.__pad={on(){on=true;const e=new Event('gamepadconnected');e.gamepad=g;dispatchEvent(e);},off(){on=false},async tap(i){const f=()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)));g.buttons[i]={pressed:true,value:1};await f();g.buttons[i]={pressed:false,value:0};await f();}};})();"""
from playwright.async_api import async_playwright
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
async def enter(A, url):
    await A.goto(url); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
    await A.fill("#lbcname", "Atletico Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(3000)
    for t in ("^Skip$", "Go to my office"): await A.evaluate("r=>{const b=[...document.querySelectorAll('button')].find(e=>new RegExp(r).test(e.textContent.trim())); b&&b.click()}", t); await A.wait_for_timeout(1200)
SCR = "()=>document.getElementById('front').dataset.scr"
async def main():
    srv = subprocess.Popen(["python3", "-m", "http.server", PORT, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1470, "height": 920}); errs = []; out = []
            for s in (MOCK, PIN, SHIFT, PAD): await ctx.add_init_script(s)
            A = await ctx.new_page(); A.set_default_timeout(30000); A.on("pageerror", lambda e: errs.append(str(e))); A.on("request", lambda r: out.append(r.url) if not r.url.startswith(("http://localhost", "data:", "blob:")) else None)
            await enter(A, f"http://localhost:{PORT}/index.html")
            ok("no code, fonts or pictures from other servers", not out, out[:3]); ok("the interface fonts are ours", await A.evaluate("async()=>{await document.fonts.load('700 20px \"Barlow Condensed\"');return document.fonts.check('700 20px \"Barlow Condensed\"')&&[...document.fonts].some(f=>f.status==='loaded')}"))
            # options
            await A.click("#front [data-o=wsset0] >> visible=true"); await A.wait_for_timeout(350); ok("the top bar opens options", await A.locator("#dkopt").count() == 1)
            if SHOT: await A.screenshot(path=SHOT + "/opt-display.png")
            tabs = await A.locator("#dkopt [role=tab]").all_text_contents(); ok("the options have every page once", tabs == ["Display", "Sound", "Match", "Controls", "Chat", "Mods", "About"], tabs)
            await A.click("#dkopt [role=tab] >> text=Match"); await A.click("#dkopt [data-dk=zoomstyle][data-v=cut]"); ok("zoom style is set", await A.evaluate("()=>localStorage.getItem('fm-zoomstyle')") == "cut")
            await A.click("#dkopt [data-dk=clearkits][data-v='1']"); k = await A.evaluate("()=>['#c8102e','#0b0b0b'].map(c=>{const r=DK.kits({c1:c},{c1:'#1d6b2f',c2:'#ffffff',num:'c2'});return Math.abs(DK.lum(c)-DK.lum(r.c1))})"); ok("clear kits: red v green and black v green end up far apart in lightness", min(k) >= 40, k)
            ok("clear kits leaves a good pair alone", await A.evaluate("()=>{const x={c1:'#ffffff'};return DK.kits({c1:'#10131a'},x)===x}"))
            for t in ("Sound", "Controls", "About"):
                await A.click(f"#dkopt [role=tab] >> text={t}")
                if SHOT: await A.wait_for_timeout(100); await A.screenshot(path=f"{SHOT}/opt-{t.lower()}.png")
            await A.click("#dkopt [data-dk=credits]") if os.path.exists(ROOT + "/licences.txt") else None
            rep = await A.evaluate("()=>DK.report()"); ok("the problem report has no names in it", "Tiago" not in rep and "Ribeira" not in rep and "Press to response" in rep)
            if SHOT: print(rep)
            await A.keyboard.press("Escape"); await A.wait_for_timeout(300); ok("Esc closes options and the focus goes back", await A.locator("#dkopt").count() == 0 and await A.evaluate("()=>document.activeElement.dataset.o==='wsset0'"))
            # controller
            await A.evaluate("()=>__pad.on()"); await A.wait_for_timeout(200); ok("the button hints appear", await A.locator("#dkpad").is_visible())
            s0 = await A.evaluate(SCR); await A.evaluate("()=>__pad.tap(5)"); await A.wait_for_timeout(900); s1 = await A.evaluate(SCR); await A.evaluate("()=>__pad.tap(5)"); await A.wait_for_timeout(900); s2 = await A.evaluate(SCR); ok("RB walks through the sections", len({s0, s1, s2}) == 3, [s0, s1, s2])
            await A.evaluate("()=>__pad.tap(4)"); await A.wait_for_timeout(900); ok("LB goes back one", await A.evaluate(SCR) == s1)
            # can the d-pad reach everything? walk the focus graph from the first stop on several pages
            for scr in ("overview", "squad", "training", "market"):
                await A.evaluate("o=>{const t=document.createElement('button');t.dataset.o=o;t.hidden=true;document.getElementById('front').prepend(t);t.click();t.remove()}", scr); await A.wait_for_timeout(1500)
                r = await A.evaluate("""()=>{document.getElementById('front').scrollTop=0;const L=DK.pool(),S=new Set([L[0]]),Q=[L[0]];while(Q.length){const a=Q.pop();for(const d of ['up','down','left','right']){const n=DK.near(a,L,d);if(n&&!S.has(n)){S.add(n);Q.push(n)}}}return [S.size,L.length,L.filter(x=>!S.has(x)).slice(0,5).map(x=>(x.textContent||x.tagName).trim().slice(0,24))]}""")
                ok(f"the d-pad reaches everything on {scr}", r[1] > 5 and r[0] >= r[1] * .98, r)
            await A.evaluate("()=>__pad.tap(13)"); await A.evaluate("()=>__pad.tap(13)"); await A.wait_for_timeout(300); ok("the d-pad moves a visible marker", await A.locator(".dkcur").count() == 1)
            if SHOT: await A.screenshot(path=SHOT + "/pad.png")
            await A.evaluate("()=>__pad.tap(9)"); await A.wait_for_timeout(300); ok("Menu opens options", await A.evaluate("()=>DK.open")); t0 = await A.evaluate("()=>document.querySelector('#dkopt [role=tab][aria-selected=true]').dataset.v"); await A.evaluate("()=>__pad.tap(5)"); ok("RB changes the options tab", await A.evaluate("()=>document.querySelector('#dkopt [role=tab][aria-selected=true]').dataset.v") != t0); await A.evaluate("()=>__pad.tap(1)"); await A.wait_for_timeout(300); ok("B closes it", not await A.evaluate("()=>DK.open"))
            await A.mouse.move(300, 300); await A.mouse.move(420, 380); await A.wait_for_timeout(100); ok("touching the mouse puts the hints away", not await A.locator("#dkpad").is_visible())
            # connection
            await ctx.route("https://ytkfiuqubskhenrdmmeu.supabase.co/**", lambda r: r.abort()); await A.evaluate("()=>{Object.defineProperty(window,'FML_CONFIG',{value:{url:'https://ytkfiuqubskhenrdmmeu.supabase.co'},configurable:true})}"); await A.evaluate("async()=>{for(let i=0;i<2;i++)await fetch('https://ytkfiuqubskhenrdmmeu.supabase.co/x').catch(()=>{})}"); await A.wait_for_timeout(50); down = await A.evaluate("()=>DK.net.down")
            await ctx.unroute("https://ytkfiuqubskhenrdmmeu.supabase.co/**"); await ctx.route("https://ytkfiuqubskhenrdmmeu.supabase.co/**", lambda r: r.fulfill(status=200, body="ok", headers={"access-control-allow-origin": "*"})); await A.evaluate("async()=>{await fetch('https://ytkfiuqubskhenrdmmeu.supabase.co/x').catch(()=>{})}"); await A.wait_for_timeout(50); ok("a lost league server is announced, then taken back", down and not await A.evaluate("()=>DK.net.down"), down)
            # calm motion
            await A.evaluate("()=>DK.options('display')"); await A.click("#dkopt [data-dk=calm][data-v='1']"); ok("calm motion answers like the system setting, at once", await A.evaluate("()=>matchMedia('(prefers-reduced-motion: reduce)').matches && document.documentElement.classList.contains('calm')")); await A.keyboard.press("Escape")
            errs2 = [e for e in errs if "track" not in e]; ok("no page errors", not errs2, errs2[:3]); await b.close()
    finally: srv.terminate()
    print(f"{sum(R)} passed, {len(R) - sum(R)} failed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
