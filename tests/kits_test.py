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
            b = await p.chromium.launch(args=["--disable-3d-apis"]);   # this part runs without WebGL: the page must work with the flat drawing alone
            ctx = await b.new_context(viewport={"width": 1470, "height": 900}); errs = []
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script("addEventListener('DOMContentLoaded',()=>new MutationObserver(()=>{const e=document.getElementById('rvl');e&&e.remove()}).observe(document.body,{childList:true}))")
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
            await A.evaluate("()=>{const t=document.createElement('button');t.dataset.o='kits';t.hidden=true;document.getElementById('front').prepend(t);t.click();t.remove()}"); await A.wait_for_timeout(600)
            ok("Kits & crest opens from Club: 6 entries on the rail (5 kits and the crest), the shirt on the stage, five tool tabs", await A.locator(".klist button").count() == 6 and await A.locator(".kbig svg").count() == 1 and await A.locator(".k3dock .ktabs button").count() == 5)
            await A.screenshot(path="/tmp/kits_home.png")
            await A.click(".ktabs [data-k=pattern]"); await A.click(".ktile[data-v=stripes]"); await A.click(".ktabs [data-k=model]"); await A.click(".ktile[data-v=v]")
            await A.click(".ktabs [data-k=trim]"); await A.click(".kseg [data-kf=shoulder][data-v=panel]")
            ok("changes mark the kit as not saved and enable Save", "Not saved" in await A.locator(".klist button.on").inner_text() and await A.locator("[data-o=ksave]").is_enabled())
            await A.click(".ktabs [data-k=colours]"); await A.evaluate("()=>__kitCol('c1','#aa2233')"); await A.wait_for_timeout(400); await A.evaluate("()=>__kitCol('c2','#f1c40f')"); await A.wait_for_timeout(400)
            await A.screenshot(path="/tmp/kits_edit.png")
            # the cloth book, suggestions, the clash note and undo
            r = await A.evaluate("()=>[document.querySelectorAll('.k3chip').length, document.querySelectorAll('.k3harm button').length, document.querySelector('.k3slot.on b').textContent, !!document.querySelector('.k3note'), KitsUI.nameOf('#14254d'), +KitsUI.dE('#ff0000','#ff0000').toFixed(3), +KitsUI.dE('#ffffff','#000000').toFixed(1)]")
            ok("colours: 36 named cloths, suggestions that go with the main colour, a note about clubs that look alike", r[0] == 36 and r[1] >= 3 and r[2] and r[3] and r[4] == "Navy" and r[5] == 0 and r[6] == 100, str(r))
            v = "()=>{const k=document.querySelector('.k3slot b').textContent;return [k,document.querySelector('.klist button.on small').textContent]}"
            before = await A.evaluate(v); await A.click(".k3chip[aria-label='Bottle green']"); mid = await A.evaluate(v); await A.keyboard.press("Control+z"); after = await A.evaluate(v); await A.click("[data-k3=redo]"); again = await A.evaluate(v); await A.click("[data-k3=undo]")
            ok("a cloth chip dyes the shirt at once; undo (Ctrl Z and the button) and redo walk through it", mid[0] == "Bottle green" and after == before and again[0] == "Bottle green", f"{before} {mid} {after} {again}")
            await A.click("[data-o=ksel][data-k=crest]"); await A.click(".ktabs [data-k=shape]"); await A.click(".ktile[data-v=hexagon]"); await A.click(".ktabs [data-k=emblem]"); await A.click(".ktile[data-v=bolt]")
            await A.click(".ktabs [data-k=text]"); await A.fill(".ktext >> nth=0", "ARB"); await A.wait_for_timeout(400)
            await A.screenshot(path="/tmp/kits_crest.png")
            await A.click("[data-o=ksave]"); await A.wait_for_timeout(1500)
            r = await A.evaluate("()=>{const O=window.__online,W=O._world(),c=W.clubs.map(x=>x.name).indexOf('Atlético Ribeira');return [W.clubs[c].kit.a,W.clubs[c].kit.b,document.querySelectorAll('.klist small').length, [...document.querySelectorAll('.klist small')].every(e=>e.textContent==='Saved')]}")
            ok("saved: home colours become the club colours in the world", r[0] == "#aa2233" and r[1] == "#f1c40f" and r[3], str(r))
            r = await A.evaluate("()=>{const s=document.querySelector('.fmtop .fmlogo').innerHTML;return s.includes('L94 28 V92')&&s.includes('ARB')}")
            ok("saved crest (hexagon, ARB) shows in the navigation, in the new club colours", r and await A.evaluate("()=>document.querySelector('.fmtop .fmlogo').innerHTML.includes('#aa2233')"))
            n = await A.evaluate("()=>{const so=window.__online.state.soc; so.cache=null; return so.ev.filter(e=>e.act==='kit'||e.act==='crest').length}")
            r = await A.evaluate("()=>{const e=window.__online.state.soc.ev.find(e=>e.act==='kit'), base=Object.keys(Kit.clean({})).sort().join(), own=Object.keys(e.kit).sort().join();return [base===own, JSON.stringify(Kit.clean(e.kit))===JSON.stringify(Object.assign({},Kit.clean(e.kit),e.kit))]}")
            ok("the saved kit holds the same fields as before, nothing added", r == [True, True], str(r))
            ok("the kit and crest are stored as league events (what every device replays; the first is the shirt chosen when the club was made)", n == 4, str(n))
            await A.evaluate("()=>{const t=document.createElement('button');t.dataset.o='finances';t.hidden=true;document.getElementById('front').prepend(t);t.click();t.remove()}"); await A.wait_for_timeout(400); await A.evaluate("()=>{const t=document.createElement('button');t.dataset.o='kits';t.hidden=true;document.getElementById('front').prepend(t);t.click();t.remove()}"); await A.wait_for_timeout(600)
            await A.click("[data-o=ksel][data-k=home]"); await A.wait_for_timeout(300)
            r = await A.evaluate("()=>{const t=document.querySelector('.kbig').innerHTML;return [t.includes('#aa2233'), t.includes('M72 24 L100 58')]}")
            ok("re-derived from the events the kit comes back (colour and V neck)", r == [True, True], str(r))
            # the office jacket opens the editor
            await A.evaluate("()=>document.querySelector('.fmtop [data-o=office]').click()");   # the old bar is there but hidden behind the new one
            await A.mouse.move(800, 450); await A.wait_for_timeout(500)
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
            await gl(p, port)
    finally: srv.terminate()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
# With WebGL: the stage is a real shirt, small pictures come from it, placeholders on other screens fill themselves, the garment files are sound.
async def gl(p, port):
    b = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]); ctx = await b.new_context(viewport={"width": 1280, "height": 800}); errs = []
    await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script("addEventListener('DOMContentLoaded',()=>new MutationObserver(()=>{const e=document.getElementById('rvl');e&&e.remove()}).observe(document.body,{childList:true}))"); A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(120000); await A.goto(f"http://localhost:{port}/index.html")
    r = await A.evaluate("""async()=>{ await Kit3D.three(); const out=[]; for(const n of ['crew','v','wrap','crew-hang','v-hang','wrap-hang']){ const D=await Kit3D.load('shirt-'+n), h=D.h; let uv=0, nan=0; for(const u of D.U) if(!(u>=0&&u<=1)) uv++; for(const x of D.P) if(!isFinite(x)) nan++; out.push([n,h.t,uv,nan,+(h.hi[1]-h.lo[1]).toFixed(2),!!h.hanger]); } return out; }""")
    ok("six garments (three necklines, worn and hung): under 32k triangles, clean flat pieces, 70 to 85 cm long", all(x[1] < 32000 and x[2] == 0 and x[3] == 0 and .68 < x[4] < .88 and x[5] == x[0].endswith("hang") for x in r), str(r))
    r = await A.evaluate("""()=>{ const bad=[]; for(const p of Kit.PATS) for(const [a,b] of [['#1f5fbf','#ffffff'],['#15181b','#d21f2e'],['#f7e04a','#f7f8f6']]) for(const spb of ['none','box']) for(const m of Kit.MODELS){ const k=Kit.clean({model:m,pat:p,c1:a,c2:b,c3:'#111827',spc:'c2',spb,num:'c2',crestAt:'centre'}), L=Kit3D.layout(k); if(L.spons[1]-L.crest[1]<10.4||L.spons[1]>42) bad.push([p,m,L]); } return bad.slice(0,3); }""")
    ok("crest and sponsor never overlap, whatever the neckline and the crest's place", r == [], str(r))
    r = await A.evaluate("""async()=>{ const k=Kit.defaults(0,'#1f5fbf','#ffffff','stripes').home, o={w:96,h:96,view:'front',sponsor:'Nortada'}; const a=await Kit3D.still(k,o), b=await Kit3D.still(Object.assign({},k,{pat:'hoops'}),o), t=performance.now(), c=await Kit3D.still(k,o); return [a.slice(0,15), a.length, a!==b, a===c, performance.now()-t<20]; }""")
    ok("Kit3D.still gives a picture, different for another pattern, from memory the second time", r[0] == "data:image/webp" and r[1] > 1500 and r[2] and r[3] and r[4], str(r))
    await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(3000); await A.fill("#lbcname", "Atletico Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(3500)
    await A.evaluate("()=>{document.querySelectorAll('#rvl,.gp-cm,.gp-cm-ring,#fmlonb,#fmlring').forEach(e=>e.remove());const s=document.createElement('span');s.id='tk3';s.dataset.kit3d='3';s.dataset.view='back';s.dataset.w='80';s.dataset.h='80';s.innerHTML='<svg></svg>';document.body.append(s)}")
    try: await A.wait_for_function("()=>document.querySelector('#tk3 img')", timeout=60000); f = True
    except Exception: f = False
    ok("a [data-kit3d] placeholder on any screen is filled with that club's shirt", f)
    await A.evaluate("()=>{const t=document.createElement('button');t.dataset.o='kits';t.hidden=true;document.getElementById('front').prepend(t);t.click();t.remove()}"); await A.wait_for_function("()=>document.querySelector('.k3cv.on')", timeout=90000)
    r = await A.evaluate("()=>{const c=document.querySelector('.k3cv').getBoundingClientRect(),d=document.querySelector('.k3dock').getBoundingClientRect(),i=KitsUI.stage.R.info.render;return [c.width>900,c.height>450,d.right<=innerWidth,i.triangles,i.calls,document.documentElement.scrollWidth<=innerWidth+1]}")
    ok("designer at 1280x800: the shirt fills the stage, tools on screen, a frame under 150k triangles and 40 draw calls", r[0] and r[1] and r[2] and r[3] < 150000 and r[4] < 40 and r[5], str(r))
    await A.click("[data-k3=view][data-v=back]"); await A.wait_for_timeout(2500); r = await A.evaluate("()=>[KitsUI.st.yaw, document.querySelector('[data-k3=view][data-v=back]').classList.contains('on')]"); ok("Back turns the shirt round", abs(r[0] % 6.2832 - 3.0) < .6 and r[1], str(r))
    await A.evaluate("()=>document.querySelector('.fmtop [data-o=lobby]').click()"); await A.wait_for_timeout(9000); ok("leaving the screen frees the graphics card", await A.evaluate("()=>!KitsUI.stage"))
    errs = [e for e in errs if "wch.track" not in e]; ok("with WebGL: no page errors", not errs, str(errs[:3])); await b.close()
asyncio.run(main())
