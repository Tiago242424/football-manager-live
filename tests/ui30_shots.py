# UI30 screenshots + smoke checks for css/ui30.css + js/ui30.js. Usage: python3 tests/ui27_shots.py [port]
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,12,13,0); window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();"
from playwright.async_api import async_playwright
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
SH = os.path.join(ROOT, "shots", "ui30")
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "9730"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1470, "height": 920}); errs = []
            for s in (MOCK, PIN, SHIFT): await ctx.add_init_script(s)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(120000)
            await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(3000)

            GO = "o=>{const t=document.createElement('button');t.dataset.o=o;t.hidden=true;document.getElementById('front').prepend(t);t.click();t.remove()}"
            await A.wait_for_timeout(1200)
            ok("ui30 assets load", await A.evaluate("()=>typeof gpReward==='function'&&typeof gpCoach==='function'&&!!window.ui30"))
            k1 = await A.evaluate("()=>document.querySelector('[data-frko]').textContent"); await A.wait_for_timeout(1300); k2 = await A.evaluate("()=>document.querySelector('[data-frko]').textContent")
            ok("the kick-off clock counts down (it replaced the small ring)", k1 != k2 and k1.count(":") == 2, (k1, k2))
            ok("your own row in the table is painted in the club's colour", await A.evaluate("()=>{const r=document.querySelector('#front .frtab tr.me'); if(!r) return false; const p=document.createElement('i'); p.style.color=ClubTheme.color; document.body.append(p); const c=getComputedStyle(p).color; p.remove(); return getComputedStyle(r).backgroundColor===c}"))
            await A.screenshot(path=f"{SH}/01-hub-leaderboard-countdown.png")
            await A.evaluate("()=>ui30Coach()"); await A.wait_for_timeout(500)
            ok("coach marks open with a spotlight ring", await A.locator(".gp-cm-ring").count() == 1 and await A.locator(".gp-cm").is_visible())
            await A.screenshot(path=f"{SH}/02-coach-1.png")
            await A.click(".gp-cm .n"); await A.wait_for_timeout(450); await A.screenshot(path=f"{SH}/03-coach-2.png")
            await A.keyboard.press("Escape"); await A.wait_for_timeout(200)
            ok("Esc ends the tour", await A.locator(".gp-cm").count() == 0)
            await A.evaluate(GO, "market"); await A.wait_for_timeout(1500)
            ok("market filter chips become segmented controls", await A.locator("#front .mnchips.u30-seg").count() >= 3)
            x0 = await A.evaluate("()=>getComputedStyle(document.querySelector('#front .mnchips.u30-seg')).getPropertyValue('--u30-x')")
            await A.click("#front .mnchips.u30-seg .mnchip[data-v=listed]"); await A.wait_for_timeout(1500)
            x1 = await A.evaluate("()=>getComputedStyle(document.querySelector('#front .mnchips.u30-seg')).getPropertyValue('--u30-x')")
            ok("segmented thumb follows the pressed chip", x0 != x1, f"{x0}->{x1}")
            await A.screenshot(path=f"{SH}/04-market-segmented.png")
            await A.evaluate(GO, "training"); await A.wait_for_timeout(1500)
            ok("training stepper shows sessions left", await A.locator("#front .u30-steps li").count() >= 3)
            ok("energy drink stock pips", await A.locator("#front .u30-stock i").count() >= 3)
            await A.screenshot(path=f"{SH}/05-training-stepper.png")
            await A.evaluate(GO, "mkacad"); await A.wait_for_timeout(1800)
            ok("academy XP bar has level ticks", await A.evaluate("()=>{const e=document.querySelector('#front .mklbar');return !!e&&getComputedStyle(e,'::after').backgroundImage.includes('repeating')}"))
            await A.screenshot(path=f"{SH}/06-academy-xp-empty.png")
            await A.evaluate(GO, "grounds"); await A.wait_for_timeout(2000); await A.screenshot(path=f"{SH}/07-grounds-pips.png")
            await A.evaluate(GO, "lobby"); await A.wait_for_timeout(1800); await A.screenshot(path=f"{SH}/08-league-table.png")
            await A.evaluate("()=>gpReward({kicker:'Youth auction won',title:'Zedian Ulmeda',sub:'ST · 16 yrs · potential 99',stat:'€320k'})"); await A.wait_for_timeout(900)
            ok("reward reveal is a modal dialog with focus on Continue", await A.evaluate("()=>document.activeElement&&document.activeElement.closest('.gp-rw')!==null"))
            await A.screenshot(path=f"{SH}/09-reward-reveal.png")
            await A.keyboard.press("Escape"); await A.wait_for_timeout(300)
            ok("Esc closes the reward", await A.locator(".gp-rw").count() == 0)
            await A.evaluate("()=>gpAchieve('Level up','Training centre reached level 2')"); await A.wait_for_timeout(500)
            await A.screenshot(path=f"{SH}/10-achievement.png")
            ok("economy watcher runs without errors", await A.evaluate("()=>{try{window.ui30Live=1;ui30.poll();return true}catch(e){return String(e)}}") is True)
            await A.emulate_media(reduced_motion="reduce"); await A.evaluate(GO, "overview"); await A.wait_for_timeout(1500)
            ok("reduced motion: bars do not animate", await A.evaluate("()=>{const b=document.querySelector('#front table.mnt .mnbar');return !b||getComputedStyle(b).animationName==='none'}"))
            P = await ctx.new_page(); await P.set_viewport_size({"width": 390, "height": 844}); await P.goto(f"http://localhost:{port}/index.html"); await P.wait_for_timeout(2500)
            await P.screenshot(path=f"{SH}/11-phone.png")
            errs = [e for e in errs if "wch.track" not in e]
            ok("no page errors", not errs, errs[:3])
    finally:
        srv.terminate()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
