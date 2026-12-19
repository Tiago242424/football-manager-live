# Round screenshots: walks every main screen at desktop 1470 and phone 390, plus the notification popups.
# Usage: python3 tests/round_shots.py [port] [tag=after] [root=this repo]
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,12,13,0); window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();"
from playwright.async_api import async_playwright
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
SCREENS = ["overview", "squad", "training", "market", "mkacad", "mkmsg", "club", "finances", "grounds", "calendar", "inbox", "lobby", "stats", "kits", "cptrain"]
GO = "o=>{const t=document.createElement('button');t.dataset.o=o;t.hidden=true;document.getElementById('front').prepend(t);t.click();t.remove()}"
async def login(A, port):
    await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
    await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(3500)
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "9731"; tag = sys.argv[2] if len(sys.argv) > 2 else "after"
    ROOT = sys.argv[3] if len(sys.argv) > 3 else os.path.dirname(HERE)
    SH = os.path.join(os.path.dirname(HERE), "shots", "round", tag); os.makedirs(SH, exist_ok=True)
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch()
            for vp, w, h in (("desk", 1470, 920), ("phone", 390, 844)):
                ctx = await b.new_context(viewport={"width": w, "height": h}, has_touch=vp == "phone"); errs = []
                for s in (MOCK, PIN, SHIFT): await ctx.add_init_script(s)
                A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(120000)
                await login(A, port); await A.screenshot(path=f"{SH}/{vp}-00-hub.png")
                for i, s in enumerate(SCREENS, 1):
                    await A.evaluate(GO, s); await A.wait_for_timeout(1300); await A.screenshot(path=f"{SH}/{vp}-{i:02d}-{s}.png")
                if tag == "after":
                    ok(f"{vp}: no emoji icons left on screens", await A.evaluate("()=>!/[\\u{1F3C6}\\u{1F512}\\u{1F964}\\u{1F7E5}\\u{1F7E8}\\u{1F691}\\u{26BD}]/u.test(document.getElementById('front').innerText)"))
                    ok(f"{vp}: notify system loaded", await A.evaluate("()=>typeof gameNotify==='function'"))
                    await A.evaluate("()=>{window.roundLive=1;gameNotify({tone:'good',title:'Full time: Atlético Ribeira 2–1 Porto B',body:'Three points. You are 4th.',go:'lobby',group:'result'});gameNotify({tone:'bad',title:'Injury: R. Matos',body:'Out for 6 days (hamstring).',go:'squad'});gameNotify({tone:'warn',title:'Contract expiring',body:'J. Lopes has 3 days left.',go:'squad'});gameNotify({tone:'info',title:'Board message',body:'The board expects a top-half finish.'})}")
                    await A.wait_for_timeout(700); await A.screenshot(path=f"{SH}/{vp}-90-popups.png")
                    ok(f"{vp}: at most 3 popups visible", await A.locator("#gn-host .gn:not(.out)").count() == 3)
                    await A.evaluate("()=>gameNotify({tone:'good',title:'Goal!',body:'R. Matos 34\\'',group:'goal'})"); await A.evaluate("()=>gameNotify({tone:'good',title:'Goal!',body:'L. Sá 51\\'',group:'goal'})"); await A.wait_for_timeout(500)
                    ok(f"{vp}: grouped popups merge with a count", await A.locator("#gn-host .gn[data-g=goal] .gn-n").inner_text() == "×2")
                    await A.screenshot(path=f"{SH}/{vp}-91-popups-grouped.png")
                    ok(f"{vp}: oldest popup dropped past 3", await A.locator("#gn-host .gn[data-g=result]").count() == 0)
                    await A.click("#gn-host .gn[data-g=goal] .gn-x"); await A.wait_for_timeout(400)
                    ok(f"{vp}: dismiss removes the popup", await A.locator("#gn-host .gn[data-g=goal]").count() == 0)
                    errs = [e for e in errs if "wch.track" not in e]; ok(f"{vp}: no page errors", not errs, errs[:3])
                await ctx.close()
    finally:
        srv.terminate()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
