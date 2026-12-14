# Immersion and motion: room-to-room dolly, the training impact scene (numbers equal the econ diff), reduced motion, sounds toggle, glass notes, placeholder rooms.
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,14,10,0); Date.now=()=>T+(d()-b);})();"
from playwright.async_api import async_playwright
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
SNAP = "()=>{const O=window.__online,c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira');return O._imm.snap(c)}"
async def session(p, port, reduce):
    ctx = await p.new_context(viewport={"width": 1470, "height": 900}, reduced_motion="reduce" if reduce else "no-preference"); errs = []
    await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT)
    A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(60000)
    await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
    await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
    return ctx, A, errs
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "8974"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as pw:
            b = await pw.chromium.launch()
            ctx, A, errs = await session(b, port, False)
            # room to room
            await A.click(".fmtop [data-o=office]"); await A.wait_for_timeout(600); await A.mouse.move(700, 890); await A.wait_for_timeout(300)
            await A.evaluate("()=>document.querySelector('.ofcdoors [data-o=room][data-k=dressing]').click()"); await A.wait_for_timeout(180)
            ok("mid-transition: the old room is a dolly ghost over the new one", await A.locator(".dollyg").count() == 1)
            await A.screenshot(path="/tmp/imm_mid.png")
            await A.wait_for_timeout(800)
            ok("room-to-room transition ends on the dressing room, ghost gone", await A.evaluate("()=>document.querySelector('#front .ofcroom').dataset.room") == "dressing" and await A.locator(".dollyg").count() == 0)
            # close-up parallax
            await A.click(".ofcspot[data-k=tactics]", force=True); await A.wait_for_selector(".ofcclose.in"); await A.mouse.move(1400, 100); await A.wait_for_timeout(200)
            px = await A.evaluate("()=>getComputedStyle(document.querySelector('.ofcroom')).getPropertyValue('--px')")
            ok("close-up parallax follows the pointer within 6px", px.strip() != "" and abs(float(px.strip()[:-2])) <= 6, px)
            await A.keyboard.press("Escape"); await A.wait_for_timeout(400)
            # training impact from the whiteboard close-up
            await A.click(".ofcdoors [data-o=room][data-k=training] >> nth=0", force=True); await A.wait_for_timeout(900)
            await A.click(".ofcspot[data-k=board]", force=True); await A.wait_for_selector(".ofcclose.in"); await A.wait_for_timeout(700)
            await A.click(".wbgrid button >> nth=7"); await A.wait_for_timeout(200)
            await A.screenshot(path="/tmp/imm_before.png")
            s0 = await A.evaluate(SNAP); await A.click(".wbbig .cgo"); await A.wait_for_selector(".trimp"); s1 = await A.evaluate(SNAP)
            await A.wait_for_timeout(400); ok("scene starts with drill paths on the training photo", await A.locator(".trimp.s1 .trpaths .dline").count() >= 1)
            await A.screenshot(path="/tmp/imm_scene.png")
            await A.wait_for_timeout(2800); ok("results card and top improver shown after ~2.4s", await A.locator(".trimp.s3 .trr.top").count() == 1)
            await A.screenshot(path="/tmp/imm_after.png")
            rows = await A.evaluate("()=>[...document.querySelectorAll('.trr')].map(r=>[+r.dataset.pid,...[...r.querySelectorAll('.cu')].map(c=>[+c.dataset.v,c.textContent])])")
            bad = []
            for pid, c, m, g in rows:
                k = str(pid); dc = s1['f'][k][0] - s0['f'][k][0]; dm = (s1['f'][k][1] - s0['f'][k][1]) * 100; dg = (s1['g'][k] - s0['g'][k]) * 5
                if abs(c[0] - dc) > 0.002 or abs(m[0] - dm) > 0.2 or abs(g[0] - dg) > 0.002: bad.append((pid, c, m, g, dc, dm, dg))
                sgn = lambda v, dp: ("+" if v > 0 else "−" if v < 0 else "±") + f"{abs(v):.{dp}f}"
                if c[1] != sgn(c[0] * 100, 0) + "%" or g[1] != sgn(g[0], 2): bad.append(("text", pid, c, g))
            ok("impact card has every squad player and its numbers equal the econ diff", len(rows) == len(s0['ids']) and not bad, str(bad[:3]))
            ok("small-sided game lifts morale for outfielders", any(m[0] > 0 for _, _, m, _ in rows))
            await A.click(".trimp [data-kf=trdone] >> nth=-1"); await A.wait_for_timeout(500); ok("Done closes the scene", await A.locator(".trimp").count() == 0)
            # glass note pinned in the room
            await A.keyboard.press("Escape"); await A.wait_for_timeout(500); await A.click(".ofcspot[data-k=physio]", force=True); await A.wait_for_selector(".ofcclose.in"); await A.wait_for_timeout(600)
            await A.click(".ofcclose .cgo"); await A.wait_for_timeout(900)
            ok("notes are pinned glass notes in the room, not the bottom toast", await A.locator(".ofcroom .pnote").count() == 1 and not await A.evaluate("()=>document.getElementById('toast2').classList.contains('on')"))
            # sounds toggle, off by default
            await A.keyboard.press("Escape"); await A.wait_for_timeout(300)
            ok("sounds toggle is off by default", await A.get_attribute(".fmsnd >> visible=true", "aria-pressed") == "false")
            await A.click(".fmsnd >> visible=true"); ok("sounds toggle turns on and persists", await A.evaluate("()=>localStorage.getItem('fml-uisnd')") == "1")
            # tab morph ends on the right screen
            await A.click(".fmtop [data-o=squad]"); await A.wait_for_timeout(700); ok("menu tab morph lands on the squad screen", await A.evaluate("()=>document.getElementById('front').dataset.scr") == "squad")
            # placeholder rooms: preview flag switches them on with SVG art
            await A.evaluate("()=>localStorage.setItem('fml-rooms-preview','1')"); await A.click(".fmtop [data-o=office]"); await A.wait_for_timeout(900)
            for k, spot in (("medical", "physio"), ("academy", "youth"), ("tunnel", "fixtures")):
                await A.evaluate(f"()=>document.querySelector('.ofclist [data-o=room][data-k={k}]').click()"); await A.wait_for_timeout(900)
                ok(f"{k} room shows its SVG placeholder and opens a close-up", await A.evaluate("()=>document.querySelector('#front .ofcroom').classList.contains('noart') && !!document.querySelector('.ofcph svg')") and await A.locator(f".ofcspot[data-k={spot}]").count() >= 1)
                await A.click(f".ofcspot[data-k={spot}] >> nth=0", force=True); await A.wait_for_selector(".ofcclose.in"); await A.keyboard.press("Escape"); await A.wait_for_timeout(300)
            await A.screenshot(path="/tmp/imm_medical.png")
            errs = [e for e in errs if "track is not a function" not in e]; ok("no page errors (motion on)", not errs, str(errs[:2])); await ctx.close()
            # reduced motion
            ctx, A, errs = await session(b, port, True)
            await A.click(".fmtop [data-o=training]"); await A.wait_for_timeout(600)
            await A.click("[data-o=train][data-i=\"1\"]"); await A.wait_for_selector(".trimp"); await A.wait_for_timeout(50)
            ok("reduced motion: the card is final at once (no ghost, final numbers)", await A.locator(".trimp.rm.s3").count() == 1 and await A.evaluate("()=>[...document.querySelectorAll('.trr .cu')].every(c=>c.textContent!=='±0%'||+c.dataset.v===0)"))
            await A.keyboard.press("Escape"); await A.click(".fmtop [data-o=office]"); await A.wait_for_timeout(400); await A.evaluate("()=>document.querySelector('.ofclist [data-o=room][data-k=boardroom]').click()"); await A.wait_for_timeout(30)
            ok("reduced motion: rooms switch instantly with no dolly", await A.locator(".dollyg").count() == 0 and await A.evaluate("()=>document.querySelector('#front .ofcroom').dataset.room") == "boardroom")
            errs = [e for e in errs if "track is not a function" not in e]; ok("no page errors (reduced motion)", not errs, str(errs[:2]))
            await b.close()
    finally:
        srv.terminate()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
