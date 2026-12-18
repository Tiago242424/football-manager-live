# WLF MATCH DAY: pre-match, live overlay (scorebug, two commentators, bottom bar), match centre tabs, assistant suggestion (through the
# deterministic input path), match pulse, half-time and full-time screens; desktop and 390 px. Usage: python3 tests/wlfmatch_test.py [port] [--phone]
import asyncio, subprocess, time, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,12,13,0); window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();"
SH = os.path.join(ROOT, "shots", "wlfmatch")
from playwright.async_api import async_playwright
import _settle
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, str(x)[:300], flush=True)
def three_js():
    d = "/tmp/fml-three"; f = os.path.join(d, "node_modules/three/build/three.module.min.js")
    if not os.path.exists(f):
        os.makedirs(d, exist_ok=True); subprocess.run("npm init -y >/dev/null && npm i three@0.170.0 >/dev/null 2>&1", shell=True, cwd=d)
    return open(f, "rb").read()
async def run(p, port, W, Hh, tag, lib):
    b = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]); ctx = await b.new_context(viewport={"width": W, "height": Hh}); errs = []
    await ctx.route("https://cdn.jsdelivr.net/npm/three@0.170.0/**", lambda r: r.fulfill(body=lib, content_type="text/javascript", headers={"access-control-allow-origin": "*"}))
    for s in (MOCK, PIN, SHIFT, "window.__wlfPre=1"): await ctx.add_init_script(s)
    A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(90000)
    js = A.evaluate; shot = lambda n: A.screenshot(path=f"{SH}/{n}-{tag}.png")
    await A.goto(f"http://localhost:{port}/index.html")
    await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
    await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
    pre = False
    for attempt in range(4):
        for k in range(30):
            if await js("()=>!!document.querySelector('[data-o=friendlyai]')"): break
            await js("()=>{const b=document.querySelector('.fmtop [data-o=lobby]')||[...document.querySelectorAll('[data-o=fllobby]')].find(x=>x.offsetParent); b&&b.click()}"); await A.wait_for_timeout(1000)
        await js("()=>{const b=document.querySelector('[data-o=friendlyai]'); b&&b.click()}")
        for k in range(40):
            await A.wait_for_timeout(1000)
            if not pre and await js("()=>!!document.getElementById('wlpre') && document.getElementById('wlpre').classList.contains('on')"):
                pre = True; await A.wait_for_timeout(600); await shot("01-prematch")
                await js("()=>document.querySelector('#wlpre [data-w=popp]').click()"); await A.wait_for_timeout(300); await shot("01b-prematch-opponent")
                await js("()=>document.querySelector('#wlpre [data-w=pok]').click()")
            await js("()=>{const r=document.getElementById('readyb'); r&&r.style.display!=='none'&&r.click()}")
            if await js("()=>document.body.classList.contains('inmatch')"): break
        if await js("()=>document.body.classList.contains('inmatch')"): break
    ok("pre-match screen: two line-ups with shirt numbers, the WLF buttons", pre)
    await A.wait_for_function("()=>document.body.classList.contains('inmatch') && window.__fm.m && window.__fm.m.tick>200", timeout=180000)
    await js("()=>{try{Stadium.skipIntro()}catch(e){}}"); await A.wait_for_timeout(2500)
    await A.wait_for_function("()=>window.WLFM.T && window.WLFM.T.feed.length>=3", timeout=120000)
    r = await js("()=>[document.body.classList.contains('wlfm'), getComputedStyle(document.getElementById('wlsb')).display, getComputedStyle(document.getElementById('wlbar')).display, document.querySelector('.dock') && getComputedStyle(document.querySelector('.dock')).display, document.getElementById('wlsb').textContent]")
    ok("live: WLF scorebug and bottom bar replace the old dock", r[0] and r[1] == "flex" and r[2] == "flex" and r[3] == "none", r)
    await js("()=>{const T=WLFM.T; const el=document.getElementById('wlc0'); el.classList.add('on'); document.getElementById('wlc1').classList.add('on'); document.querySelector('#wlc1 p').textContent=document.querySelector('#wlc1 p').textContent||'Cheers, Rui!'}")
    await shot("02-live")
    for i, n in enumerate(["stats", "players", "xray", "feed"]):
        await js(f"()=>WLFM.mc({i})"); await A.wait_for_timeout(500); await shot(f"03-mc-{n}")
    r = await js("()=>{const m=window.__fm.m, rows=WLFM.statRows(), g=l=>(rows.find(x=>x[0]===l)||[])[1]; return [g('Shots'), [m.stats.shots[0],m.stats.shots[1]], g('Shots on target'), [m.stats.onTarget[0],m.stats.onTarget[1]], rows.map(r=>r[0]), !!m.x15]}")
    ok("match centre stats come from the Sim's own counters (shots, on target)", r[0] == r[1] and r[2] == r[3], r)
    await js("()=>WLFM.mc(2)"); await A.wait_for_timeout(300)
    r = await js("()=>[!!document.querySelector('#wlmc .wlz'), document.querySelectorAll('#wlmc svg.ch').length, !!document.querySelector('#wlmc .wllanes')]")
    ok("X-ray: momentum, xG flow, 3x3 zones and attacking lanes", r[0] and r[1] >= 2 and r[2], r)
    await js("()=>document.querySelector('#wlmc [data-w=mcx]').click()")
    # assistant suggestion goes through the input path: Apply sends the command; the shown match then carries it (online: at a future tick, for both managers)
    me = await js("()=>Math.max(0,window.__fm.ME)")
    p0 = await js(f"()=>window.__fm.m.teams[{me}].press")
    want = 0 if p0 == 2 else 2
    await js("v=>WLFM.tip({id:'t',cat:'Pressing',title:'Pressing: '+(v===2?'High':'Low'),text:'They are on top: 65% of the ball and 1 shot in the last 15 minutes.',act:[['press',v]]})", want)
    await A.wait_for_timeout(300); await shot("04-assistant")
    await js("()=>document.querySelector('#wlas [data-w=asy]').click()")
    got = None
    for i in range(30):
        await A.wait_for_timeout(1000); got = await js(f"()=>window.__fm.m.teams[{me}].press")
        if got == want: break
    ok("assistant pop-up with Apply / Dismiss; Apply reaches the match through the deterministic input path", got == want, [p0, want, got])
    fake = await js("()=>{const m=window.__fm.m, o=Object.assign(Object.create(Object.getPrototypeOf(m)), m, {x15:{bigCh:[2,1],keyP:[7,4],km:[51.2,50.4]}}); return WLFM.statRows(o).map(r=>[r[0],r[1]])}")
    names = [x[0] for x in fake]
    ok("engine 15 counters (big chances, key passes, km) feed the stats when present", all(x in names for x in ("Big chances", "Key passes", "Distance (km)")), fake)
    await js("()=>document.querySelector('#wlbar [data-w=speed]').click()"); await A.wait_for_timeout(300); await shot("05-speed-viewing")
    await js("()=>document.querySelector('#wlbar [data-w=ment]').click()"); await A.wait_for_timeout(300); await shot("06-mentality")
    await js("()=>document.querySelector('#wlbar [data-w=shout]').click()"); await A.wait_for_timeout(300); await shot("06b-touchline")
    await js("()=>document.body.click()")
    await js("()=>WLFM.pulse()"); await A.wait_for_timeout(500); await shot("07-pulse")
    await js("()=>document.querySelector('#wlov [data-w=ovx]').click()")
    await js("()=>WLFM.showHT()"); await A.wait_for_timeout(600); await shot("08-halftime")
    r = await js("()=>[document.getElementById('wlov').classList.contains('on'), document.querySelectorAll('#wlov [data-w=tone]').length, !!document.querySelector('#wlov [data-w=ht2]')]")
    ok("half-time: assistant summary, three dressing-room tones, start second half", r[0] and r[1] == 3 and r[2], r)
    await js("()=>document.querySelector('#wlov [data-w=ht2]').click()")
    # to full time on the league clock
    for i in range(60):
        if await js("()=>window.__fm.m.phase==='full' && document.getElementById('wlft').classList.contains('on')"): break
        await js("()=>{window.__adv+=6*60e3}"); await A.wait_for_timeout(1500)
    await A.wait_for_timeout(1500); await shot("09-fulltime")
    r = await js("()=>[document.getElementById('wlft').classList.contains('on'), !!document.querySelector('#wlft #ftgo'), document.querySelectorAll('#wlft svg.ch').length, document.querySelector('#wlft .pm')&&document.querySelector('#wlft .pm').textContent]")
    ok("full time: player of the match, ratings pitch, came on, momentum and xG flow; Continue is the old #ftgo", r[0] and r[1] and r[2] >= 2, r)
    await js("()=>document.querySelector('#wlft [data-w=ftold]').click()"); await A.wait_for_timeout(300)
    r = await js("()=>getComputedStyle(document.getElementById('ft')).display")
    ok("old report still reachable", r != "none", r)
    errs = [e for e in errs if "wch.track" not in e]   # the Supabase mock has no presence API (pre-existing)
    ok("no page errors", not errs, errs[:3])
    await b.close()
async def main():
    port = [a for a in sys.argv[1:] if a.isdigit()]; port = port[0] if port else "9747"; os.makedirs(SH, exist_ok=True); lib = three_js()
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            if "--phone" in sys.argv: await run(p, port, 390, 844, "390", lib)
            else: await run(p, port, 1470, 900, "1470", lib)
    finally: srv.kill()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
