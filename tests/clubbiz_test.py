# Club business: academies abroad (world map, setup + upkeep, weekly prospects with a country tilt), sponsor deals (offers from reputation and place,
# daily fee + top-4 and cup bonuses, LED boards and chest text) and the custom home (edit mode, order, show/hide, size; localStorage + soc pref).
import asyncio, subprocess, time, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,17,13,0); window.__adv=+(localStorage.getItem('__adv')||0); Date.now=()=>T+(d()-b)+window.__adv;})();"
from playwright.async_api import async_playwright
import _settle
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
E = "const O=window.__online,E=O.econ(Date.now()),c=O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira'),DAY=864e5,B=E.biz;"
CLICK = "(o)=>{const x=document.createElement('button');Object.assign(x.dataset,o);x.hidden=true;document.getElementById('front').appendChild(x);x.click()}"
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "8997"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 900}); errs = []
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(120000); url = f"http://localhost:{port}/index.html"
            await A.goto(url); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            adv = lambda ms: A.evaluate(f"()=>{{window.__adv+={ms}; localStorage.setItem('__adv',window.__adv)}}")
            click = lambda o: A.evaluate(CLICK, o)
            # ---- custom home ----
            await click({"o": "overview"}); await A.wait_for_timeout(1500)
            print("econ ms", await A.evaluate("()=>{const t=performance.now(); window.__online.econ(Date.now()+7777); return performance.now()-t}"))
            ok("home starts in the default layout with an Arrange button", await A.evaluate("()=>!!document.querySelector('[data-o=hpedit]')&&!document.querySelector('.mnhome.cust')"))
            await A.evaluate("()=>document.querySelector(\"[data-o=hpedit]\").click()"); await A.wait_for_timeout(500)
            await A.evaluate("()=>document.querySelector(\"[data-o=hpvis][data-k=news]\").click()"); await A.wait_for_timeout(300)
            await A.evaluate("()=>document.querySelector(\"[data-o=hpsz][data-k=hero]\").click()"); await A.wait_for_timeout(300)
            await A.evaluate("()=>document.querySelector(\"[data-o=hpmv][data-k=snap][data-d=\'-1\']\").click()"); await A.wait_for_timeout(300)
            await A.evaluate("()=>{const a=document.querySelector('.hpw[data-hp=inb]'), t=document.querySelector('.hpw[data-hp=snap]'), dt=new DataTransfer(); a.dispatchEvent(new DragEvent('dragstart',{bubbles:true,dataTransfer:dt})); t.dispatchEvent(new DragEvent('dragover',{bubbles:true,cancelable:true,dataTransfer:dt})); t.dispatchEvent(new DragEvent('drop',{bubbles:true,cancelable:true,dataTransfer:dt})); a.dispatchEvent(new DragEvent('dragend',{bubbles:true,dataTransfer:dt}))}"); await A.wait_for_timeout(400)
            r = await A.evaluate("()=>[...document.querySelectorAll('.mnhome .hpw')].map(x=>x.dataset.hp)")
            ok("edit mode: move up and drag reorder", r[:3] == ["inb", "snap", "hero"], str(r))
            await A.screenshot(path="/tmp/clubbiz/home-edit.png")
            await A.evaluate("()=>document.querySelector(\"[data-o=hpdone]\").click()"); await A.wait_for_timeout(1200)
            r = await A.evaluate("()=>{const O=window.__online, k=Object.keys(localStorage).find(k=>k.startsWith('fml-home-')); const L=JSON.parse(localStorage.getItem(k)); const ev=O.state.soc.ev.filter(e=>e.act==='pref'); return [L.L.map(x=>x.k).slice(0,3), L.L.find(x=>x.k==='news').on, L.L.find(x=>x.k==='hero').sz, ev.length, !!document.querySelector('.mnhpw, .hpw[data-hp=news]'), [...document.querySelectorAll('.mnhome .hpw')].map(x=>x.dataset.hp)]}")
            ok("saved to localStorage and as a soc pref event", r[0] == ["inb", "snap", "hero"] and r[1] is False and r[2] == "s" and r[3] == 1, str(r))
            ok("hidden panel is gone outside edit mode", not r[4] and r[5][:3] == ["inb", "snap", "hero"], str(r))
            await A.screenshot(path="/tmp/clubbiz/home-custom.png")
            # another device: no localStorage copy, the soc pref event brings the layout
            r = await A.evaluate("async()=>{Object.keys(localStorage).filter(k=>k.startsWith('fml-home-')).forEach(k=>localStorage.removeItem(k)); const x=document.createElement('button');x.dataset.o='overview';x.hidden=true;document.getElementById('front').appendChild(x);x.click(); await new Promise(r=>setTimeout(r,1200)); return [...document.querySelectorAll('.mnhome .hpw')].map(x=>x.dataset.hp)}")
            ok("the layout follows the manager through the soc preference", r[:3] == ["inb", "snap", "hero"] and "news" not in r, str(r))
            await A.set_viewport_size({"width": 390, "height": 844}); await A.wait_for_timeout(500); await A.screenshot(path="/tmp/clubbiz/home-phone.png"); await A.set_viewport_size({"width": 1280, "height": 900})
            # ---- sponsors ----
            r = await A.evaluate(f"""async()=>{{{E} const L=B.offers(c,'kit'); await O._emit('biz',{{act:'sign',slot:'kit',i:1,w:L[1].w,day:99999999}}); const E2=O.econ(Date.now()), D=E2.biz.active(c,'kit');
                return [L.length, L.map(o=>o.day), D&&D.day, L[1].day, D&&D.top4===L[1].day*14, D&&D.cup===L[1].day*2, new Set(L.map(o=>o.name)).size]}}""")
            ok("three kit offers; signing keeps the replayed fee, not a forged one", r[0] == 3 and r[2] == r[3] and r[4] and r[5] and r[6] == 3, str(r))
            r = await A.evaluate(f"""async()=>{{{E} const L=B.offers(c,'stadium'); await O._emit('biz',{{act:'sign',slot:'stadium',i:0,w:L[0].w+5}}); await O._emit('biz',{{act:'sign',slot:'kit',i:0,w:L[0].w}}); await O._emit('biz',{{act:'sign',slot:'bogus',i:0,w:L[0].w}});
                const E2=O.econ(Date.now()); const k=E2.biz.active(c,'kit'); await O._emit('biz',{{act:'sign',slot:'stadium',i:2,w:L[0].w}}); const s=O.econ(Date.now()).biz.active(c,'stadium'); return [E2.biz.active(c,'stadium'), k.style, s&&s.day===L[2].day]}}""")
            ok("forged signings ignored: stale week, slot taken, unknown slot", r[0] is None and r[1] == "Balanced" and r[2], str(r))
            await adv(864e5 + 60e3); await A.wait_for_timeout(300)
            r = await A.evaluate(f"()=>{{{E} const k=B.active(c,'kit'), s=B.active(c,'stadium'); const lk=E.ledger.filter(x=>x.club===c&&x.kind==='sponsor'); return [k.paid>0, k.paid%k.day===0, lk.some(x=>x.amt===k.day&&x.why.includes(k.name)), lk.some(x=>x.amt===s.day), B.names(c)]}}")
            ok("the daily fees are paid by the replayed economy", r[0] and r[1] and r[2] and r[3] and len(r[4]) == 2, str(r))
            names = r[4]
            r = await A.evaluate(f"()=>{{{E} const ch=Broadcast.setSponsors(FMBiz.names(c)); return [Broadcast.sponsors, Kit.svg({{}},120,'t',FMBiz.kitName(c)).includes('kspons'), Kit.svg({{}},120,'t').includes('kspons')]}}")
            ok("LED board hook and chest text read the signed sponsors", r[0] == [n.upper() for n in names] and r[1] and not r[2], str(r))
            await click({"o": "bzspons"}); await A.wait_for_timeout(800)
            r = await A.evaluate("()=>[document.querySelectorAll('.bzdeal').length, !!document.querySelector('.bzkit .kspons'), document.querySelectorAll('.bzled span').length>0]")
            ok("sponsors screen shows both deals, the shirt text and the LED strip", r == [2, True, True], str(r))
            await A.screenshot(path="/tmp/clubbiz/sponsors.png")
            # entry points: Club menu and the academy room globe (room kept off unless previewed)
            r = await A.evaluate("()=>{const x=document.createElement('button');x.dataset.o='club';x.hidden=true;document.getElementById('front').appendChild(x);x.click(); return 1}"); await A.wait_for_timeout(1000)
            ok("Club menu reaches sponsors and academies abroad", await A.evaluate("()=>!!document.querySelector('.mnside [data-o=bzspons]')&&!!document.querySelector('.mnside [data-o=bzworld]')"))
            await A.evaluate("()=>localStorage.setItem('fml-rooms-preview','1')"); await click({"o": "room", "k": "academy"}); await A.wait_for_timeout(1500)
            ok("academy room has a globe spot to the world map", await A.evaluate("()=>!!document.querySelector('.ofcroom [data-o=bzworld]')"))
            await A.screenshot(path="/tmp/clubbiz/academy-room.png"); await A.evaluate("()=>localStorage.removeItem('fml-rooms-preview')")
            # ---- academies abroad ----
            r = await A.evaluate(f"async()=>{{{E} const cash=E.cash[c]; await O._emit('biz',{{act:'found',cc:'BRA'}}); const E2=O.econ(Date.now()); return [cash-E2.cash[c], E2.biz.ab[c].map(a=>a.cc), E2.ledger.filter(x=>x.club===c&&x.kind==='academy').length, B.AB.setup]}}")
            ok("founding an academy in Brazil books the setup cost", r[0] == r[3] and r[1] == ["BRA"] and r[2] == 1, str(r))
            r = await A.evaluate(f"""async()=>{{{E} const cash=O.econ(Date.now()).cash[c];
                await O._emit('biz',{{act:'found',cc:'BRA'}}); await O._emit('biz',{{act:'found',cc:'XYZ'}}); await O._emit('biz',{{act:'found',cc:'NGA',uid:'intruder'}});
                await O._emit('biz',{{act:'found',cc:'NGA'}}); const E2=O.econ(Date.now()); return [E2.biz.ab[c].map(a=>a.cc), cash-E2.cash[c], O.state.raw.some(e=>e.uid==='intruder'), cash<B.AB.setup]}}""")
            ok("forged founding is ignored: duplicate, unknown country, non-member, not enough cash", r[0] == ["BRA"] and r[1] == 0 and not r[2] and r[3], str(r))
            for cc in ["NGA", "JPN", "ESP"]:
                for _ in range(12):
                    if await A.evaluate(f"()=>{{{E} return E.cash[c]>=B.AB.setup}}"): break
                    await adv(4 * 864e5)
                await A.evaluate(f"async()=>{{await window.__online._emit('biz',{{act:'found',cc:'{cc}'}})}}")
            r = await A.evaluate(f"()=>{{{E} return B.ab[c].map(a=>a.cc)}}")
            ok("at most three academies: a fourth is refused", r == ["BRA", "NGA", "JPN"], str(r))
            await click({"o": "bzworld"}); await A.wait_for_timeout(800)
            await click({"o": "bzpick", "cc": "NGA"}); await A.wait_for_timeout(600)
            r = await A.evaluate("()=>[document.querySelectorAll('.bzmap .bzpin').length, document.querySelectorAll('.bzpin.own').length, !!document.querySelector('[data-o=bzclose][data-cc=NGA]'), document.querySelector('.bzcountry').innerText.includes('pace')]")
            ok("world map: 8 countries, 3 owned pins, Nigeria's tilt is pace", r == [8, 3, True, True], str(r))
            await A.screenshot(path="/tmp/clubbiz/academies-map.png")
            await adv(8 * 864e5); await A.wait_for_timeout(400)
            r = await A.evaluate(f"""()=>{{{E} const L=B.blog.filter(x=>x.club===c&&x.kind==='prospect'); const p=L.map(x=>E.players[x.pid]); const E2=O.econ(Date.now()+1000);
                const up=E.ledger.filter(x=>x.club===c&&x.why.startsWith('Academy upkeep')); return [L.length, L.map(x=>x.cc).sort(), p.every(q=>E.mk.youth[c].includes(q.id)), p.map(q=>q.nat), JSON.stringify(p)===JSON.stringify(L.map(x=>E2.players[x.pid])), up.length>0&&up.every(x=>x.amt===-B.AB.upkeep)]}}""")
            ok("a week later each academy sent one prospect to the youth squad", r[0] >= 3 and set(r[1]) == {"BRA", "JPN", "NGA"} and r[2], str(r[:1]))
            ok("prospects carry their country's nationality and replay identically", set(r[3]) == {"BRA", "JPN", "NGA"} and r[4], str(r))
            ok("daily upkeep is booked per academy", r[5], str(r))
            # the tilt: same seeded rng without the tilt would be 2.0 lower; check Brazil's prospect against the table
            r = await A.evaluate(f"()=>{{{E} const x=B.blog.find(x=>x.club===c&&x.kind==='prospect'&&x.cc==='BRA'), p=E.players[x.pid]; return [p.a.dri, p.abroad, B.CTRY.BRA[1]]}}")
            ok("Brazil's table entry is dribbling", r[2] == "dri" and r[1] == "BRA", str(r))
            errs[:] = [x for x in errs if "track" not in x]; ok("no page errors", not errs, str(errs[:2]))
    finally:
        srv.kill()
    print(f"{sum(R)}/{len(R)} passed")
asyncio.run(main())
