# Crest studio: Badge v2 gives 200 distinct, legible crests; the studio edits, undoes, compares, exports and saves into the shared league.
# Writes /tmp/crests_200.png (the 200-club contact sheet), /tmp/crests_close.png (12 close-ups) and studio screenshots.
import asyncio, subprocess, time, sys, os, base64, struct
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
from playwright.async_api import async_playwright
import _settle
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
# the 200 clubs of a public world: the game's own club pool colours and names where the world has them, drawn by club number
SHEET = """(a)=>{const [n,size,cols,pick]=a, W=window.__online._world(), K=[["#c8102e","#ffffff"],["#0b3d91","#f2c230"],["#111111","#ffffff"],["#f4f4f4","#1d2a5b"],["#6a1b9a","#ffffff"],["#0f7b3f","#ffffff"],["#e35205","#1b1b1b"],["#7a0019","#f7d117"],["#1e88e5","#ffffff"],["#ffd100","#0a0a0a"],["#8e1b1b","#7ec8e3"],["#0d1b2a","#e63946"],["#2a9d8f","#f1faee"],["#5d2e8c","#f6c445"],["#b5121b","#0a2342"],["#00594f","#ffcf3f"]];
  const spec=i=>{const C=W.clubs[i%W.clubs.length],k=K[(i*7+3)%16],f=i%3===0;return {name:C.name,a:i<W.clubs.length?C.kit.a:(f?k[1]:k[0]),b:i<W.clubs.length?C.kit.b:(f?k[0]:k[1]),year:1890+(i*17)%70,seed:W.seed||0,idx:i}};
  const ids=pick||Array.from({length:n},(_,i)=>i), el=document.createElement('div'); el.id='crsheet'; el.style.cssText='position:fixed;left:0;top:0;z-index:99999;display:grid;gap:10px;padding:18px;background:#121821;width:max-content;grid-template-columns:repeat('+cols+',max-content)';
  el.innerHTML=ids.map(i=>'<div style="display:grid;justify-items:center">'+Badge2.svg(spec(i),size)+'</div>').join(''); document.body.appendChild(el); return ids.length}"""
def png_size(data_url):
    raw = base64.b64decode(data_url.split(",", 1)[1]); return struct.unpack(">II", raw[16:24]) if raw[:8] == b"\x89PNG\r\n\x1a\n" else None
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "8973"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=["--disable-3d-apis"]);   # this part runs without WebGL: the page must work with the flat drawing alone
            ctx = await b.new_context(viewport={"width": 1470, "height": 900}, accept_downloads=True); errs = []
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script("addEventListener('DOMContentLoaded',()=>new MutationObserver(()=>{const e=document.getElementById('rvl');e&&e.remove()}).observe(document.body,{childList:true}))")
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(60000)
            await A.goto(f"http://localhost:{port}/index.html")
            # ---- the generator
            r = await A.evaluate("()=>{const out=[];for(const seed of [0,3473022557,123456,99]){const h=new Set(),d=new Set();for(let i=0;i<200;i++){const sp={name:'Club '+i,a:'#123456',b:'#ffffff',year:1900,seed,idx:i};h.add(Badge2.hash(Badge2.svg(sp,120)));d.add(Badge2.plan(sp).sig)}out.push(h.size,d.size)}return out}")
            ok("200 crests are unique by hash, and by design (shape, pattern, emblem), for 4 world seeds", all(x == 200 for x in r), str(r))
            r = await A.evaluate("""()=>{const K=[["#c8102e","#ffffff"],["#0b3d91","#f2c230"],["#111111","#ffffff"],["#f4f4f4","#1d2a5b"],["#6a1b9a","#ffffff"],["#0f7b3f","#ffffff"],["#e35205","#1b1b1b"],["#7a0019","#f7d117"],["#1e88e5","#ffffff"],["#ffd100","#0a0a0a"],["#8e1b1b","#7ec8e3"],["#0d1b2a","#e63946"],["#2a9d8f","#f1faee"],["#5d2e8c","#f6c445"],["#b5121b","#0a2342"],["#00594f","#ffcf3f"],["#101010","#14141c"],["#ffffff","#fafad2"],["#808080","#7a7a7a"],["#ff0000","#00ff00"]];
              let min=99,n=0;for(let i=0;i<200;i++)for(const k of [K[i%16],K[(i*7+3)%16].slice().reverse(),K[16+i%4]]){const p=Badge2.plan({name:'Club '+i,a:k[0],b:k[1],year:1900,seed:7,idx:i});min=Math.min(min,p.contrast,Badge2.contrast(p.midOn,p.ink));n++}return [min,n]}""")
            ok("every crest keeps its emblem at 3:1 or better against what is behind it (600 crests, including colour pairs that clash)", r[0] >= 3, f"lowest {r[0]:.2f} over {r[1]}")
            r = await A.evaluate("()=>{const E=Badge2.EMBLEMS.filter(e=>e!=='monogram');return [E.length,E.every(e=>/^M[-0-9.MLQCZ ]+$/.test(Badge2.emblem(e))),Badge2.SHAPES.length,Badge2.PATTERNS.length,['heater','iberian','pointed','roundel','oval','french','hexagon','diamond','rounded','notched'].every(s=>Badge2.SHAPES.includes(s))&&Badge.EMBLEMS.every(e=>Badge2.EMBLEMS.includes(e))&&Badge.PATTERNS.every(e=>Badge2.PATTERNS.includes(e))]}")
            ok("24+ emblems, each one path of plain vector commands; every v1 shape, pattern and emblem still exists", r[0] >= 24 and r[1] and r[4], str(r))
            r = await A.evaluate("()=>{const s=Badge2.svg({name:'Club 3',a:'#c8102e',b:'#ffffff',year:1931,seed:1,idx:3,v:2,shape:'heater',pattern:'plain',emblem:'lion',ring:'RIBEIRA',ribbon:1,stars:3},300);return [/<text|font-family|<image|gradient|url\\(http/i.test(s), s.includes('<rect width=\"100\" height=\"120\" fill') && !/<svg[^>]*style=/.test(s), s.length]}")
            ok("a crest is self-contained vector: no font, image or gradient, nothing drawn outside its outline", r[0] is False and r[1], str(r))
            r = await A.evaluate("()=>{let bad=0;for(let i=0;i<200;i++){const sp={name:'Club '+i,a:'#0b3d91',b:'#f2c230',year:1900+i%60,seed:5,idx:i};if(Badge2.svg(Object.assign({},sp,Badge2.explicit(sp)),200)!==Badge2.svg(sp,200))bad++}return bad}")
            ok("a generated crest opened in the studio is the same drawing (written-out spec equals the generated one)", r == 0, str(r))
            r = await A.evaluate("async()=>{const sp={name:'Club 9',a:'#0f7b3f',b:'#ffffff',year:1921,seed:1,idx:9};const a=await Badge2.raster(sp,256,'image/png'),b=await Badge2.raster(sp,1024,'image/png'),w=await Badge2.raster(sp,256,'image/webp');const im=new Image();im.src=a;await im.decode();const c=document.createElement('canvas');c.width=c.height=256;const g=c.getContext('2d');g.drawImage(im,0,0);return [a,b.slice(0,40)+'|'+b.length,w.slice(0,16),g.getImageData(2,2,1,1).data[3],g.getImageData(128,128,1,1).data[3]]}")
            sz = png_size(r[0])
            ok("export produces a PNG at 256 and 1024 px and a WebP, with a transparent background", sz == (256, 256) and r[1].startswith("data:image/png") and r[2].startswith("data:image/webp") and r[3] == 0 and r[4] == 255, f"{sz} corner alpha {r[3]} centre alpha {r[4]}")
            # ---- round 2: the Portuguese set and the redrawn animals
            r = await A.evaluate("()=>{const P=Badge2.PTSET, E=Badge2.EMBLEMS; let used=0; for(const seed of [0,7,3473022557]) for(let i=0;i<300;i++){ if(P.includes(Badge2.design(i,seed)[2])) used++; } const curves=k=>(Badge2.emblem(k).match(/[CQ]/g)||[]).length, lines=k=>(Badge2.emblem(k).match(/L/g)||[]).length; return [P, P.every(k=>E.includes(k)&&/^M[-0-9.MLQCZ ]+$/.test(Badge2.emblem(k))&&Badge2.emblem(k).length>300), E.length, E[E.length-1], used, curves('lion'), lines('lion'), ['eagle','wolf','stag'].map(curves), P.map(Badge2.label), new Set(Array.from({length:400},(_,s)=>Badge2.random(s+1).emblem).filter(e=>P.includes(e))).size]}")
            ok("8 Portuguese emblems (caravel, cockerel, armillary sphere, azulejo, cork oak, Moorish arch, Guimarães keep, fishing boat), each one path", r[0] == ["caravel", "cockerel", "armillary", "azulejo", "corkoak", "arch", "keep", "boat"] and r[1] and r[2] == 45 and r[3] == "monogram", str(r[:4]))
            ok("generated clubs keep their crests (the new emblems come from the studio and its randomiser only)", r[4] == 0 and r[9] >= 6, f"generated with new emblems {r[4]}, randomiser reaches {r[9]} of 8")
            ok("the lion rampant and the other animals are drawn with curves", r[5] >= 35 and r[5] > r[6] and all(x >= 20 for x in r[7]), f"lion {r[5]} curves / {r[6]} lines, eagle wolf stag {r[7]}")
            await A.evaluate("()=>{const N=Badge2.EMBLEMS.filter(e=>e!=='monogram'), el=document.createElement('div'); el.id='embsheet'; el.style.cssText='position:absolute;left:0;top:0;z-index:99999;display:grid;grid-template-columns:repeat(4,512px);gap:6px;padding:6px;background:#e9edf2;width:max-content;font:700 22px system-ui;color:#223'; el.innerHTML=N.map(k=>'<div style=\"position:relative;background:#fff\"><svg viewBox=\"0 0 100 100\" width=\"512\" height=\"512\"><path d=\"'+Badge2.emblem(k)+'\" fill=\"#14213d\"/></svg><span style=\"position:absolute;left:10px;top:6px\">'+Badge2.label(k)+'</span></div>').join(''); document.body.appendChild(el)}")
            await A.locator("#embsheet").screenshot(path="/tmp/crest_emblems_512.png"); await A.evaluate("()=>document.getElementById('embsheet').remove()")
            ok("emblem sheet at 512 px written: /tmp/crest_emblems_512.png", os.path.getsize("/tmp/crest_emblems_512.png") > 200000)
            # ---- into the league
            await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            r = await A.evaluate("()=>{const L=[...document.querySelectorAll('#front svg.crest')];return [L.length,L.filter(e=>{const c=getComputedStyle(e);return c.backgroundColor!=='rgba(0, 0, 0, 0)'||c.backgroundImage!=='none'}).length,L.filter(e=>!e.dataset.crest).length]}")
            ok("home screen: every crest is a v2 badge with no box behind it", r[0] >= 20 and r[1] == 0 and r[2] == 0, str(r)); await A.screenshot(path="/tmp/crest_home.png")
            await A.evaluate(SHEET, [200, 96, 20, None]); await A.locator("#crsheet").screenshot(path="/tmp/crests_200.png"); await A.evaluate("()=>document.getElementById('crsheet').remove()")
            await A.evaluate(SHEET, [12, 427, 4, [0, 4, 17, 27, 31, 36, 52, 65, 80, 110, 141, 156]]); await A.locator("#crsheet").screenshot(path="/tmp/crests_close.png"); await A.evaluate("()=>document.getElementById('crsheet').remove()")
            ok("contact sheets written: /tmp/crests_200.png and /tmp/crests_close.png", os.path.getsize("/tmp/crests_200.png") > 100000 and os.path.getsize("/tmp/crests_close.png") > 50000)
            # ---- the studio
            await A.evaluate("()=>document.querySelector('.fmtop [data-o=club]').click()"); await A.mouse.move(800, 450); await A.wait_for_timeout(700)
            await A.evaluate("()=>{const t=document.createElement('button');t.dataset.o='kits';t.hidden=true;document.getElementById('front').prepend(t);t.click();t.remove()}"); await A.wait_for_timeout(500); await A.click("[data-o=ksel][data-k=crest]"); await A.wait_for_timeout(400)
            ok("the studio opens in Club, Kits & crest: live crest on the stage, tools, export", await A.locator(".kroom.cst .cststage > svg[data-crest]").count() == 1 and await A.locator(".csttools button").count() == 4 and await A.locator(".cstexp button").count() == 4)
            async def walk(o):   # to the end of the stack: a club that already had the shape or pattern picked here has one step fewer
                for _ in range(4):
                    if await A.locator(f"[data-o={o}]").is_disabled(): break
                    await A.click(f"[data-o={o}]")
            sig0 = await A.locator(".cststage > svg").get_attribute("data-crest")
            await A.click(".ktabs [data-k=shape]"); n_shapes = await A.locator(".ktile").count(); await A.click(".ktile[data-v=heater]")
            await A.click(".ktabs [data-k=pattern]"); n_pats = await A.locator(".ktile").count(); await A.click(".ktile[data-v=plain]")
            await A.click(".ktabs [data-k=emblem]"); n_emb = await A.locator(".ktile").count(); await A.click(".ktile[data-v=lion]"); await A.screenshot(path="/tmp/crest_studio_emblems.png")
            ok("shape, pattern and emblem grids drive the live crest", n_shapes >= 12 and n_pats >= 12 and n_emb >= 25 and await A.locator(".cststage > svg").get_attribute("data-crest") == "heater|plain|lion", f"{n_shapes} shapes, {n_pats} patterns, {n_emb} emblems")
            await A.click("[data-o=cundo]"); a1 = await A.locator(".cststage > svg").get_attribute("data-crest"); await walk("cundo"); a2 = await A.locator(".cststage > svg").get_attribute("data-crest")
            dis = await A.locator("[data-o=cundo]").is_disabled(); saved_lbl = await A.locator(".klist button.on small").inner_text()
            await walk("credo"); a3 = await A.locator(".cststage > svg").get_attribute("data-crest")
            ok("undo walks back to the saved crest (and marks it saved again), redo returns", a1.endswith("|plain|" + sig0.split("|")[2]) and a2 == sig0 and dis and saved_lbl == "Saved" and a3 == "heater|plain|lion", f"{a1} / {a2} / {a3}")
            await A.keyboard.press("Control+z"); k1 = await A.locator(".cststage > svg").get_attribute("data-crest"); await A.keyboard.press("Control+Shift+z"); k2 = await A.locator(".cststage > svg").get_attribute("data-crest")
            ok("Ctrl Z and Ctrl Shift Z do the same", k1 != "heater|plain|lion" and k2 == "heater|plain|lion", f"{k1} / {k2}")
            await A.click("[data-o=crand]"); seed = int((await A.locator(".cstseed").inner_text())[1:]); got = await A.locator(".cststage > svg").get_attribute("data-crest")
            want = await A.evaluate("s=>{const a=Badge2.random(s),b=Badge2.random(s);return [a.shape+'|'+a.pattern+'|'+a.emblem, JSON.stringify(a)===JSON.stringify(b)]}", seed)
            ok("randomise is seeded: the seed shown gives that design every time", got == want[0] and want[1], f"#{seed} {got}"); await A.click("[data-o=cundo]")
            await A.click(".ktabs [data-k=colours]"); n_h = await A.locator("[data-o=charm]").count(); await A.click("[data-o=charm] >> nth=1"); cr = await A.locator(".cstcr b").inner_text()
            ok("colours: three colours, harmony suggestions, contrast read-out", await A.locator(".kcol").count() == 3 and n_h >= 3 and float(cr.split(":")[0]) >= 3, f"{n_h} suggestions, {cr}"); await A.screenshot(path="/tmp/crest_studio_colours.png")
            await A.click(".ktabs [data-k=text]"); await A.fill(".ktext[data-f=top]", "ARB"); await A.wait_for_timeout(350); await A.fill(".ktext[data-f=ring]", "Ribeira"); await A.wait_for_timeout(350); await A.fill(".ktext[data-f=year]", "1931"); await A.wait_for_timeout(350)
            await A.click("[data-kf=stars][data-v='3']"); await A.click("[data-kf=ribbon][data-v='1']"); await A.wait_for_timeout(150)
            r = await A.evaluate("()=>{const s=document.querySelector('.cststage > svg');return [s.dataset.t, s.querySelectorAll('path[fill=\"#e3b23c\"]').length>=3, document.activeElement&&document.activeElement.tagName]}")
            ok("text: letters, founding year, name line, ribbon and stars", r[0] == "ARB" and r[1], str(r)); await A.screenshot(path="/tmp/crest_studio.png")
            await A.click("[data-o=ccmp]"); await A.wait_for_timeout(150)
            r = await A.evaluate("()=>{const st=document.querySelector('.cststage'),i=st.querySelector('input[type=range]');i.value=30;i.dispatchEvent(new Event('input',{bubbles:true}));return [st.querySelectorAll('.cstlay svg').length, st.style.getPropertyValue('--sp'), st.querySelector('.cstlay.b svg').dataset.crest, st.querySelector('.cstlay.a svg').dataset.crest]}")
            ok("before / after: saved crest and draft side by side under one slider", r[0] == 2 and r[1] == "30%" and r[2] == sig0 and r[3] == "heater|plain|lion", str(r)); await A.screenshot(path="/tmp/crest_studio_compare.png"); await A.click("[data-o=ccmp]")
            async with A.expect_download() as dl: await A.click(".cstexp [data-f=png][data-n='1024']")
            d = await dl.value; path = await d.path(); head = open(path, "rb").read(24)
            ok("the PNG 1024 button downloads a 1024 px PNG", d.suggested_filename.endswith("-crest-1024.png") and struct.unpack(">II", head[16:24]) == (1024, 1024), d.suggested_filename)
            r = await A.evaluate("()=>{const b=document.querySelector('[data-o=ksave]'),s=getComputedStyle(b),n=v=>v.match(/[\\d.]+/g).map(Number),L=c=>{const [r,g,bl]=c.map(v=>{v/=255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)});return .2126*r+.7152*g+.0722*bl},bg=n(s.backgroundColor),fg=n(s.color),a=L(bg),c=L(fg);return [(Math.max(a,c)+.05)/(Math.min(a,c)+.05), bg.length<4||bg[3]===1, b.disabled]}")
            ok("Save changes on the Kits bar is a solid button at 4.5:1 or better", r[0] >= 4.5 and r[1] and r[2] is False, f"{r[0]:.1f}:1"); await A.locator(".fmsub").screenshot(path="/tmp/crest_savebar.png")
            await A.click("[data-o=ksave]"); await A.wait_for_timeout(1500)
            r = await A.evaluate("()=>{const O=window.__online,so=O.state.soc,c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira'),ev=so.ev.filter(e=>e.act==='crest');so.cache=null;const sp=FMSoc.crestSpec(c);return [ev.length,ev[0].v,JSON.stringify(sp),document.querySelector('.fmtop .fmlogo svg').dataset.crest,document.querySelector('.fmtop .fmlogo svg').dataset.t]}")
            ok("saving stores one crest event that replays to the same crest (league state rebuilt from events)", r[0] == 1 and r[1] == 2 and '"ring":"RIBEIRA"' in r[2] and '"stars":3' in r[2] and '"ribbon":1' in r[2] and '"year":1931' in r[2] and r[3] == "heater|plain|lion" and r[4] == "ARB", str(r))
            r = await A.evaluate("async()=>{const O=window.__online,so=O.state.soc,c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira');await O._emit('soc',{act:'crest',v:2,shape:'<b>',pattern:'nope',emblem:'x',ring:'<img src=x onerror=1>\"quoted\" ok'.repeat(3),stars:99,ribbon:'yes',year:3000,top:'<i>AB',c:'red',ca:'#12345',nolet:7});so.cache=null;const sp=FMSoc.crestSpec(c),svg=window.__online._crest?'':document.querySelector('.fmtop .fmlogo svg').outerHTML;return [JSON.stringify(sp), /<img|onerror|<b>|<i>/.test(svg)]}")
            ok("a forged crest event is cleaned in reduce(): bad shape ignored, text stripped, stars and year bounded", '"stars":0' in r[0] and '"ribbon":0' in r[0] and '"year":0' in r[0] and "<" not in r[0] and '"shape":"heater"' in r[0] and not r[1], r[0][:200])
            # ---- a v1 crest event (saved before this change) still draws
            r = await A.evaluate("async()=>{const O=window.__online,so=O.state.soc,c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira');await O._emit('soc',{act:'crest',shape:'hexagon',pattern:'stripes',emblem:'bolt',top:'OLD',year:1950,c:'#d4a537',ca:'',cb:''});so.cache=null;await new Promise(r=>setTimeout(r,300));const s=Badge2.svg(Object.assign({name:'x',a:'#111111',b:'#ffffff',idx:c},FMSoc.crestSpec(c)),120);return [s.includes('data-crest=\"hexagon|stripes|bolt\"'), s.includes('data-t=\"OLD\"')]}")
            ok("an old v1 crest event still replays into a v2 badge", r == [True, True], str(r))
            # ---- phone
            await A.set_viewport_size({"width": 390, "height": 844}); await A.wait_for_timeout(500); await A.evaluate("()=>{const f=document.getElementById('front'); f.scrollTop=0}"); await A.screenshot(path="/tmp/crest_studio_phone.png")
            await A.click(".ktabs [data-k=emblem]"); await A.click(".ktile[data-v=caravel]"); await A.wait_for_timeout(500); await A.evaluate("()=>document.querySelector('.cstexp').scrollIntoView({block:'end'})"); await A.wait_for_timeout(500)
            r = await A.evaluate("()=>{const d=document.querySelector('.fldock'), hit=(a,b)=>!(a.right<=b.left||a.left>=b.right||a.bottom<=b.top||a.top>=b.bottom), vis=d&&+getComputedStyle(d).opacity>0.05&&getComputedStyle(d).pointerEvents!=='none', dr=d?d.getBoundingClientRect():null; const over=vis?[...document.querySelectorAll('.cstexp button')].filter(b=>hit(b.getBoundingClientRect(),dr)).length:0; const top=[...document.querySelectorAll('.cstexp button')].every(b=>{const r=b.getBoundingClientRect(),e=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return r.top>innerHeight||r.bottom<0||e===b||b.contains(e)||(e&&e.closest('.tabbar'))}); const s=document.querySelector('[data-o=ksave]').getBoundingClientRect(); return [!!d, over, top, s.left>=0&&s.right<=innerWidth+1]}")
            ok("phone: the lobby bubble does not cover the crest export row, and Save stays on screen", r[1] == 0 and r[2] and r[3], str(r)); await A.screenshot(path="/tmp/crest_studio_phone_export.png")
            ok("phone: studio fits with no sideways scroll", await A.evaluate("()=>document.documentElement.scrollWidth<=innerWidth+1") and await A.locator(".cststage").count() == 1)
            errs = [e for e in errs if "wch.track" not in e]; ok("no page errors", not errs, str(errs[:3]))
            await b.close()
    finally: srv.terminate()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
