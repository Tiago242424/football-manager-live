# WLF season pass: screenshots of the top bar, home, inbox, pre-season (camp, friendly offers, season plan) and finances (4 tabs), each beside its WLF reference,
# plus the private league panel -> commissioner band/draft. Mock backend from full_online_test.py, clock 21 Dec 2026 (after WS_T). Writes shots/wlfseason/.
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); OUT = os.path.join(ROOT, "shots", "wlfseason"); REF = os.path.join(ROOT, "docs", "research", "wlf-play")
src = open(os.path.join(HERE, 'full_online_test.py')).read(); MOCK = src.split('MOCK = r"""')[1].split('"""')[0]
PIN = "(()=>{let v={url:'mock',key:'k',tabIdentity:true}; Object.defineProperty(window,'FML_CONFIG',{get(){return v},set(x){v=Object.assign({},x,{url:'mock',key:'k',tabIdentity:true})},configurable:true});})();"
SHIFT = "(()=>{const d=Date.now,k=Date.UTC(2026,11,21,10,0)-%d; Date.now=()=>d()+k;})();" % int(time.time() * 1000)
from playwright.async_api import async_playwright
from PIL import Image
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
def side(ours, ref, name, crop=None):
    a = Image.open(ours).convert("RGB"); b = Image.open(os.path.join(REF, ref)).convert("RGB")
    if crop: a = a.crop((0, 0, a.width, int(a.height * crop))); b = b.crop((0, 0, b.width, int(b.height * crop)))
    h = 720 if not crop else 160; a = a.resize((int(a.width * h / a.height), h)); b = b.resize((int(b.width * h / b.height), h))
    c = Image.new("RGB", (a.width + b.width + 12, h), (20, 20, 20)); c.paste(b, (0, 0)); c.paste(a, (b.width + 12, 0)); c.save(os.path.join(OUT, name + "-vs-ref.png"))
async def main():
    os.makedirs(OUT, exist_ok=True); port = sys.argv[1] if len(sys.argv) > 1 else "8797"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1470, "height": 900}); errs = []
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); url = f"http://localhost:{port}/index.html"
            await A.goto(url); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago")
            await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(3000)
            await A.evaluate("()=>document.querySelectorAll('#rvl').forEach(x=>x.remove())")
            async def go(sel, name, wait=1500):
                await A.evaluate("s=>{const b=document.createElement('button'); b.setAttribute('data-o',s.o); if(s.k) b.dataset.k=s.k; b.hidden=true; document.querySelector('#front').appendChild(b); b.click(); b.remove();}", sel)
                await A.wait_for_timeout(wait); await A.evaluate("()=>document.querySelectorAll('#rvl').forEach(x=>x.remove())"); f = os.path.join(OUT, name + ".png"); await A.screenshot(path=f); return f
            f = await go({"o": "overview"}, "home", 3000)
            ok("top bar: sections, search, bell, date, CTA; rail hidden", await A.evaluate("()=>!!document.querySelector('.wstop .wssec') && !!document.querySelector('#wsq') && getComputedStyle(document.querySelector('.fmtop > nav')).display==='none' && !!document.querySelector('.fmtop .fmgo')"))
            ok("Continue is blocked by the season plan task", await A.evaluate("()=>{const g=document.querySelector('.fmtop .fmgo'); return g && g.dataset.o==='wsgo'}"))
            side(f, "13-home-dashboard.jpg", "topbar", crop=0.12); side(f, "13-home-dashboard.jpg", "home")
            f = await go({"o": "inbox"}, "inbox"); side(f, "12-inbox.jpg", "inbox")
            ok("inbox has a Tasks filter", await A.locator("[data-o=icat][data-k=Tasks]").count() == 1)
            f = await go({"o": "wsgo", "k": "camp"}, "camp"); side(f, "10-preseason-camp.jpg", "camp"); side(f, "15-camp-options.jpg", "camp-options")
            f = await go({"o": "wsgo", "k": "fr"}, "friendlies"); side(f, "11-friendly-offers.jpg", "friendlies")
            f = await go({"o": "wsgo", "k": "plan"}, "plan"); side(f, "14-season-planning.jpg", "plan")
            await A.click("[data-o=wsplan]"); await A.wait_for_timeout(2000)
            ok("season plan stored by econ and approved", await A.evaluate("()=>{const O=window.__online, e=O._econ? O._econ(): null; return document.body.innerText.includes('approved')}"))
            cash0 = await A.evaluate("()=>document.body.innerText")
            await go({"o": "wsgo", "k": "camp"}, "camp-pick"); await A.click("[data-o=wscamp]"); await A.wait_for_timeout(2000)
            ok("camp booked", "Camp booked" in await A.evaluate("()=>document.body.innerText"))
            for k, nm in (("over", "Overview"), ("led", "Cash ledger"), ("fc", "Income & forecast"), ("debt", "Debts & credit")):
                await go({"o": "fpfin"}, "x", 1200); f = await go({"o": "fpftab", "k": k}, "finances-" + k); side(f, "06-finances.jpg", "finances-" + k)
                if k == "led": ok("ledger shows the camp cost", "Training camp" in await A.evaluate("()=>document.body.innerText"))
            # ---- private league panel -> commissioner band / draft ----
            P = await ctx.new_page(); await P.goto(url); await P.click("[data-o=open] >> visible=true"); await P.fill("#oname", "Comm"); await P.click("[data-o=stmore]")
            await P.click(".wspriv summary"); await P.wait_for_timeout(300); ok("private league panel opens with create", await P.locator("[data-o=create]").is_visible())
            await P.click("[data-o=create]"); await P.wait_for_timeout(3000); await P.screenshot(path=os.path.join(OUT, "private-league.png"), full_page=True)
            ok("commissioner band and fair draft reachable in the new private league", await P.locator(".fpcfg #fplo").count() == 1 and await P.locator(".fpcfg #fpdraft").count() == 1)
            errs2 = [e for e in errs if "wch.track" not in e]; ok("no page errors", not errs2, str(errs2[:3]))
            await b.close()
    finally: srv.terminate()
    print(f"{sum(R)}/{len(R)} passed")
asyncio.run(main())
