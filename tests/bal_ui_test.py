# Balanced league UI (a league created after BAL_T): the lobby balance report, the starting squad reveal (once, with Skip/Replay and a feed event),
# and the youth auction tab with released prodigies. Screenshots at 1470px go to shots/bal-*.png.
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,19,10,0); window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();"
from playwright.async_api import async_playwright
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "9766"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1470, "height": 950}); errs = []
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(120000)
            await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(3000)
            print("DBG", await A.evaluate("()=>{const O=window.__online,S=O._S();return [S.t0, FMBal.on(S), O.screen||'', S.started, document.querySelector('.front')&&document.querySelector('.front').className]}"))
            ok("the starting squad reveal opens once the club is made", await A.locator("#rvl").count() == 1)
            await A.wait_for_timeout(1200); ok("a player stands in the dressing room at every moment", await A.locator("#rvl .rvstage .rvman:not(.off)").count() == 1)
            await A.click("#rvl [data-rv=skip]"); await A.wait_for_timeout(300)
            ok("Skip goes to the XI on the pitch with a summary", await A.locator("#rvl .rvpitch .frman").count() == 11 and await A.locator("#rvl .rvsum").count() == 1, str(await A.locator("#rvl .rvpitch .mcard").count()))
            await A.screenshot(path=os.path.join(ROOT, "shots", "bal-reveal.png"))
            await A.click("#rvl [data-rv=replay]"); await A.wait_for_timeout(700); ok("Replay starts again", await A.locator("#rvl .rvflip").count() == 1)
            await A.click("#rvl [data-rv=skip]"); await A.click("#rvl [data-rv=done]"); await A.wait_for_timeout(1500)
            ok("done closes it and posts the reveal to the feed", await A.locator("#rvl").count() == 0 and await A.evaluate("()=>Object.keys(FMSoc.reveals()).length") == 1)
            await A.evaluate("()=>window.__online.home()"); await A.wait_for_timeout(800); await A.click("[data-o=resume] >> visible=true"); await A.wait_for_timeout(2500); ok("it does not come back", await A.locator("#rvl").count() == 0)
            # the club is now made in the start wizard, so the lobby (and its balance report) is opened from the club
            await A.evaluate("()=>{const b=document.createElement('button'); b.dataset.o='lobby'; b.hidden=true; document.getElementById('front').appendChild(b); b.click(); b.remove()}"); await A.wait_for_timeout(1200)
            ok("lobby shows the balance report", await A.locator(".lbbal tbody tr").count() >= 1 and await A.locator(".lbbal tbody tr").count() <= 8, str(await A.locator(".lbbal tbody tr").count()))
            sp = await A.evaluate("()=>FMBal.report(window.__online._world()).spread")
            ok("spread across the league's clubs is 1.5 or less", sp <= 1.5, f"{sp:.2f}")
            await A.locator(".lbbal").screenshot(path=os.path.join(ROOT, "shots", "bal-report.png"))
            # prodigies: two days later the first is a free agent in the youth auction
            await A.evaluate("()=>{window.__adv=3*864e5}")
            r = await A.evaluate("()=>{const O=window.__online,E=O.econ(Date.now()); return [E.prodigies.length, E.prodLog.length, E.prodigies.filter(p=>E.owner[p.id]===-1).length]}")
            ok("prodigies are released as free agents", r[0] >= 6 and r[1] >= 1 and r[2] >= 1, str(r))
            await A.click("[data-o=market] >> visible=true"); await A.wait_for_timeout(800); await A.click("[data-o=mtab][data-k=youth]"); await A.wait_for_timeout(800)
            ok("the youth auction tab lists the prodigies", await A.locator(".mklist .orow").count() >= 6, str(await A.locator(".mklist .orow").count()))
            await A.screenshot(path=os.path.join(ROOT, "shots", "bal-youth.png"), full_page=False)
            r = await A.evaluate("async()=>{const O=window.__online,E=O.econ(Date.now()),p=E.prodigies.find(x=>E.owner[x.id]===-1); await O._emit('bid',{pid:p.id,amount:E.wage[p.id]}); window.__adv=5*864e5; const E2=O.econ(Date.now()); return [p.id, E2.prodLog.filter(x=>x.kind==='signed'&&x.pid===p.id).length, E2.owner[p.id]]}")
            ok("a prodigy is signed through the wage auction and the feed says so", r[1] == 1 and r[2] >= 0, str(r))
            errs = [e for e in errs if "wch.track" not in e]; ok("no page errors (the mock has no presence channel)", not errs, str(errs[:3])); await b.close()
    finally: srv.kill()
    print(f"{sum(R)}/{len(R)} passed")
asyncio.run(main())
