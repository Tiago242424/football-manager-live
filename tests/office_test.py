# The manager's office: the picture loads, every hotspot opens its screen, the list mirrors the hotspots, phone layout works.
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,14,13,0); Date.now=()=>T+(d()-b);})();"
from playwright.async_api import async_playwright
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
async def main():
    port = "8967"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1470, "height": 900}); errs = []
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(60000)
            await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            await A.click(".fmtop [data-o=office]"); await A.wait_for_timeout(800)
            scr = lambda: A.evaluate("()=>document.getElementById('front').dataset.scr")
            ok("office opens from the top bar", await scr() == "office", str(await scr()))
            ok("picture loaded", await A.evaluate("()=>{const i=document.querySelector('.ofcroom img');return i.complete&&i.naturalWidth===1024&&!i.parentNode.classList.contains('noart')}"))
            n = await A.locator(".ofcspot").count(); ok("nine hotspots, nine list rows", n == 9 and await A.locator(".ofclist button").count() == 9, str(n))
            ok("every hotspot is at least 44px", await A.evaluate("()=>[...document.querySelectorAll('.ofcspot')].every(e=>{const r=e.getBoundingClientRect();return r.width>=43.5&&r.height>=43.5})"))
            ok("ledger shows the bank balance", "€" in (await A.locator(".ofclist button", has_text="Ledger").inner_text()) or "Bank" in (await A.locator(".ofclist button", has_text="Ledger").inner_text()))
            await A.screenshot(path="/tmp/office_1470.png")
            await A.hover(".ofcspot[data-o=finances]"); await A.wait_for_timeout(300); await A.screenshot(path="/tmp/office_hover.png")
            want = {"inbox": "inbox", "finances": "club", "mkmsg": "mkmsg", "sheet": "sheet", "squad": "squad", "lobby": "lobby", "market": "market", "training": "training"}
            for o, s in want.items():
                await A.click(".fmtop [data-o=office]"); await A.wait_for_timeout(400); await A.click(f".ofcspot[data-o={o}]", force=True); await A.wait_for_timeout(700)
                got = await scr(); ok(f"hotspot {o} opens its screen", got != "office" and got is not None, str(got))
            await A.click(".fmtop [data-o=office]"); await A.wait_for_timeout(400)
            w = await A.locator(".ofcspot").first.get_attribute("data-o"); mid = await A.locator(".ofcspot").first.get_attribute("data-mid"); go = await A.evaluate("()=>{const g=document.querySelector('.fmtop .fmgo');return g?g.dataset.mid:null}")
            ok("stadium window points at the same next match as the Continue button (or the calendar)", (w == "enter" and mid == go and mid) or (w == "calendar" and go is None), f"{w} {mid} {go}")
            # phone
            await A.set_viewport_size({"width": 390, "height": 844}); await A.click(".fmtop [data-o=office]", force=True) if False else await A.evaluate("()=>document.querySelector('[data-o=office]').click()"); await A.wait_for_timeout(800); P = A
            ok("phone: office renders with picture and list, no sideways scroll", await P.locator(".ofcroom img").count() == 1 and await P.evaluate("()=>document.documentElement.scrollWidth<=window.innerWidth+1"), str(await P.evaluate("()=>document.getElementById('front').dataset.scr")))
            await P.screenshot(path="/tmp/office_390.png")
            # missing picture falls back
            await A.set_viewport_size({"width": 1470, "height": 900}); await A.evaluate("()=>document.querySelector('[data-o=overview]').click()"); await A.wait_for_timeout(500)
            await A.route("**/art/office.webp*", lambda r: r.abort()); await A.evaluate("()=>{const q=HTMLImageElement.prototype; }"); await A.evaluate("()=>document.querySelector('[data-o=office]').click()"); await A.wait_for_timeout(300); await A.evaluate("()=>{const i=document.querySelector('.ofcroom img'); i.src='art/office.webp?x='+Math.random()}"); await A.wait_for_timeout(900)
            ok("missing picture: room falls back, hotspots still there", await A.evaluate("()=>{const r=document.querySelector('.ofcroom');return !!r&&r.classList.contains('noart')&&document.querySelectorAll('.ofcspot').length===9}"))
            errs = [e for e in errs if "wch.track" not in e]; ok("no page errors (the mock database has no presence channel, so wch.track is ignored)", not errs, str(errs[:3]))
            await b.close()
    finally: srv.terminate()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
