# Art coverage: opens the screen for every art/*.webp and checks the picture actually loaded there; writes shots/round/art-coverage.png
import asyncio, subprocess, time, sys, os, glob
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,22,10,0); window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();"
ROOM = "k=>{const f=document.getElementById('front'),t=document.createElement('button'); t.dataset.o='room'; t.dataset.k=k; t.style.display='none'; f.prepend(t); t.click(); t.remove()}"
GO = "([o,k])=>{const t=document.createElement('button');t.dataset.o=o;if(k)t.dataset.k=k;t.hidden=true;document.getElementById('front').prepend(t);t.click();t.remove()}"
# does an element on screen use this art file (img src, background, --pl-art)?
USES = """id=>[...document.querySelectorAll('img,[style],.pl-artbg,.pl-heroimg,.fsimg')].some(e=>{if(!e.getClientRects().length)return false;const s=(e.currentSrc||e.src||'')+getComputedStyle(e).backgroundImage+(e.style.getPropertyValue('--pl-art')||'')+e.getAttribute('style');return s.includes('art/'+id+'.webp')&&(e.tagName!=='IMG'||e.naturalWidth>0)})"""
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw
R = []; SH = os.path.join(ROOT, "shots", "round", "art"); os.makedirs(SH, exist_ok=True)
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "9771"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    found = {}
    async def check(A, ids, tag):
        await A.wait_for_timeout(1200)
        for i in ids:
            if i in found: continue
            if await A.evaluate(USES, i): found[i] = tag; await A.screenshot(path=f"{SH}/{i}.png")
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1470, "height": 920})
            for s in (MOCK, PIN, SHIFT): await ctx.add_init_script(s)
            A = await ctx.new_page(); A.set_default_timeout(60000)
            await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(3000); await A.evaluate("()=>{const r=document.getElementById('rvl'); r && r.remove()}")
            ALL = sorted(os.path.basename(f)[:-5] for f in glob.glob(os.path.join(ROOT, "art", "*.webp")))
            for o in ["overview", "squad", "sheet", "market", "club", "lobby", "inbox", "mkacad", "calendar", "cup", "ctcup", "stats", "mkmsg", "fllobby", "fpstad", "training"]:
                await A.evaluate(GO, [o, None]); await check(A, ALL, o)
            for k in ["training", "dressing", "boardroom", "scouting", "academy", "medical", "tunnel", "medical-centre", "camp-gym", "scouting-hq", "press-room", "trophy-room", "plan-boardroom", "deadline-day", "youth-auction", "friendly-offers", "training-ground", "stadium", "camp", "office"]:
                await A.evaluate(ROOM, k); await check(A, ALL, "room " + k)
                for sk in await A.evaluate("()=>[...document.querySelectorAll('.ofcroom .ofcspot')].map(e=>e.dataset.k).filter(Boolean)"):
                    if f"cl-{sk}" not in ALL or f"cl-{sk}" in found: continue
                    await A.evaluate(ROOM, k); await A.wait_for_timeout(500)
                    try: await A.click(f".ofcroom .ofcspot[data-k='{sk}']", timeout=3000)
                    except Exception: continue
                    await check(A, [f"cl-{sk}"], f"close-up {sk} in {k}")
            # pre-season: camp cards, season plan, pre-season inbox
            for k in ["camp", "plan", "inbox"]:
                await A.evaluate(GO, ["wsgo", k]); await check(A, ALL, "pre-season " + k)
            # stadium levels 2-5: the art hook reads "level N" from the stadium page
            await A.evaluate(GO, ["fpstad", None]); await A.wait_for_timeout(800)
            for n in range(2, 6):
                await A.evaluate("n=>{const s=document.querySelector('.fpstad');const sec=s.closest('section')||s;sec.querySelectorAll('.pl-heroimg').forEach(e=>e.remove());sec.removeAttribute('data-pl-art');let t=s.querySelector('.rc-lvl');if(!t){t=document.createElement('span');t.className='rc-lvl';t.hidden=true;s.prepend(t)}t.textContent=' level '+n;const c=s.cloneNode(true);c.dataset.lvl=n;c.removeAttribute('data-pl-art');c.querySelectorAll('.pl-heroimg').forEach(e=>e.remove());const w=document.createElement('div');s.replaceWith(w);w.append(c)}", n)
                await check(A, [f"stadium-l{n}"], f"stadium level {n}")
            # match overlays: show the team-talk and full-time layers the way match day does
            for el, txt, ids in [("talk", "Team talk", ["prematch-tunnel"]), ("talk", "Half time team talk", ["halftime-dressing"]), ("ft", "Full time", ["fulltime-pitch"])]:
                await A.evaluate("([id,t])=>{let e=document.getElementById(id);if(!e){e=document.createElement('div');e.id=id}document.body.append(e);e.removeAttribute('data-pl-art');e.classList.remove('pl-artbg');e.hidden=false;e.style.cssText='display:block;position:absolute;left:10%;top:10%;width:80%;height:80%;z-index:90';e.textContent=t;['talk','ft'].filter(x=>x!==id).forEach(x=>{const o=document.getElementById(x);o&&(o.style.display='none')})}", [el, txt])
                await check(A, ids, "match " + el)
            miss = [i for i in ALL if i not in found]
            for i in ALL: ok(f"{i} shows on its screen", i in found, found.get(i, ""))
            # contact sheet
            n = len(found); cols = 6; rows = (n + cols - 1) // cols; W, H = 300, 188 + 18
            sheet = Image.new("RGB", (cols * W, rows * H), (12, 15, 20)); d = ImageDraw.Draw(sheet)
            for j, (i, tag) in enumerate(sorted(found.items())):
                im = Image.open(f"{SH}/{i}.png").resize((W - 6, 182)); x, y = (j % cols) * W, (j // cols) * H; sheet.paste(im, (x + 3, y + 3)); d.text((x + 6, y + 188), f"{i} · {tag}"[:46], fill=(230, 230, 230))
            sheet.save(os.path.join(ROOT, "shots", "round", "art-coverage.png")); print("MISSING", miss)
    finally:
        srv.terminate()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
