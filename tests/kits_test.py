# Kits and crest: editor works, saves into the shared league, colours reach the world, and 200 clubs get 200 different crest designs.
import asyncio, subprocess, time, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
from playwright.async_api import async_playwright
import _settle
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "8969"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1470, "height": 900}); errs = []
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(60000)
            await A.goto(f"http://localhost:{port}/index.html")
            # 200 clubs, 200 different crest designs (shape, pattern, emblem), for several world seeds
            r = await A.evaluate("()=>{const out=[];for(const seed of [0,3473022557,123456,99]){const set=new Set();for(let i=0;i<200;i++){const s=Badge.svg({name:'Club '+i,a:'#123456',b:'#ffffff',seed,idx:i},40);const m=s.match(/<path d=\"([^\"]+)\"\\/><\\/clipPath>/);set.add(m[1]+'|'+s.length+'|'+(s.match(/<path d=\"(M[^\"]+)\" fill=\"#/g)||[]).join(''))}out.push(set.size)}return out}")
            ok("200 clubs get 200 different crest designs (4 world seeds)", all(x == 200 for x in r), str(r))
            r = await A.evaluate("()=>{const k=Kit.defaults(5,'#aa2233','#f1c40f');return Kit.KINDS.every(x=>k[x]&&Kit.svg(k[x],50).startsWith('<svg'))&&k.home.c1==='#aa2233'&&k.away.c1==='#f1c40f'}")
            ok("default kit set: home in club colours, away inverted, all four draw", r)
            await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            await A.evaluate("()=>document.querySelector('.fmtop [data-o=club]').click()"); await A.mouse.move(800, 450); await A.wait_for_timeout(700)
            await A.click(".fmsub [data-o=kits]"); await A.wait_for_timeout(600)
            ok("Kits & crest opens from Club: 6 entries (5 kits and the crest), big shirt, disc", await A.locator(".klist button").count() == 6 and await A.locator(".kbig svg").count() == 1 and await A.locator(".kcrestrow svg").count() == 1)
            await A.screenshot(path="/tmp/kits_home.png")
            await A.click(".ktabs [data-k=pattern]"); await A.click(".ktile[data-v=stripes]"); await A.click(".ktabs [data-k=model]"); await A.click(".ktile[data-v=v]")
            await A.click(".ktabs [data-k=trim]"); await A.click(".kseg [data-kf=shoulder][data-v=panel]")
            ok("changes mark the kit as not saved and enable Save", "Not saved" in await A.locator(".klist button.on").inner_text() and await A.locator("[data-o=ksave]").is_enabled())
            await A.click(".ktabs [data-k=colours]"); await A.evaluate("()=>__kitCol('c1','#aa2233')"); await A.wait_for_timeout(400); await A.evaluate("()=>__kitCol('c2','#f1c40f')"); await A.wait_for_timeout(400)
            await A.screenshot(path="/tmp/kits_edit.png")
            await A.click("[data-o=ksel][data-k=crest]"); await A.click(".ktabs [data-k=shape]"); await A.click(".ktile[data-v=hexagon]"); await A.click(".ktabs [data-k=emblem]"); await A.click(".ktile[data-v=bolt]")
            await A.click(".ktabs [data-k=text]"); await A.fill(".ktext >> nth=0", "ARB"); await A.wait_for_timeout(400)
            await A.screenshot(path="/tmp/kits_crest.png")
            await A.click("[data-o=ksave]"); await A.wait_for_timeout(1500)
            r = await A.evaluate("()=>{const O=window.__online,W=O._world(),c=W.clubs.map(x=>x.name).indexOf('Atlético Ribeira');return [W.clubs[c].kit.a,W.clubs[c].kit.b,document.querySelectorAll('.klist small').length, [...document.querySelectorAll('.klist small')].every(e=>e.textContent==='Saved')]}")
            ok("saved: home colours become the club colours in the world", r[0] == "#aa2233" and r[1] == "#f1c40f" and r[3], str(r))
            r = await A.evaluate("()=>{const s=document.querySelector('.fmtop .fmlogo').innerHTML;return s.includes('L94 28 V92')&&s.includes('ARB')}")
            ok("saved crest (hexagon, ARB) shows in the navigation, in the new club colours", r and await A.evaluate("()=>document.querySelector('.fmtop .fmlogo').innerHTML.includes('#aa2233')"))
            n = await A.evaluate("()=>{const so=window.__online.state.soc; so.cache=null; return so.ev.filter(e=>e.act==='kit'||e.act==='crest').length}")
            ok("the kit and crest are stored as league events (what every device replays)", n == 2, str(n))
            await A.click(".fmsub [data-o=finances]"); await A.wait_for_timeout(400); await A.click(".fmsub [data-o=kits]"); await A.wait_for_timeout(600)
            await A.click("[data-o=ksel][data-k=home]"); await A.wait_for_timeout(300)
            r = await A.evaluate("()=>{const t=document.querySelector('.kbig').innerHTML;return [t.includes('#aa2233'), t.includes('M72 24 L100 58')]}")
            ok("re-derived from the events the kit comes back (colour and V neck)", r == [True, True], str(r))
            # the office jacket opens the editor
            await A.click(".fmtop [data-o=office]"); await A.mouse.move(800, 450); await A.wait_for_timeout(500)
            await A.evaluate("()=>[...document.querySelectorAll('.ofcspot')].find(e=>e.getAttribute('aria-label').startsWith('Jacket')).click()"); await A.wait_for_timeout(600)
            ok("office jacket opens Kits & crest", await A.locator(".kroom").count() == 1)
            # a match uses the saved kit
            await A.evaluate("()=>document.querySelector('.fmtop [data-o=lobby]').click()"); await A.mouse.move(800, 450); await A.wait_for_timeout(800)
            await A.evaluate("()=>{const b=document.querySelector('[data-o=friendlyai]'); b&&b.click()}"); await A.wait_for_timeout(40000)
            r = await A.evaluate("()=>{const s=document.documentElement.style;return [s.getPropertyValue('--home').trim(), s.getPropertyValue('--away').trim()]}")
            ok("the friendly is played in the saved kit colours", "#aa2233" in r, str(r)); await A.screenshot(path="/tmp/kits_match.png")
            # phone
            await A.set_viewport_size({"width": 390, "height": 844}); await A.wait_for_timeout(500); await A.screenshot(path="/tmp/kits_phone.png", full_page=False)
            ok("phone: no sideways scroll", await A.evaluate("()=>document.documentElement.scrollWidth<=innerWidth+1"))
            errs = [e for e in errs if "wch.track" not in e]; ok("no page errors", not errs, str(errs[:3]))
            await b.close()
    finally: srv.terminate()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
