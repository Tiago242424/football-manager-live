# Mods: the Liga Portugal pack (mods/liga-portugal), generated faces, player cards, league-wide mod setting, bad data, switching off.
# Usage: python3 tests/mods_test.py [port]
import asyncio, subprocess, time, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,12,13,0); window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();"
from playwright.async_api import async_playwright
import _settle
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
PK = os.path.join(ROOT, "mods", "liga-portugal")

def data_checks():
    man = json.load(open(os.path.join(PK, "manifest.json"))); clubs = json.load(open(os.path.join(PK, "clubs.json"))); pl = json.load(open(os.path.join(PK, "players.json")))
    ok("manifest names the format, id and version", man["format"] == "fml-mod" and man["id"] == "liga-portugal" and man["version"])
    per = {c["s"]: [p for p in pl if p["club"] == c["s"]] for c in clubs}
    ok("18 clubs, every club has 18+ players and a legend", len(clubs) == 18 and all(len(v) >= 18 for v in per.values()) and all(c.get("legend") for c in clubs), str({k: len(v) for k, v in per.items()}))
    rs = [p["r"] for p in pl] + [c["legend"]["r"] for c in clubs] + [v for p in pl for v in p["a"].values()]
    ok("ratings and attributes are within 1-100", all(1 <= r <= 100 for r in rs), f"{min(rs)}..{max(rs)}")
    ok("no image or photo fields in the pack", not any(k in json.dumps(pl + clubs).lower() for k in [".jpg", ".png", "img", "photo"]))
    ok("every player has a generated face spec", all(set(p["face"]) >= {"sk", "hs", "hc", "bd"} for p in pl))
    return man, clubs, pl

async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "8975"
    man, clubs, pl = data_checks()
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    url = f"http://localhost:{port}/index.html"
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); errs = []
            async def ctxpage():
                ctx = await b.new_context(viewport={"width": 1280, "height": 900}, accept_downloads=True)
                for s in (MOCK, PIN, SHIFT): await ctx.add_init_script(s)
                pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.set_default_timeout(120000); return pg
            A = await ctxpage()
            # ---- public world, local mod ----
            await A.goto(url); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            sig = "()=>{const O=window.__online,E=O.econ(Date.now()); return JSON.stringify([E.cash, E.squads])}"
            names = "()=>Object.values(window.__online._world().players).filter(p=>p.id<500000).slice(0,40).map(p=>p.name)"
            before = await A.evaluate(sig); n0 = await A.evaluate(names)
            await A.goto(url); await A.click("[data-o=open] >> visible=true")
            await A.click("[data-o=packon][data-id=liga-portugal]"); await A.wait_for_timeout(1500)
            ok("pack installs from Settings > Mods", await A.evaluate("()=>!!FMMod.pack() && FMMod.pack().id==='liga-portugal'"))
            await A.screenshot(path="/tmp/mods_home.png")
            await A.click("[data-o=resume] >> visible=true"); await A.wait_for_timeout(2500)
            W = await A.evaluate("()=>{const W=window.__online._world(); return W.clubs.slice(0,20).map((c,i)=>({n:c.name,custom:!!c.custom,real:Object.values(W.players).filter(p=>p.id<500000&&p.club===i&&p.real).length}))}")
            mc = [w for w in W[:18] if not w["custom"]]
            ok("mod clubs carry real names", all(w["n"] in {c["n"] for c in clubs} for w in mc), str([w["n"] for w in mc][:6]))
            ok("every mod club fields 18+ real players", all(w["real"] >= 18 for w in mc), str([w["real"] for w in mc]))
            ok("economy is identical with the mod", before == await A.evaluate(sig))
            leg = await A.evaluate("()=>{const E=window.__online.econ(Date.now()),W=window.__online._world(); return Object.keys(E.players).map(Number).filter(i=>i>=950000&&i<950018).map(i=>[i-950000,E.players[i].name,!!(E.players[i].real&&E.players[i].real.legend)])}")
            want = {i: c["legend"]["n"] for i, c in enumerate(clubs)}
            ok("reborn legends take their club's real legend", leg and all(n == want[i] and lg for i, n, lg in leg if not W[i]["custom"]), str(leg[:3]))
            # ---- cards ----
            await A.evaluate("()=>FMSoc.debug.sqview('cards')"); await A.wait_for_timeout(800)
            nc = await A.locator(".mcgrid .mcard").count()
            ok("squad grid shows a card per player", nc >= 18, str(nc))
            await A.screenshot(path="/tmp/mods_cards.png")
            # card of a mod club player
            await A.evaluate("()=>{const W=window.__online._world(); const id=Object.values(W.players).find(p=>p.club===1&&p.real).id; document.querySelector('#front').insertAdjacentHTML('afterbegin','<button id=tp data-o=player data-pid='+id+'>p</button>')}")
            await A.click("#tp"); await A.wait_for_timeout(1200)
            ok("profile shows the new card with a face, crest and flag", await A.evaluate("()=>{const s=document.querySelector('.ph-card .mcard-svg'); return !!s && s.querySelectorAll('svg').length>=2 && !!s.querySelector('.fflag, [viewBox=\"0 0 30 20\"]')}"))
            await A.screenshot(path="/tmp/mods_profile.png")
            async with A.expect_download() as dl: await A.click("[data-o=cardpng]")
            d = await dl.value; path = "/tmp/mods_card.png"; await d.save_as(path)
            ok("card exports as PNG", open(path, "rb").read(8) == b"\x89PNG\r\n\x1a\n" and os.path.getsize(path) > 5000, str(os.path.getsize(path)))
            r = await A.evaluate("()=>{const t=['gold','silver','bronze','legend'].map(k=>FMArt.cardHTML({uid:'t'+k,name:'Test Player',pos:'ST',r:k==='gold'?80:k==='silver'?70:60,legend:k==='legend',stats:[['PAC',80],['SHO',70],['PAS',60],['DRI',75],['DEF',30],['PHY',66]],face:FMArt.face(null,null,100,'t'+k),nat:'PT',club:'X'})); document.body.insertAdjacentHTML('beforeend','<div id=tiers style=\"position:fixed;left:0;top:0;display:flex;gap:10px;padding:10px;background:#111;z-index:99999\">'+t.join('')+'</div>'); return ['gold','silver','bronze','legend'].map(k=>document.querySelectorAll('#tiers .mcard.'+(k==='legend'?'icon':k)).length)}")
            ok("gold, silver, bronze and legend tiers render", r == [1, 1, 1, 1], str(r))
            await A.locator("#tiers").screenshot(path="/tmp/mods_tiers.png"); await A.evaluate("()=>document.getElementById('tiers').remove()")
            r = await A.evaluate("()=>{const out=[]; for(let i=0;i<12;i++) out.push(FMArt.face({sk:i%10,hs:i,hc:i%8,bd:i%6,ey:i%4},{a:'#c8102e',b:'#fff'},90,'fz'+i)); document.body.insertAdjacentHTML('beforeend','<div id=faces style=\"position:fixed;left:0;top:0;display:flex;flex-wrap:wrap;width:560px;gap:4px;background:#222;z-index:99999\">'+out.join('')+'</div>'); return document.querySelectorAll('#faces svg').length}")
            await A.locator("#faces").screenshot(path="/tmp/mods_faces.png"); await A.evaluate("()=>document.getElementById('faces').remove()")
            ok("12 hair styles draw as generated faces (no images)", r == 12 and await A.evaluate("()=>document.querySelectorAll('img.rface').length") == 0)
            # ---- round 2 polish: bundled card font, ISO3 flags, live light, pop-out cut-out ----
            r = await A.evaluate("async()=>{await Promise.all([document.fonts.load(\"800 20px 'Barlow Condensed'\"),document.fonts.load(\"600 20px 'Barlow Condensed'\")]); const loc=[...document.fonts].filter(f=>/Barlow Condensed/.test(f.family)&&f.status==='loaded').length; const css=await FMArt.fontStyle(); const s=document.querySelector('.ph-card .mcard-svg'); return [loc, css.length, (css.match(/@font-face/g)||[]).length, /Barlow Condensed/.test(s.getAttribute('font-family')), (await (await fetch('fonts/barlow-condensed-latin-800.woff2')).arrayBuffer()).byteLength]}")
            ok("cards use the bundled Barlow Condensed (two Latin WOFF2 files, embedded in the PNG export)", r[0] >= 2 and r[1] > 40000 and r[2] == 2 and r[3] and 8000 < r[4] < 60000, str(r))
            r = await A.evaluate("async()=>{const el=document.querySelector('.ph-card .mcard-svg'); const px=async b=>{const im=await createImageBitmap(b),c=document.createElement('canvas');c.width=im.width;c.height=im.height;const g=c.getContext('2d');g.drawImage(im,0,0);return g.getImageData(0,0,c.width,c.height).data}; const a=await px(await FMArt.pngBlob(el,360)); const s=el.cloneNode(true); s.setAttribute('font-family','serif'); const b=await px(await FMArt.pngBlob(s,360)); let d=0; for(let i=0;i<a.length;i+=4) if(Math.abs(a[i]-b[i])>40) d++; return [a.length, d, a[3], a[(360*255+180)*4+3]]}")
            ok("the exported PNG is drawn with that font (differs from a serif render) on a transparent ground", r[0] == 360 * 510 * 4 and r[1] > 300 and r[2] == 0 and r[3] == 255, str(r))
            r = await A.evaluate("()=>{const K=FMArt.FLAGS, bad=K.filter(k=>{const s=FMArt.flag(k,30); return /<image|href|<text/.test(s)||!s.includes('data-flag=\"'+k+'\"')}); const same=(a,b)=>FMArt.flag(a,30)===FMArt.flag(b,30); return [K.length, bad, ['POR','BRA','ESP','FRA','GER','NED','ARG','ENG','CPV','ANG','MOZ','GNB','USA','JPN','KOR','MAR','SEN','NGA','CRO','SUI'].every(k=>K.includes(k)), same('POR','PT')&&same('POR','PRT')&&same('GER','DEU')&&same('NED','NL')&&same('SUI','CHE')&&same('BRA','br'), FMArt.flagCode('PRT'), /<text/.test(FMArt.flag('ZZZ',30)), new Set(K.map(k=>FMArt.flag(k,30))).size]}")
            ok("120+ nations by three-letter code (FIFA and ISO, old two-letter codes still work), each its own vector drawing", r[0] >= 120 and not r[1] and r[2] and r[3] and r[4] == "POR" and r[5] and r[6] == r[0], str(r))
            r = await A.evaluate("()=>{const d=k=>FMArt.cardHTML({uid:'n'+k,name:'Rui Costa',pos:'CM',r:80,stats:[['PAC',80],['SHO',70],['PAS',60],['DRI',75],['DEF',30],['PHY',66]],face:FMArt.face(null,null,100,'n'+k),nat:k,club:'X'}); const k=FMMod.checkPack({format:'fml-mod',id:'ok3'},[{n:'A',s:'AAA',legend:{n:'Leg',g:'ATT',r:80}}],Array.from({length:18},(_, i)=>({id:'Q'+i,club:'AAA',n:'P'+i,g:'MID',r:50+i,nat:i?'BRA':'POR'})),null); return [/data-flag=\"POR\"/.test(d('POR')), /data-flag=\"BRA\"/.test(d('BRA')), k.players[0].nat, k.players[1].nat]}")
            ok("a card and a pack take POR / BRA as they are", r == [True, True, "POR", "BRA"], str(r))
            r = await A.evaluate("()=>{const T=[['gold',80,0,''],['icon',88,1,''],['hero',70,0,'hero'],['inform',78,0,'inform']]; document.body.insertAdjacentHTML('beforeend','<div id=fx style=\"position:fixed;left:0;top:0;display:flex;gap:30px;padding:40px;background:#0d1117;z-index:99999\">'+T.map(([k,r,l,s])=>FMArt.cardHTML({uid:'fx'+k,name:'Rui Costa',pos:'ST',r,legend:!!l,special:s,stats:[['PAC',80],['SHO',70],['PAS',60],['DRI',75],['DEF',30],['PHY',66]],face:FMArt.face(null,null,100,'fx'+k),nat:'POR',club:'X'},{big:true})).join('')+'</div>'); return [...document.querySelectorAll('#fx .mcard')].map(c=>{const fx=c.querySelector('.mfx'),cs=getComputedStyle(fx),f=getComputedStyle(c.querySelector('.mfoil')); return [(cs.maskImage||cs.webkitMaskImage||'').startsWith('url('), cs.overflow, f.opacity, getComputedStyle(c).overflow]})}")
            ok("foil and glare are cut to the card outline and rest at zero: no square behind icon, hero or in-form cards", all(x[0] and x[1] == "hidden" and x[2] == "0" for x in r), str(r))
            await A.locator("#fx").screenshot(path="/tmp/mods_cards_rest.png")
            r = await A.evaluate("()=>{const out=[]; for(const c of document.querySelectorAll('#fx .mcard')){const s=c.querySelector('.mcard-svg'), sb=s.getBoundingClientRect(), k=sb.height/340; let top=1e9; for(const p of s.querySelectorAll('.mc-cut .fface path, .mc-cut .fface ellipse')){const b=p.getBoundingClientRect(); if(b.height) top=Math.min(top,b.top)} out.push(Math.round((top-sb.top)/k))} return out}")
            ok("the cut-out breaks out above the frame (frame top is at 32 of 340)", all(0 <= y < 30 for y in r), str(r))
            bb = await A.locator("#fx .mcard").nth(2).bounding_box()
            await A.mouse.move(bb["x"] + bb["width"] * .8, bb["y"] + bb["height"] * .22); await A.wait_for_timeout(600)
            r1 = await A.evaluate("async()=>{await new Promise(r=>{let n=0;const f=()=>++n>50?r():requestAnimationFrame(f);f()});const c=document.querySelectorAll('#fx .mcard')[2],g=k=>c.style.getPropertyValue(k); return [c.classList.contains('mlit'),g('--rx'),g('--ry'),g('--hx'),g('--gx'),g('--px'),getComputedStyle(c.querySelector('.mc3d')).transform.startsWith('matrix3d'),+getComputedStyle(c.querySelector('.mfoil')).opacity>0,+getComputedStyle(c.querySelector('.mglare')).opacity>0,getComputedStyle(c.querySelector('.mfoil')).transform!=='none']}")
            await A.locator("#fx").screenshot(path="/tmp/mods_cards_hover.png")
            await A.mouse.move(bb["x"] + bb["width"] * .15, bb["y"] + bb["height"] * .85); await A.wait_for_timeout(300)
            r2 = await A.evaluate("()=>{const c=document.querySelectorAll('#fx .mcard')[2]; return [c.style.getPropertyValue('--rx'),c.style.getPropertyValue('--ry')]}")
            await A.mouse.move(5, 700); await A.wait_for_timeout(700)
            r3 = await A.evaluate("async()=>{await new Promise(r=>{let n=0;const f=()=>++n>50?r():requestAnimationFrame(f);f()});const c=document.querySelectorAll('#fx .mcard')[2]; const tr=[...document.styleSheets].flatMap(s=>{try{return [...s.cssRules]}catch(e){return []}}).filter(x=>x.selectorText&&/\\.mcard|\\.mc3d|\\.mfoil|\\.mglare|\\.mc-cut/.test(x.selectorText)&&x.style.transition).map(x=>x.style.transition).join(' '); return [c.classList.contains('mlit'), c.style.getPropertyValue('--rx'), getComputedStyle(c.querySelector('.mfoil')).opacity, /(^|[ ,])(?!transform|opacity)[a-z-]+ [\\d.]+m?s/.test(tr.replace(/cubic-bezier\\([^)]*\\)/g,'cb').replace(/(ease-out|linear|cb)/g,'')), tr.length]}")
            ok("the card tilts toward the pointer, foil and glare follow it, and it settles when the pointer leaves", r1[0] and r1[1] and r1[1] != r2[0] and r1[2] != r2[1] and r1[3] and r1[4] and r1[5] and all(r1[6:]) and r3[0] is False and r3[1] == "" and r3[2] == "0", f"{r1} / {r2} / {r3}")
            ok("card motion animates transform and opacity only", r3[3] is False and r3[4] > 50, str(r3))
            await A.evaluate("()=>document.getElementById('fx').remove()")
            # ---- bad data ----
            r = await A.evaluate("""()=>[FMMod.checkPack({format:'fml-mod',id:'x'},[{n:'A',s:'AAA'}],[{club:'AAA',n:'Bob',g:'GK',r:500}],null),
              FMMod.checkPack({format:'nope'},[],[],null), FMMod.installPack({manifest:{format:'fml-mod',id:'bad'},clubs:'x',players:null}), typeof FMMod.checkPack({format:'fml-mod',id:'ok'},[{n:'A',s:'AAA',legend:{n:'Leg',g:'ATT',r:80}}],Array.from({length:18},(_, i)=>({id:'Q'+i,club:'AAA',n:'P'+i,g:'MID',r:50+i})).concat([{club:'AAA',n:'<b>x',g:'ZZ',r:'?'}]),{players:{Q1:{r:99,n:'Edited'}}})]""")
            ok("bad packs are refused with a message", all(isinstance(x, str) and x for x in r[:3]) and r[3] == "object", str(r))
            ovr = await A.evaluate("()=>{const k=FMMod.checkPack({format:'fml-mod',id:'ok'},[{n:'A',s:'AAA',legend:{n:'Leg',g:'ATT',r:80}}],Array.from({length:18},(_, i)=>({id:'Q'+i,club:'AAA',n:'P'+i,g:'MID',r:50+i})),{players:{Q1:{r:99,n:'Edited'}}}); return k.players.find(p=>p.id==='Q1')}")
            ok("the overrides file edits a player by hand", ovr["r"] == 99 and ovr["n"] == "Edited")
            r = await A.evaluate("()=>{localStorage.setItem('fml-modpack','{\"format\":\"fml-mod\",\"clubs\":[{\"n\":\"X\"}],\"players\":7}'); return 1}")
            await A.goto(url); await A.click("[data-o=open] >> visible=true"); await A.click("[data-o=resume] >> visible=true"); await A.wait_for_timeout(2500)
            ok("a corrupted stored pack does not break the game", await A.evaluate("()=>window.__online._world().clubs.length") > 0 and before == await A.evaluate(sig))
            # ---- switch off ----
            await A.evaluate("()=>FMMod.removePack()"); await A.goto(url); await A.click("[data-o=open] >> visible=true")
            await A.click("[data-o=packon][data-id=liga-portugal]"); await A.wait_for_timeout(1200); await A.click("[data-o=packoff]"); await A.wait_for_timeout(500)
            await A.click("[data-o=resume] >> visible=true"); await A.wait_for_timeout(2500)
            ok("switching off restores the game's names cleanly", n0 == await A.evaluate(names) and not await A.evaluate("()=>Object.values(window.__online._world().players).some(p=>p.real)"))
            # ---- private league: the commissioner's choice reaches every manager ----
            B = await ctxpage(); C = await B.context.new_page(); C.on("pageerror", lambda e: errs.append(str(e))); C.set_default_timeout(120000)
            await B.goto(url); await B.click("[data-o=open] >> visible=true"); await B.fill("#oname", "Tiago"); await B.evaluate("()=>{const t=document.createElement('button'); t.dataset.o='create'; document.getElementById('front').prepend(t); t.click()}"); await B.wait_for_timeout(1500)
            code = await B.evaluate("()=>window.__online.code")
            await B.click("[data-o=leaguemod][data-id=liga-portugal]"); await B.wait_for_timeout(2000)
            await B.screenshot(path="/tmp/mods_lobby.png")
            nB = await B.evaluate("()=>window.__online._world().clubs.slice(0,8).map(c=>c.name)")
            ok("commissioner turns the mod on for the league", nB[0] == clubs[0]["n"], str(nB[:3]))
            await B.evaluate("()=>localStorage.removeItem('fml-modpack')")   # same mock server (one context), but this manager has no pack yet
            await C.goto(url); await C.click("[data-o=open] >> visible=true"); await C.fill("#oname", "Rui"); await C.evaluate("c=>{const f=document.getElementById('front'); const i=document.createElement('input'); i.id='ocode'; i.value=c; const t=document.createElement('button'); t.dataset.o='join'; f.prepend(t); f.prepend(i); t.click()}", code); await C.wait_for_timeout(3000)
            await C.evaluate("()=>window.__online._world()"); await C.wait_for_timeout(1500)
            nC = await C.evaluate("()=>window.__online._world().clubs.slice(0,8).map(c=>c.name)")
            ok("another manager loads the same mod automatically", nC == nB, str(nC[:3]))
            await B.click("[data-o=leaguemod][data-id='']"); await B.wait_for_timeout(1500)
            ok("commissioner switches it off for everyone", await B.evaluate("()=>window.__online._world().clubs[0].name") != clubs[0]["n"])
            ok("no page errors", not [e for e in errs if "track is not a function" not in e], "; ".join(errs[:3]))
            await b.close()
    finally: srv.kill()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
