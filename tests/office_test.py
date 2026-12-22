# The manager's office: the picture loads, every hotspot opens its screen, the list mirrors the hotspots, phone layout works.
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,14,13,0); Date.now=()=>T+(d()-b);})();"
from playwright.async_api import async_playwright
import _settle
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
            await A.click(".fmtop [data-o=office]"); await A.mouse.move(800, 450); await A.wait_for_timeout(800)
            scr = lambda: A.evaluate("()=>document.getElementById('front').dataset.scr")
            ok("office opens from the top bar", await scr() == "office", str(await scr()))
            ok("picture loaded", await A.evaluate("()=>{const i=document.querySelector('.ofcroom img');return i.complete&&i.naturalWidth===1280&&!i.parentNode.classList.contains('noart')}"))
            n = await A.locator(".ofcspot").count(); ok("nine hotspots, nine list rows", n == 9 and await A.locator(".ofclist button").count() >= 9 and not await A.locator(".ofclist").is_visible(), str(n))
            r = await A.evaluate("()=>{const r=document.querySelector('.ofcroom').getBoundingClientRect(), f=document.querySelector('.fw').getBoundingClientRect(); return [r.width, r.height, f.width, innerHeight, [...document.querySelectorAll('.ofcspot')].every(e=>{const q=e.getBoundingClientRect(); return q.left+q.width/2>r.left&&q.left+q.width/2<r.right&&q.top+q.height/2>r.top&&q.top+q.height/2<r.bottom})]}")
            ok("room fills the tab and every hotspot's centre is inside the visible picture", r[0] >= r[2] - 2 and r[1] >= r[3] - 140 and r[4] and await A.evaluate("()=>Math.abs(document.querySelector('.ofcroom').getBoundingClientRect().right-innerWidth)<2"), str(r))
            await A.mouse.move(800, 450); await A.wait_for_timeout(500)
            r = await A.evaluate("()=>[...document.querySelectorAll('.ofcspot')].filter(e=>{const q=e.getBoundingClientRect(),h=document.elementFromPoint(q.x+q.width/2,q.y+q.height/2);return h!==e}).map(e=>e.getAttribute('aria-label').split(':')[0])")
            ok("every object can be clicked at its centre (nothing covers it)", not r, str(r))
            ok("every hotspot is at least 44px", await A.evaluate("()=>[...document.querySelectorAll('.ofcspot')].every(e=>{const r=e.getBoundingClientRect();return r.width>=43.5&&r.height>=43.5})"))
            ok("ledger shows the bank balance", "€" in (await A.locator(".ofclist button", has_text="Ledger").text_content()))
            await A.screenshot(path="/tmp/office_1470.png")
            await A.hover(".ofcspot[data-k=ledger]"); await A.wait_for_timeout(300); await A.screenshot(path="/tmp/office_hover.png")
            names = await A.evaluate("()=>[...document.querySelectorAll('.ofcspot')].map(e=>e.getAttribute('aria-label').split(':')[0])")
            for k, nm in enumerate(names):
                if nm in ("Chair", "Stadium window"): continue
                await A.click(".fmtop [data-o=office]"); await A.mouse.move(800, 450); await A.wait_for_timeout(400); sp = A.locator(".ofcspot").nth(k); isc = await sp.get_attribute("data-o") == "close"
                await sp.click(force=True)
                if isc:
                    await A.wait_for_selector(".ofcclose.in", timeout=5000); zoom = await A.evaluate("()=>document.querySelector('.ofcroom').classList.contains('zoomed')&&getComputedStyle(document.querySelector('.ofcstage')).transform!=='none'")
                    await A.wait_for_timeout(900); await A.screenshot(path=f"/tmp/close_office_{k}.png"); await A.click(".ofcclose .cfull")
                await A.wait_for_function("()=>document.getElementById('front').dataset.scr!=='office'", timeout=20000); got = await scr()
                ok(f"office · {nm}: {'close-up (zoomed) then ' if isc else ''}opens {got}", got != "office" and (not isc or zoom), str(got))
            # the chair leads down to the training ground room
            await A.click(".fmtop [data-o=office]"); await A.mouse.move(800, 450); await A.wait_for_timeout(400); await A.click(".ofcspot[data-k=training]", force=True); await A.wait_for_timeout(800)
            r = await A.evaluate("()=>{const r=document.querySelector('.ofcroom'), i=r&&r.querySelector('img'); return [r&&r.dataset.room, i&&i.complete&&i.naturalWidth, document.querySelectorAll('.ofcspot').length, document.querySelectorAll('.ofcdoors button').length]}")
            ok("chair opens the training ground room: picture, 7 objects, a door back", r[0] == "training" and r[1] == 1280 and r[2] == 7 and r[3] >= 1, str(r))
            await A.screenshot(path="/tmp/room_training.png")
            for o, s in {"cptrain": None, "sheet": "sheet"}.items():
                await A.evaluate("()=>document.querySelector('.ofcdoors button')&&0"); await A.click(".fmtop [data-o=office]"); await A.mouse.move(800, 450); await A.wait_for_timeout(1000); await A.click(".ofcspot[data-k=training]", force=True); await A.wait_for_timeout(500)
                await A.click(f".ofcspot[data-o={o}]", force=True); await A.wait_for_timeout(1200); got = await scr(); ok(f"training room: {o} leaves the room", got != "office", str(got))
            await A.click(".fmtop [data-o=office]"); await A.mouse.move(800, 450); await A.wait_for_timeout(1000); await A.click(".ofcspot[data-k=training]", force=True); await A.wait_for_timeout(900)
            await A.mouse.move(760, 870); await A.wait_for_timeout(400); await A.click(".ofcdoors button[data-k=office]"); await A.wait_for_timeout(500)
            ok("door goes back to the office", await A.evaluate("()=>document.querySelector('.ofcroom').dataset.room") == "office")
            # the scouting room: picture, five objects, the monitor-wall close-up
            await A.mouse.move(760, 870); await A.wait_for_timeout(400); await A.click(".ofcdoors button[data-k=scouting]"); await A.mouse.move(800, 450); await A.wait_for_timeout(2600)
            r = await A.evaluate("()=>[document.querySelector('.ofcroom').dataset.room, document.querySelectorAll('.ofcspot').length, document.querySelector('.ofcstage img').naturalWidth]")
            ok("scouting room: picture and five objects", r == ["scouting", 5, 1280], str(r)); await A.screenshot(path="/tmp/room_scouting.png")
            await A.click(".ofcspot[data-k=scout]", force=True); await A.wait_for_selector(".ofcclose.in", timeout=5000); await A.wait_for_timeout(1000)
            ok("monitor wall lists auctions or says none are running", await A.locator(".ofcclose .ctable.scout div").count() >= 1 or "No auctions" in await A.locator(".ofcclose").inner_text()); await A.screenshot(path="/tmp/close_scout.png")
            await A.keyboard.press("Escape"); await A.wait_for_timeout(500)
            # the boardroom: picture, six objects, the wall-screen chart
            await A.mouse.move(760, 870); await A.wait_for_timeout(400); await A.click(".ofcdoors button[data-k=boardroom]"); await A.mouse.move(800, 450); await A.wait_for_timeout(2600)
            r = await A.evaluate("()=>[document.querySelector('.ofcroom').dataset.room, document.querySelectorAll('.ofcspot').length, document.querySelector('.ofcstage img').naturalWidth]")
            ok("boardroom: picture and eight objects (Pro mode contract folder, site plans to the grounds)", r == ["boardroom", 8, 1280], str(r)); await A.screenshot(path="/tmp/room_boardroom.png")
            await A.click(".ofcspot[data-k=chart]", force=True); await A.wait_for_selector(".ofcclose.in", timeout=5000); await A.wait_for_timeout(1200)
            ok("boardroom wall screen: animated bank chart with income and wages", (await A.locator(".ofcclose .cchart .dline").count() == 1 or "fills in day by day" in await A.locator(".ofcclose").inner_text()) and await A.locator(".ofcclose .ctable div").count() == 2); await A.screenshot(path="/tmp/close_chart.png")
            await A.keyboard.press("Escape"); await A.wait_for_timeout(500)
            await A.click(".fmtop [data-o=office]"); await A.mouse.move(800, 450); await A.wait_for_timeout(500); await A.click(".ofcspot[data-k=training]", force=True); await A.wait_for_timeout(600)
            # the dressing room: picture, six objects, your crest on six shirts
            await A.mouse.move(760, 870); await A.wait_for_timeout(400); await A.click(".ofcdoors button[data-k=dressing]"); await A.mouse.move(800, 450); await A.wait_for_timeout(900)
            r = await A.evaluate("()=>[document.querySelector('.ofcroom').dataset.room, document.querySelectorAll('.ofcspot').length, document.querySelectorAll('.ofcdecor svg').length, document.querySelector('.ofcstage img').naturalWidth]")
            ok("dressing room: picture, six objects, the club crest on six shirts", r == ["dressing", 6, 6, 1280], str(r)); await A.wait_for_timeout(2200); await A.screenshot(path="/tmp/room_dressing.png")
            r = await A.evaluate("()=>[...document.querySelectorAll('.ofcspot')].filter(e=>{const q=e.getBoundingClientRect(),h=document.elementFromPoint(q.x+q.width/2,q.y+q.height/2);return h!==e}).map(e=>e.getAttribute('aria-label').split(':')[0])")
            ok("dressing room: every object can be clicked", not r, str(r))
            await A.evaluate("()=>{const x=document.createElement('button');x.dataset.o='training';x.hidden=true;document.getElementById('front').appendChild(x);x.click()}"); await A.wait_for_timeout(800)
            ok("training screen has the photo header", await A.locator(".trhero").count() == 1); await A.screenshot(path="/tmp/train_hero.png")
            await A.click(".fmtop [data-o=office]"); await A.mouse.move(800, 450); await A.wait_for_timeout(400)
            await A.locator(".ofcspot").first.click(force=True); await A.wait_for_selector(".ofcclose.in", timeout=5000)
            mid = await A.locator(".ofcclose .cgo").get_attribute("data-mid"); go = await A.evaluate("()=>{const g=document.querySelector('.fmtop .fmgo');return g?g.dataset.mid:null}")
            ok("stadium window close-up points at the same next match as the Continue button", mid and mid == go, f"{mid} {go}")
            # phone
            await A.set_viewport_size({"width": 390, "height": 844}); await A.click(".fmtop [data-o=office]", force=True) if False else await A.evaluate("()=>document.querySelector('[data-o=office]').click()"); await A.wait_for_timeout(800); P = A
            ok("phone: office renders with picture and visible list, no sideways scroll", await P.locator(".ofcstage img").count() == 1 and await P.locator(".ofclist").is_visible() and await P.evaluate("()=>document.documentElement.scrollWidth<=window.innerWidth+1"), str(await P.evaluate("()=>document.getElementById('front').dataset.scr")))
            await P.screenshot(path="/tmp/office_390.png")
            # missing picture falls back
            await A.set_viewport_size({"width": 1470, "height": 900}); await A.evaluate("()=>document.querySelector('[data-o=overview]').click()"); await A.wait_for_timeout(500)
            await A.route("**/art/office.webp*", lambda r: r.abort()); await A.evaluate("()=>{const q=HTMLImageElement.prototype; }"); await A.evaluate("()=>document.querySelector('[data-o=office]').click()"); await A.wait_for_timeout(1200); await A.evaluate("()=>{const i=document.querySelector('#front .ofcstage > img'); i.src='art/office.webp?x='+Math.random()}"); await A.wait_for_timeout(900)
            ok("missing picture: room falls back, hotspots still there", await A.evaluate("()=>{const r=document.querySelector('.ofcroom');return !!r&&r.classList.contains('noart')&&document.querySelectorAll('.ofcspot').length===9}"))
            errs = [e for e in errs if "wch.track" not in e]; ok("no page errors (the mock database has no presence channel, so wch.track is ignored)", not errs, str(errs[:3]))
            await b.close()
    finally: srv.terminate()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
