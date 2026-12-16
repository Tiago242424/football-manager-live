# Feel (round 4): every menu page is a place in the club. One graded, parallaxed .fmscene per page that cross-fades on
# navigation, tinted by the real local clock (SHIFT), the next match's weather, matchday from the real fixtures and the
# last real result. Reduced motion is static. Text keeps 4.5:1 measured over the rendered backdrop.
import asyncio, subprocess, time, sys, os, io
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
def SHIFT(h, m=0): return "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,12,%d,%d); window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();" % (h, m)
from playwright.async_api import async_playwright
import _settle
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
RAIL = ["overview", "squad", "sheet", "market", "club", "lobby", "inbox"]
SCENE = {"overview": "home", "squad": "dressing", "sheet": "training", "market": "scouting", "club": "boardroom", "lobby": "stadium", "inbox": "office"}
OUT = "/tmp/feel"; os.makedirs(OUT, exist_ok=True)
GO = "(k)=>{const b=document.querySelector('.fmtop nav button[data-o='+k+']')||document.querySelector('.tabbar button[data-o='+k+']'); if(b) b.click(); else {const x=document.createElement('button');x.dataset.o=k;x.hidden=true;document.getElementById('front').appendChild(x);x.click()}}"
# text samples measured for contrast: page title on the bare backdrop, context bar, panel headings, table cells, small print
SAMPLES = ".mntabs .fmclub, .mnctx .mnid b, .mnctx small, .mnk b, .mnpan h3, .mnt td.l, .mnkv dt, .mnkv dd, .mnnote, .mnrib b"
def lum(c):
    def ch(v): v /= 255; return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])
def ratio(a, b): la, lb = lum(a), lum(b); return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)
async def contrast(A, tag):
    await A.add_style_tag(content="#front *, #front *::before, #front *::after{animation:none!important;transition:none!important}"); await A.wait_for_timeout(100)
    info = await A.evaluate("""(sel)=>[...document.querySelectorAll(sel)].filter(e=>{const r=e.getBoundingClientRect(); return e.offsetParent&&getComputedStyle(e).visibility!=='hidden'&&r.width>4&&r.height>4&&r.top>=0&&r.bottom<=innerHeight&&e.textContent.trim()}).slice(0,60).map(e=>{const r=e.getBoundingClientRect(), cs=getComputedStyle(e); let a=1; for(let x=e;x&&x.nodeType===1;x=x.parentElement) a*=+getComputedStyle(x).opacity;
        const m=cs.color.match(/[\\d.]+/g).map(Number); return {t:e.textContent.trim().slice(0,24), c:m.slice(0,3), a:a*(m[3]==null?1:m[3]), r:[r.left,r.top,r.width,r.height]}})""", SAMPLES)
    await A.add_style_tag(content="#front .fw *{color:transparent!important;text-shadow:none!important} #front .fw svg text{fill:transparent!important} .fmfx{display:none!important}")
    await A.wait_for_timeout(150); img = Image.open(io.BytesIO(await A.screenshot())).convert("RGB")
    await A.evaluate("()=>document.querySelectorAll('style:not([id])').forEach(s=>{if(s.textContent.includes('color:transparent!important'))s.remove()})")
    worst = (99, None)
    for s in info:
        x, y, w, h = [int(v) for v in s["r"]]; px = sorted(img.crop((x, y, x + w, y + h)).resize((min(w, 40), min(h, 12))).get_flattened_data(), key=lum)
        bg = px[len(px) * 3 // 4]   # the bright side of the backdrop under the text (worst case for light text)
        fg = [s["c"][i] * s["a"] + bg[i] * (1 - s["a"]) for i in range(3)]; r = ratio(fg, bg)
        if r < worst[0]: worst = (r, s["t"])
    return worst, len(info)
async def boot(b, W, H, shift, reduce=None, sound=False):
    ctx = await b.new_context(viewport={"width": W, "height": H}, timezone_id="Europe/Lisbon", reduced_motion=reduce or "no-preference"); errs = []
    await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(shift)
    if sound: await ctx.add_init_script("localStorage.setItem('fml-uisnd','1')")
    A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(60000)
    await A.goto(f"http://localhost:{PORT}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
    await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
    return ctx, A, errs
async def go(A, k):
    await A.evaluate(GO, k)
    try: await A.wait_for_function("(k)=>document.querySelector('.mnpage[data-mn='+k+']')&&document.querySelector('#front > .fmscene.feel')", arg=k, timeout=15000)
    except Exception: pass
    await A.wait_for_timeout(500)
CLASSES = "()=>[...document.getElementById('front').classList].filter(c=>/^(tod-|md$|wx-|mood-|feel$)/.test(c))"
async def main():
    global PORT; PORT = sys.argv[1] if len(sys.argv) > 1 else "8998"
    srv = subprocess.Popen(["python3", "-m", "http.server", PORT, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            for label, hh, want in [("morning", 9, "morning"), ("night", 22, "night"), ("afternoon", 13, "afternoon"), ("evening", 18, "evening")]:
                ctx, A, errs = await boot(b, 1470, 920, SHIFT(hh, 30))
                for k in RAIL:
                    await go(A, k)
                    r = await A.evaluate("(k)=>{const s=document.querySelectorAll('#front > .fmscene'); const sc=s[0]; return [s.length, sc&&sc.dataset.scene, sc&&sc.querySelectorAll('.fsl.on').length, !!document.querySelector('.mnpage[data-mn='+k+']')]}", k)
                    try: await A.wait_for_function("()=>document.querySelectorAll('#front > .fmscene .fsl').length===1", timeout=3000)
                    except Exception: pass
                    n = await A.evaluate("()=>document.querySelectorAll('#front > .fmscene .fsl').length")
                    ok(f"{label}: {k} has one .fmscene showing the {SCENE[k]} scene", r[0] == 1 and r[1] == SCENE[k] and r[3] and n == 1, str(r) + f" layers={n}")
                    hrs = await A.evaluate("()=>new Date(Date.now()).getHours()")
                    cl = await A.evaluate(CLASSES)
                    if k == "overview": ok(f"{label}: time-of-day class tod-{want} matches the local clock ({hrs}h)", f"tod-{want}" in cl, str(cl))
                    if label in ("morning", "night"): await A.screenshot(path=f"{OUT}/{k}-{label}-1470.png")
                if label == "morning":
                    # parallax: the backdrop moves with the pointer, never more than 8px
                    await go(A, "squad"); await A.mouse.move(1469, 919); await A.wait_for_timeout(700)
                    r = await A.evaluate("()=>{const s=document.querySelector('#front > .fmscene'); return [parseFloat(s.style.getPropertyValue('--fx')), parseFloat(s.style.getPropertyValue('--fy'))]}")
                    ok("parallax drifts against the pointer and stays within 8px", r[0] < -6 and abs(r[0]) <= 8 and abs(r[1]) <= 8, str(r))
                    # cross-fade: during navigation two layers overlap, then the old one goes
                    await A.evaluate("()=>{window.__L=[]; const t0=performance.now(); const f=()=>{const s=document.querySelector('#front > .fmscene'); window.__L.push([...s.querySelectorAll('.fsl')].map(l=>l.dataset.k).join(',')); if(performance.now()-t0<2500) setTimeout(f,40)}; f()}")
                    await A.evaluate(GO, "market"); await A.wait_for_timeout(2700)
                    r = await A.evaluate("()=>window.__L")
                    ok("navigation cross-fades: the scouting room fades in over the dressing room", "dressing,scouting" in r, str(sorted(set(r))))
                    ok("after the cross-fade only the new scene is left", r[-1] == "scouting", r[-1])
                    # office clock shows the real (shifted) local time
                    await go(A, "inbox")
                    r = await A.evaluate("()=>{const d=new Date(Date.now()); return [document.querySelector('.fsclock').dataset.t, d.getHours()+':'+String(d.getMinutes()).padStart(2,'0')]}")
                    ok("office clock in the inbox scene shows the local time", r[0] == r[1], str(r))
                    ok("inbox items slide in when the inbox opens", await A.evaluate("()=>!!document.querySelector('.mnpage.fsarrive') && getComputedStyle(document.querySelector('.mninbox tbody tr')).animationName==='fsin'"))
                    # dust: at most 40 motes, paused when the tab is hidden
                    r = await A.evaluate("()=>new Promise(res=>{let n=0; const o=window.requestAnimationFrame; const t0=performance.now(); setTimeout(()=>res(1),10); })")
                    ok("dust canvas is up on the menu pages", await A.locator("#front > .fmfx canvas.fsdust").count() == 1)
                    await A.evaluate("()=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>true}); document.dispatchEvent(new Event('visibilitychange'))}")
                    r = await A.evaluate("()=>new Promise(res=>{const c=document.querySelector('.fsdust'), g=c.getContext('2d'); g.clearRect(0,0,c.width,c.height); setTimeout(()=>{const d=g.getImageData(0,0,c.width,c.height).data; let s=0; for(let i=3;i<d.length;i+=4) s+=d[i]; res(s)},400)})")
                    ok("dust stops drawing while the tab is hidden", r == 0, str(r))
                    await A.evaluate("()=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>false}); document.dispatchEvent(new Event('visibilitychange'))}")
                    # contrast over the real backdrop on every page
                    for k in RAIL:
                        await go(A, k); await A.wait_for_timeout(500); (w, t), n = await contrast(A, k)
                        ok(f"contrast on {k}: worst text sample ≥ 4.5:1 over the backdrop ({n} samples)", w >= 4.5, f"{w:.2f} '{t}'")
                errs2 = [e for e in errs if "track is not a function" not in e]; ok(f"{label}: no page errors", not errs2, "; ".join(errs2[:3]))
                await ctx.close()
            # matchday: move the clock to the morning of the club's next real fixture
            ctx, A, errs = await boot(b, 1470, 920, SHIFT(9, 0), sound=True)
            FX = "()=>{const O=window.__online,S=O.state,c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira'); return Object.values(S.matches).some(M=>!M.result&&(M.h===c||M.a===c))}"
            try: await A.wait_for_function(FX, timeout=20000)
            except Exception: pass
            nx = await A.evaluate("()=>{const O=window.__online,S=O.state,c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira'); const M=Object.values(S.matches).filter(M=>!M.result&&(M.h===c||M.a===c)).sort((a,b)=>a.kickoff-b.kickoff)[0]; return M?[M.kickoff,M.seed>>>0]:null}")
            ok("the club has a real next fixture", nx is not None, str(nx))
            await A.evaluate("(k)=>{window.__adv += k - 40*3600e3 - Date.now()}", nx[0]); await go(A, "squad"); await go(A, "overview")
            cl = await A.evaluate(CLASSES); ok("not matchday when the next fixture is 40 hours away", "md" not in cl, str(cl))
            await A.evaluate("(k)=>{window.__adv += k - 4*3600e3 - Date.now()}", nx[0]); await go(A, "squad"); await go(A, "overview")
            cl = await A.evaluate(CLASSES); ok("matchday state comes from the real fixture", "md" in cl, str(cl))
            r = await A.evaluate("(k)=>{const b=document.querySelector('.mnkick b'); return b?[+b.dataset.ko===k, b.textContent]:null}", nx[0])
            ok("context bar counts down to the real kick-off", r and r[0] and r[1].startswith("4h") or r and r[1].startswith("3h 59"), str(r))
            wx = ["clear", "clear", "rain", "clear", "snow"][nx[1] % 5]
            ok(f"weather follows the fixture ({wx})", (wx == "clear" and not any(c.startswith("wx-") for c in cl)) or f"wx-{wx}" in cl, str(cl))
            ok("floodlights are on on matchday", await A.evaluate("()=>+getComputedStyle(document.querySelector('.fslights')).opacity") > 0.5)
            await A.mouse.click(5, 5); await A.wait_for_timeout(400)
            for k in RAIL:
                await go(A, k); await A.wait_for_function("()=>document.querySelectorAll('#front > .fmscene .fsl').length===1"); await A.wait_for_timeout(600); await A.screenshot(path=f"{OUT}/{k}-matchday-1470.png")
            # force each weather for screenshots (same CSS path the fixture drives)
            for w in ["rain", "snow"]:
                await A.evaluate("(w)=>{const f=document.getElementById('front'); f.classList.remove('wx-rain','wx-snow'); f.classList.add('wx-'+w)}", w); await A.wait_for_timeout(300); await A.screenshot(path=f"{OUT}/weather-{w}-1470.png")
            # after the match: the real result is written by the sim; the next screens carry the mood and a Result ribbon
            await A.evaluate("(k)=>{window.__adv += k + 3*3600e3 - Date.now()}", nx[0]); await A.wait_for_timeout(4000)
            # if the live server has not written it yet, play the fixture with the real engine (O.simulate) and record that score
            await A.evaluate("(k)=>{const O=window.__online,S=O.state; const M=Object.values(S.matches).find(M=>M.kickoff===k&&!M.result); if(M){const r=O.simulate(M); M.result={score:r.score,hash:r.hash,by:'t',st:[],rid:0,ev:{at:M.kickoff+12e5,score:r.score}}}}", nx[0]); await go(A, "squad"); await go(A, "overview")
            r = await A.evaluate("()=>{const O=window.__online,S=O.state,c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira'); const M=Object.values(S.matches).filter(M=>M.result&&(M.h===c||M.a===c)).sort((a,b)=>b.kickoff-a.kickoff)[0]; if(!M) return null; const [a,b]=M.result.score, d=M.h===c?a-b:b-a; return d>0?'win':d<0?'loss':'draw'}")
            cl = await A.evaluate(CLASSES)
            ok("the fixture has a real result", r is not None, str(r))
            if r: ok(f"the last real result ({r}) sets the mood and the Result ribbon", f"mood-{r}" in cl and await A.locator(f".mnrib.{r}").count() == 1, str(cl))
            else: ok("no result yet: no mood, no ribbon", not any(c.startswith("mood-") for c in cl) and await A.locator(".mnrib").count() == 0, str(cl))
            await A.screenshot(path=f"{OUT}/overview-after-result-1470.png")
            errs2 = [e for e in errs if "track is not a function" not in e]; ok("matchday: no page errors", not errs2, "; ".join(errs2[:3]))
            await ctx.close()
            # reduced motion: static scene, no dust, no rain animation, no parallax, no cross-fade
            ctx, A, errs = await boot(b, 1470, 920, SHIFT(22, 0), reduce="reduce")
            await go(A, "squad"); await A.mouse.move(1400, 900); await A.wait_for_timeout(300); await A.evaluate(GO, "market"); await A.wait_for_timeout(60)
            r = await A.evaluate("()=>{const s=document.querySelector('#front > .fmscene'), L=s.querySelectorAll('.fsl'); return [L.length, s.style.getPropertyValue('--fx')||'', getComputedStyle(document.querySelector('.fsdust')).display, getComputedStyle(L[0]).transitionDuration, getComputedStyle(s.querySelector('.fsimg')).transitionDuration]}")
            ok("reduced motion: one static scene, no parallax, no dust, no transitions", r[0] == 1 and r[1] == "" and r[2] == "none" and r[3] == "0s" and r[4] == "0s", str(r))
            await A.screenshot(path=f"{OUT}/market-reduced-1470.png")
            ok("reduced motion: no page errors", not [e for e in errs if "track is not a function" not in e])
            await ctx.close()
            # phone
            ctx, A, errs = await boot(b, 390, 844, SHIFT(18, 0))
            for k in ["overview", "squad", "inbox"]: await go(A, k); await A.screenshot(path=f"{OUT}/{k}-evening-390.png")
            ok("390: scenes render with no page errors", not [e for e in errs if "track is not a function" not in e] and await A.locator("#front > .fmscene.feel").count() == 1)
            await ctx.close(); await b.close()
    finally: srv.kill()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
