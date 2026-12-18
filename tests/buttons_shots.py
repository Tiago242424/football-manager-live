# Button close-ups (primary, secondary, icon, tab, hotspot; hover/focus/pressed; phone) + checks for css/buttons.css + js/buttons.js.
# Usage: python3 tests/buttons_shots.py [port] [tag=after]
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,12,13,0); window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();"
from playwright.async_api import async_playwright
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
SH = os.path.join(ROOT, "shots", "buttons"); os.makedirs(SH, exist_ok=True)
GO = "(o)=>{const f=document.getElementById('front');const t=document.createElement('button');t.dataset.o=o;t.hidden=true;f.prepend(t);t.click();t.remove();}"
ROOM = "k=>{const f=document.getElementById('front'),t=document.createElement('button'); t.dataset.o='room'; t.dataset.k=k; t.style.display='none'; f.prepend(t); t.click()}"
async def clip(A, sel, name, pad=22):
    el = A.locator(sel).first
    if not await el.count(): print("skip", name, sel); return
    await el.scroll_into_view_if_needed(); b = await el.bounding_box()
    if not b: return
    await A.screenshot(path=f"{SH}/{name}.png", clip={"x": max(0, b["x"]-pad), "y": max(0, b["y"]-pad), "width": b["width"]+2*pad, "height": b["height"]+2*pad})
async def login(A, port):
    await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
    await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(3000)
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "9741"; tag = sys.argv[2] if len(sys.argv) > 2 else "after"; after = tag == "after"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1470, "height": 920}, device_scale_factor=2); errs = []
            for s in (MOCK, PIN, SHIFT): await ctx.add_init_script(s)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(60000)
            await login(A, port); await A.mouse.move(2, 900)
            await A.evaluate(GO, "squad"); await A.wait_for_timeout(1500)
            await clip(A, "#front.fm .fmtop", f"{tag}-01-topbar", 4)
            await clip(A, "#front.fm .fmgo", f"{tag}-02-primary-rest")
            await A.hover("#front.fm .fmgo"); await A.wait_for_timeout(400); await clip(A, "#front.fm .fmgo", f"{tag}-03-primary-hover")
            bx = await A.locator("#front.fm .fmgo").bounding_box(); await A.mouse.move(bx["x"]+bx["width"]/2, bx["y"]+bx["height"]/2); await A.mouse.down(); await A.wait_for_timeout(200)
            await clip(A, "#front.fm .fmgo", f"{tag}-04-primary-pressed")
            if after:
                sc = await A.evaluate("()=>getComputedStyle(document.querySelector('#front.fm .fmgo')).scale")
                ok("primary pressed scales to .97", sc.startswith("0.97"), sc)
            await A.mouse.move(2, 900); await A.mouse.up(); await A.wait_for_timeout(200)
            pills = "#front.fm button:has-text('Team Report')"
            await clip(A, pills, f"{tag}-05-secondary-rest", 30)
            await A.hover(pills); await A.wait_for_timeout(400); await clip(A, pills, f"{tag}-06-secondary-hover", 30)
            await A.mouse.move(2, 900); await A.locator(pills).focus(); await A.keyboard.press("Shift+Tab"); await A.keyboard.press("Tab"); await A.wait_for_timeout(400)
            await clip(A, pills, f"{tag}-07-secondary-focus", 30)
            if after:
                op = await A.evaluate("(s)=>{const e=document.activeElement;return e&&getComputedStyle(e,'::before').opacity}", pills)
                ok("focus-visible lights the glow halo", op and float(op) > .3, op)
            await A.mouse.move(2, 900); await A.evaluate("()=>document.activeElement&&document.activeElement.blur()")
            await clip(A, "#front.fm .wsic", f"{tag}-08-icon", 14)
            await A.hover("#front.fm .wsic >> nth=0"); await A.wait_for_timeout(400); await clip(A, "#front.fm .wsic", f"{tag}-09-icon-hover", 14)
            await A.mouse.move(2, 900)
            await clip(A, "#front.fm .wssec, #front.fm .fpsubs", f"{tag}-10-tabs", 6)
            if after:
                d = await A.evaluate("()=>{const e=document.querySelector('#front.fm .wsic');const r=e.getBoundingClientRect();const x=r.left+r.width/2,y=r.top-3;const h=document.elementFromPoint(x,y);return !!(h&&(h===e||e.contains(h)))}")
                ok("small icon button answers 3px outside its visual edge (hit slop)", d)
                # edge press: down 1 px inside the right edge, hold while it scales to .97, release — the click must reach the button
                await A.evaluate("()=>{window.__eh=0;const e=document.querySelector('#front.fm button.bt-cta');e.addEventListener('click',ev=>{window.__eh++;ev.stopImmediatePropagation();ev.preventDefault()},{capture:true,once:true})}")
                eb = await A.locator("#front.fm button.bt-cta").first.bounding_box()
                await A.mouse.move(eb["x"]+eb["width"]-1, eb["y"]+eb["height"]/2); await A.mouse.down(); await A.wait_for_timeout(250); await A.mouse.up(); await A.wait_for_timeout(100)
                ok("edge press during the .97 scale still clicks the button", await A.evaluate("()=>window.__eh") == 1)
            await A.evaluate(GO, "grounds"); await A.wait_for_timeout(2500)
            await clip(A, "#front.fm .grmap, #front.fm .grctl", f"{tag}-11-grounds-hotspots", 0)
            if after:
                ov = await A.evaluate("()=>{const l=[...document.querySelectorAll('#front .grlab')].filter(e=>e.offsetParent).map(e=>e.getBoundingClientRect());let n=0;for(let i=0;i<l.length;i++)for(let j=i+1;j<l.length;j++){const a=l[i],c=l[j];if(Math.min(a.right,c.right)-Math.max(a.left,c.left)>2&&Math.min(a.bottom,c.bottom)-Math.max(a.top,c.top)>2)n++}return n}")
                ok("grounds labels do not overlap", ov == 0, ov)
            await A.evaluate(ROOM, "medical-centre"); await A.wait_for_timeout(1500); await A.evaluate("()=>{const r=document.getElementById('rvl'); r && r.remove()}")
            await A.hover(".ofcroom .ofcspot >> nth=0"); await A.wait_for_timeout(500)
            await clip(A, ".ofcroom .ofcspot >> nth=0", f"{tag}-12-room-hotspot-hover", 120)
            await A.mouse.move(2, 900)
            await A.evaluate(GO, "overview"); await A.wait_for_timeout(1200); await A.evaluate("()=>{try{localStorage.setItem('fm-theme','light')}catch(x){}}")
            await A.evaluate(GO, "squad"); await A.wait_for_timeout(1500)
            await clip(A, "#front.fm .fmtop", f"{tag}-13-light-topbar", 4)
            await A.hover(pills); await A.wait_for_timeout(400); await clip(A, pills, f"{tag}-14-light-secondary-hover", 30)
            await A.evaluate("()=>{try{localStorage.removeItem('fm-theme')}catch(x){}}")
            await A.emulate_media(reduced_motion="reduce"); await A.evaluate(GO, "overview"); await A.wait_for_timeout(1200)
            if after:
                tr = await A.evaluate("()=>getComputedStyle(document.querySelector('#front.fm .fmgo'),'::before').transitionDuration")
                ok("reduced motion: halo has no animated scale", all(float(x.strip()[:-1]) <= .15 for x in tr.split(',')), tr)
            P = await ctx.new_page(); P.set_default_timeout(60000); await P.set_viewport_size({"width": 390, "height": 844})
            await login(P, port); await P.evaluate(GO, "squad"); await P.wait_for_timeout(1500)
            await P.screenshot(path=f"{SH}/{tag}-15-phone-squad.png")
            await P.screenshot(path=f"{SH}/{tag}-16-phone-top.png", clip={"x": 0, "y": 0, "width": 390, "height": 300})
            await P.screenshot(path=f"{SH}/{tag}-17-phone-tabbar.png", clip={"x": 0, "y": 744, "width": 390, "height": 100})
            await P.evaluate(GO, "grounds"); await P.wait_for_timeout(2500); await P.screenshot(path=f"{SH}/{tag}-18-phone-grounds.png", clip={"x": 0, "y": 160, "width": 390, "height": 300})
            if after:
                small = await P.evaluate("""()=>[...document.querySelectorAll('#front.fm .fmtop button, #front.fm .tabbar button')].filter(e=>e.offsetParent).filter(e=>{const r=e.getBoundingClientRect(),cx=r.left+r.width/2;let up=0,dn=0;for(let d=0;d<30;d++){const h=document.elementFromPoint(cx,r.top+r.height/2-d);if(h&&(h===e||e.contains(h)))up=d;const g=document.elementFromPoint(cx,r.top+r.height/2+d);if(g&&(g===e||e.contains(g)))dn=d}return up+dn<43}).length""")
                ok("phone: top bar and tab bar hit areas >= 44px (<=2 left: fixed-bar edge cases)", small <= 2, small)
            errs = [e for e in errs if "wch.track" not in e]
            ok("no page errors", not errs, errs[:3])
    finally:
        srv.terminate()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
