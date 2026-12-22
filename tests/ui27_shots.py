# UI27 screenshots + smoke checks for css/ui27.css + js/ui27.js. Usage: python3 tests/ui27_shots.py [port]
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,12,13,0); window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();"
from playwright.async_api import async_playwright
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
SH = os.path.join(ROOT, "shots", "ui27")
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "9727"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1470, "height": 920}); errs = []
            for s in (MOCK, PIN, SHIFT): await ctx.add_init_script(s)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(120000)
            await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(3000)
            await A.screenshot(path=f"{SH}/01-hub.png")
            # 22 Dec 2026: the running light round a small next-match card is gone; the next match is the whole top of Home now (js/frame.js) and nothing on it runs for ever
            loops = await A.evaluate("()=>document.getAnimations().filter(a=>{const t=a.effect&&a.effect.target;return t&&t.closest&&t.closest('.frx, .frbar, .frfoot')&&a.effect.getComputedTiming().iterations===Infinity}).length")
            ok("the next match is the top of Home, and nothing in the frame moves without a reason", await A.locator(".frhero .frko").count() == 1 and loops == 0, loops)
            ok("no floating Go to label over the page (the search box in the bar does it)", not await A.locator(".u27-khint").is_visible())
            await A.keyboard.press("Control+k"); await A.wait_for_timeout(300)
            ok("Ctrl+K opens the palette with focus in the input", await A.evaluate("()=>document.activeElement.classList.contains('u27-cin')"))
            await A.keyboard.type("train"); await A.wait_for_timeout(150); await A.screenshot(path=f"{SH}/02-palette.png")
            ok("palette filters to Training", "Training" in (await A.locator(".u27-clist li[aria-selected=true]").inner_text()))
            await A.keyboard.press("Enter"); await A.wait_for_timeout(1800)
            ok("Enter navigates and closes", await A.evaluate("()=>document.querySelector('.u27-cmd').hidden"))
            await A.screenshot(path=f"{SH}/03-training.png")
            await A.keyboard.press("Control+k"); await A.keyboard.type("transfer"); await A.keyboard.press("Enter"); await A.wait_for_timeout(1800)
            await A.screenshot(path=f"{SH}/04-market.png")
            await A.keyboard.press("Control+k"); await A.keyboard.press("Escape"); await A.wait_for_timeout(200)
            ok("Esc closes the palette", await A.evaluate("()=>document.querySelector('.u27-cmd').hidden"))
            await A.evaluate("()=>window.polishToast&&['Offer sent to Porto Novo','Training session saved','Silva signed for €2.4m'].forEach((m,i)=>setTimeout(()=>polishToast(m),i*150))"); await A.wait_for_timeout(900)
            await A.screenshot(path=f"{SH}/05-toast-stack.png")
            ic = A.locator("#front button[aria-label] >> visible=true")
            n = await ic.count(); tipped = False
            for i in range(min(n, 30)):
                bt = ic.nth(i)
                if (await bt.inner_text()).strip().strip("0123456789") == "":
                    await bt.hover(); await A.wait_for_timeout(600); tipped = await A.evaluate("()=>!!document.querySelector('.u27-tip.on')"); break
            ok("icon-only buttons show a tooltip", tipped or n == 0, n)
            await A.screenshot(path=f"{SH}/06-tooltip.png")
            await A.emulate_media(reduced_motion="reduce"); await A.keyboard.press("Control+k"); await A.keyboard.type("club"); await A.keyboard.press("Enter"); await A.wait_for_timeout(1500)
            ok("reduced motion: no blur-fade running", await A.locator(".u27-bf").count() == 0)
            await A.screenshot(path=f"{SH}/07-club-reduced.png")
            P = await ctx.new_page(); await P.set_viewport_size({"width": 390, "height": 844}); await P.goto(f"http://localhost:{port}/index.html"); await P.wait_for_timeout(2500)
            await P.screenshot(path=f"{SH}/08-phone.png")
            ok("phone hides the keyboard hint", not await P.locator(".u27-khint").is_visible())
            errs = [e for e in errs if "wch.track" not in e]   # pre-existing: the Supabase mock channel has no presence track()
            ok("no page errors", not errs, errs[:3])
    finally:
        srv.terminate()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
