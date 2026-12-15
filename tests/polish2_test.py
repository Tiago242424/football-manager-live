# Launch polish 2: walkouts end on a win (econ replay, crafted results), fan walkout banner + thinned crowd in the 3D stadium,
# offside lines drawn into the 3D dots layer, phone match view (assistant coach strip clear of the pitch).
import asyncio, subprocess, time, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,17,13,0); window.__adv=+(localStorage.getItem('__adv')||0); Date.now=()=>T+(d()-b)+window.__adv;})();"
SHOTS = os.environ.get("SHOTS", "/tmp/p2")
from playwright.async_api import async_playwright
import _settle
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
def three_js():
    d = "/tmp/fml-three"; f = os.path.join(d, "node_modules/three/build/three.module.min.js")
    if not os.path.exists(f):
        os.makedirs(d, exist_ok=True); subprocess.run("npm init -y >/dev/null && npm i three@0.170.0 >/dev/null 2>&1", shell=True, cwd=d)
    return open(f, "rb").read()
async def login(A, port):
    await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true")
    await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "9101"; os.makedirs(SHOTS, exist_ok=True); lib = three_js()
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]); errs = []
            # ---- part 1: a walkout ends on a win (econ replay of crafted result events) ----
            ctx = await b.new_context(viewport={"width": 1470, "height": 920})
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(120000)
            await login(A, port)
            await A.evaluate("""async()=>{const O=window.__online,n=Date.now(),k=[n+15*60e3,n+4*36e5]; for(let i=2;i<14;i++) k.push(n+i*864e5); await O._emit('start',{kickoffs:k});}""")
            r = await A.evaluate("""()=>{const O=window.__online,c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira');
                const ms=Object.values(O.state.matches).filter(M=>M.round>=0&&(M.h===c||M.a===c)).sort((a,b)=>a.kickoff-b.kickoff).slice(0,3); return [c, ms.map(M=>[M.mid,M.h===c,M.kickoff])]}""")
            c, ms = r; print("INFO club matches", ms)
            homes = [m for m in ms if m[1]]
            ok("the club has an early home match to lose", len(homes) >= 1 and len(ms) >= 2)
            lose = homes[0]; later = [m for m in ms if m[2] > lose[2]][0]
            await A.evaluate(f"()=>{{window.__adv+=Math.max(0,{later[2]}-Date.now())+3600e3; localStorage.setItem('__adv',window.__adv)}}")
            await A.wait_for_timeout(300)
            r = await A.evaluate("""async a=>{const [lose,later,c]=a,O=window.__online;
                const all=Object.values(O.state.matches).filter(M=>M.kickoff<Date.now()-60e3&&!M.result).sort((x,y)=>x.kickoff-y.kickoff), steps=[];
                for(const M of all){ if(M.mid===later[0]) continue; if(M.kickoff>lose[2] && M.mid!==lose[0]) continue;
                  await O._emit('result',{mid:M.mid,score:M.mid===lose[0]?[0,3]:[0,0],hash:1,st:[]}); }
                const E1=O.econ(Date.now()), w1=E1.walk(c), s1=[w1.on,w1.why];
                const Ml=O.state.matches[later[0]]; await O._emit('result',{mid:later[0],score:Ml.h===c?[2,0]:[0,2],hash:1,st:[]});
                const E2=O.econ(Date.now()), w2=E2.walk(c); return [s1,[w2.on,w2.lose]]}""", [lose, later, c])
            ok("a 0-3 home defeat starts a walkout", r[0][0] is True and "home defeat" in r[0][1], str(r))
            ok("the next win ends it and resets the losing run", r[1][0] is False and r[1][1] == 0, str(r))
            await ctx.close()
            # ---- part 2: 3D stadium: banner, thinned crowd, offside lines ----
            ctx = await b.new_context(viewport={"width": 1470, "height": 900})
            await ctx.route("https://cdn.jsdelivr.net/npm/three@0.170.0/**", lambda r: r.fulfill(body=lib, content_type="text/javascript", headers={"access-control-allow-origin": "*"}))
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(90000)
            await login(A, port)
            for attempt in range(4):
                for k in range(30):
                    if await A.evaluate("()=>!!document.querySelector('[data-o=friendlyai]')"): break
                    await A.evaluate("()=>{const b=document.querySelector('.fmtop [data-o=lobby]')||[...document.querySelectorAll('[data-o=fllobby]')].find(x=>x.offsetParent); b&&b.click()}"); await A.mouse.move(800, 450); await A.wait_for_timeout(1000)
                await A.evaluate("()=>{const b=document.querySelector('[data-o=friendlyai]'); b&&b.click()}")
                for k in range(40):
                    await A.wait_for_timeout(1000); await A.evaluate("()=>{const r=document.getElementById('readyb'); r&&r.offsetParent&&r.click()}")
                    if await A.evaluate("()=>document.body.classList.contains('inmatch')"): break
                if await A.evaluate("()=>document.body.classList.contains('inmatch')"): break
            await A.wait_for_function("()=>document.body.classList.contains('inmatch') && window.__fm.am && window.__fm.am.tick>50", timeout=120000)
            await A.wait_for_function("()=>window.__st3d && window.__st3d.on && window.__st3d.crowd", timeout=30000)
            await A.evaluate("()=>Stadium.skipIntro()"); await A.wait_for_timeout(600)
            n0 = await A.evaluate("()=>window.__st3d.crowd"); w0 = await A.evaluate("()=>window.__st3d.walk")
            await A.evaluate("()=>{window.__walkout='Atlético Ribeira fans protest: 5 defeats in a row'; window.__fm.setLook({a:'#123456',b:'#ffffff'},{a:'#aa3333',b:'#ffffff'},'clear','CVE',2)}")
            await A.wait_for_function("()=>window.__st3d && window.__st3d.on && window.__st3d.crowd", timeout=30000); await A.wait_for_timeout(1500)
            r = await A.evaluate("()=>[window.__st3d.walk, window.__st3d.crowd, JSON.stringify(window.__st3d.bn), true]"); print('INFO bn', r)
            ok("walkout: the 3D stadium hangs a banner on the home end stand", r[0] is True and not w0, str(r))
            await A.evaluate("()=>{window.__walkout=''; window.__fm.setLook({a:'#123456',b:'#ffffff'},{a:'#aa3333',b:'#ffffff'},'clear','CVE',2)}")
            await A.wait_for_function("()=>window.__st3d && window.__st3d.on && window.__st3d.crowd", timeout=30000); await A.wait_for_timeout(1500)
            r2 = await A.evaluate("()=>[window.__st3d.walk, window.__st3d.crowd]")
            ok("no walkout: no banner", r2[0] is False, str(r2))
            await A.evaluate("()=>{window.__walkout='Atlético Ribeira fans protest: 5 defeats in a row'; window.__fm.setLook({a:'#123456',b:'#ffffff'},{a:'#aa3333',b:'#ffffff'},'clear','CVE',2)}")
            await A.wait_for_function("()=>window.__st3d && window.__st3d.on && window.__st3d.crowd", timeout=30000); await A.wait_for_timeout(1500)
            r3 = await A.evaluate("()=>[window.__st3d.walk, window.__st3d.crowd]")
            ok("walkout: the home stands are thinned (fewer fans than a full house)", r3[0] and r3[1] < r2[1] * 0.85, f"{r3} vs {r2}")
            await A.screenshot(path=f"{SHOTS}/walkout3d_1470.png")
            await A.evaluate("()=>{window.__walkout=''; window.__fm.setLook({a:'#123456',b:'#ffffff'},{a:'#aa3333',b:'#ffffff'},'clear','CVE',2)}")
            await A.wait_for_function("()=>window.__st3d && window.__st3d.on && window.__st3d.crowd", timeout=30000); await A.wait_for_timeout(1200)
            # offside lines in the dots layer
            r = await A.evaluate("""async()=>{const n0=XRay.lineN; XRay._testOff({kind:'Offside',team:0,margin:0.6,verdict:'Offside confirmed'}); await new Promise(r=>setTimeout(r,700));
              const L=window.__dots, cv=L.cv, d=cv.getContext('2d').getImageData(0,0,cv.width,cv.height).data; let blue=0; for(let i=0;i<d.length;i+=4) if(d[i+3]>150&&d[i]<130&&d[i+1]>160&&d[i+2]>220) blue++; return [XRay.lineN-n0, blue]}""")
            ok("offside check draws its lines into the 3D dots layer", r[0] >= 1 and r[1] > 50, str(r))
            await A.screenshot(path=f"{SHOTS}/offside3d_1470.png")
            # ---- part 3: phone ----
            await A.set_viewport_size({"width": 390, "height": 844}); await A.wait_for_timeout(1500)
            await A.screenshot(path=f"{SHOTS}/phone_390.png")
            r = await A.evaluate("""()=>{const q=(x,y)=>Stadium.project(x,y), P=[[0,0],[105,0],[105,68],[0,68]].map(([x,y])=>q(x,y)), x0=Math.min(...P.map(p=>p[0])), x1=Math.max(...P.map(p=>p[0])), y0=Math.min(...P.map(p=>p[1])), y1=Math.max(...P.map(p=>p[1]));
              const ov=id=>{const e=document.getElementById(id); if(!e) return null; const s=getComputedStyle(e); if(s.display==='none'||s.visibility==='hidden'||e.hidden) return null; const r=e.getBoundingClientRect(); if(!r.width) return null;
                const w=Math.max(0,Math.min(r.right,x1)-Math.max(r.left,x0)), h=Math.max(0,Math.min(r.bottom,y1)-Math.max(r.top,y0)); return [id, Math.round(w*h), Math.round(r.width), Math.round(r.height), Math.round(r.top)]};
              return {pitch:[x0,y0,x1,y1].map(Math.round), advb:ov('advb'), adv:ov('adv'), coach:ov('coach'), idle:ov('idlec')}}""")
            await A.evaluate("()=>{const b=document.getElementById('advb'); b&&b.click()}"); await A.wait_for_timeout(600); await A.screenshot(path=f"{SHOTS}/phone_adv_390.png")
            r["advOpen"] = await A.evaluate("""()=>{const e=document.getElementById('adv'); if(!e) return null; const r=e.getBoundingClientRect(), P=[[0,0],[105,68]].map(([x,y])=>Stadium.project(x,y)), ys=P.map(p=>p[1]); return [Math.round(r.top), Math.round(r.height), Math.round(Math.max(...ys))]}""")
            print("INFO phone", json.dumps(r))
            bad = [v for k, v in r.items() if k not in ('pitch', 'advOpen') and v and v[1] > 0]
            print("INFO the opened advice menu (a dismissable dialog) spans", r["advOpen"])
            ok("phone: the assistant coach strip does not cover the pitch", not bad, json.dumps(r))
            errs = [e for e in errs if "wch.track" not in e]
            ok("no page errors", not errs, str(errs[:2]))
            await b.close()
    finally: srv.terminate()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
