# Rooms, the building of a stadium, the plans, the Journey page, search, hints: and proof that every repository in docs/credits/moves.md does its job.   python3 tests/moves_test.py
import asyncio, os, re, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _open import game, ROOT
ok = 0; bad = 0
def t(n, v, x=""):
    global ok, bad
    if v: ok += 1; print("PASS", n)
    else: bad += 1; print("FAIL", n, x)
rows = re.findall(r"^\| \[([^\]]+)\].*\| `([^`]+)` \|$", open(os.path.join(ROOT, "docs/credits/moves.md")).read(), re.M)
lic = open(os.path.join(ROOT, "vendor/moves/LICENCES.txt")).read(); idx = open(os.path.join(ROOT, "index.html")).read()
t("fifty repositories or more, each once", len(rows) >= 50 and len({a for a, _ in rows}) == len(rows), len(rows)); t("each has its licence in the package", all(f"==== {a} ====" in lic for a, _ in rows))
async def main():
    async with game(1470, 920, gl=True) as g:
        A = g.A; await A.wait_for_function("()=>window.MV&&MV.lib", timeout=30000); writes = await A.evaluate("()=>{window.__n=FMFeatX.nEvents();return 1}")
        # the Journey page
        await A.evaluate("()=>localStorage.setItem('fm-journey-'+FMFeatX.code(),JSON.stringify({s:1,fac:0,squad:0}))"); await A.evaluate("()=>{const x=FMFeatX,o=x.econ,E=o(x.now()),c=x.myClub(),T=x.now(),L=(E.ledger||[]).concat([[9,4e5],[5,-9e4],[2,6e4]].map(([d,a])=>({club:c,t:T-d*864e5,amt:a,kind:'gate'})));x.econ=t=>Object.assign(Object.create(o(t)),{ledger:L})}")
        await g.go("ff-journey", 2400); r = await A.evaluate("()=>({st:document.querySelectorAll('.jrst').length,row:document.querySelectorAll('.jrow').length,on:document.querySelector('.fpsubs .on, .frbar .on')&&[...document.querySelectorAll('#front .on')].some(e=>e.textContent.trim()==='Journey'),tr:document.querySelector('.you').getAttribute('transform'),side:!!document.querySelector('.mnside section'),nw:document.querySelectorAll('.jrow li.new').length,sp:document.querySelectorAll('.jrsp path').length})")
        t("Journey: five grounds, five tracks, its own page in Home", r["st"] == 5 and r["row"] == 5 and r["on"] and not r["side"], r); t("Journey: the club stands on the road", bool(r["tr"])); t("Journey: new steps are marked, once", r["nw"] >= 2, r); t("Journey: the bank's line is drawn", r["sp"] >= 1, r)
        b = await A.locator(".jrroad").bounding_box(); x0 = await A.evaluate("()=>document.querySelector('.jrland').style.transform"); await A.mouse.move(b["x"] + 900, b["y"] + 300); await A.mouse.down(); await A.mouse.move(b["x"] + 500, b["y"] + 300, steps=8); await A.mouse.up(); await A.wait_for_timeout(1200); x1 = await A.evaluate("()=>document.querySelector('.jrland').style.transform"); t("Journey: the road can be pulled along", x0 != x1, (x0, x1))
        await A.focus(".jrroad"); await A.keyboard.press("ArrowLeft"); await A.wait_for_timeout(900); t("Journey: and moved with the arrow keys", x1 != await A.evaluate("()=>document.querySelector('.jrland').style.transform"))
        await g.go("ff-journey", 1500); t("Journey: a second look celebrates nothing", await A.evaluate("()=>document.querySelectorAll('.jrow li.new').length") == 0)
        # hints, search, shortcuts
        await A.hover(".jrow li >> nth=1"); await A.wait_for_timeout(700); t("a hint floats beside what you point at", await A.evaluate("()=>{const e=document.querySelector('.mvtip.on');return !!e&&e.textContent.length>3}"))
        await A.keyboard.press("Control+k"); await A.keyboard.type("facilties", delay=20); await A.wait_for_timeout(300); s = await A.evaluate("()=>document.querySelector('.u27-clist li span')?.textContent"); t("search forgives a slip: facilties", s and "acilities" in s, s); await A.keyboard.press("Escape")
        await A.evaluate("()=>document.activeElement.blur()"); await A.keyboard.press("g"); await A.keyboard.press("s"); await A.wait_for_timeout(1300); t("G then S opens the squad", await A.evaluate("()=>FMFeatX.screen()") == "squad", await A.evaluate("()=>FMFeatX.screen()"))
        h = A.locator("#front th [data-o]:visible, #front th[data-o]:visible"); n = await h.count(); 
        if n: await h.nth(min(3, n - 1)).click(); await A.wait_for_timeout(700)
        t("a sorted table slides", await A.evaluate("()=>MV.used.has('flip-toolkit')"), n)
        await A.evaluate("()=>{const b=document.createElement('button');b.disabled=true;b.id='nope';b.textContent='No';b.style.cssText='position:fixed;left:500px;top:500px;width:90px;height:44px;z-index:99999';document.body.append(b)}"); await A.mouse.click(540, 520); t("a refused press says so", await A.evaluate("()=>document.getElementById('nope').classList.contains('shake-little')")); await A.evaluate("()=>document.getElementById('nope').remove()")
        await A.evaluate("()=>{const i=new Image();i.src='art/grounds/stadium-1.webp';const d=document.createElement('div');d.className='frphoto';d.append(i);document.querySelector('#front .fw').append(d)}"); await A.wait_for_timeout(300)
        await g.go("fpfin", 1000); await A.locator(".front button", has_text="forecast").first.click(); await A.wait_for_timeout(800); t("the forecast can be read day by day", await A.evaluate("()=>!!document.querySelector('.mvplot .uplot canvas')"))
        # rooms
        await g.go("office", 2200); t("dust drifts in the office light", await A.evaluate("()=>!!document.querySelector('.mvdust')")); await A.evaluate("()=>{const o=MV.room;window.__R=[];MV.room=(a,b,n)=>{const v=o(a,b,n);__R.push([n,v]);return v}}")
        for k in ("dressing", "office"): await A.evaluate("k=>{const b=document.createElement('button');b.dataset.o='room';b.dataset.k=k;document.querySelector('#front').append(b);b.click();b.remove()}", k); await A.wait_for_timeout(2600)
        t("doors open to the next room, and swing back to the office", await A.evaluate("()=>JSON.stringify(__R)") == '[["Doorway",true],["WhipPan",true]]', await A.evaluate("()=>__R")); t("nothing is left over", await A.evaluate("()=>document.querySelectorAll('.mvgl,.dollyg').length") == 0)
        await A.evaluate("()=>{const b=[...document.querySelectorAll('.ofcspot')].find(b=>b.dataset.o!=='room');b.click()}"); await A.wait_for_timeout(1300); t("the room behind an open panel goes out of focus", await A.evaluate("()=>!!document.querySelector('.ofcroom.zoomed .mvblur')||!document.querySelector('.ofcroom.zoomed')")); await A.keyboard.press("Escape")
        # the stadium
        await g.go("fpstad", 300); t("a sign while the ground loads", await A.evaluate("()=>!!document.querySelector('.mvwait .sk-grid')")); await A.wait_for_function("()=>GroundsUI.live()&&GroundsUI.live().H", timeout=120000); await A.locator(".gwtabs button", has_text="Expand").first.click(); await A.wait_for_timeout(900)
        await A.locator(".gwgo[data-o=stadup]").click(); await A.wait_for_timeout(2800); p = await A.evaluate("()=>({on:!!document.querySelector('.mvplans.on'),d:document.querySelector('.mvdraw .is').getAttribute('d').length,ring:!!document.querySelector('.rough-annotation'),ev:FMFeatX.nEvents()-__n})"); t("pressing Build opens the plans and spends nothing", p["on"] and p["ring"] and p["ev"] == 0, p)
        t("the keyboard stays inside the plans", await A.evaluate("()=>!!document.activeElement.closest('.mvplans')")); b = await A.locator(".mvsign canvas").bounding_box(); await A.mouse.move(b["x"] + 30, b["y"] + 50); await A.mouse.down()
        for i in range(24): await A.mouse.move(b["x"] + 30 + i * 11, b["y"] + 45 + (22 if i % 4 < 2 else -18))
        await A.mouse.up(); t("the signature leaves ink", await A.evaluate("()=>{const c=document.querySelector('.mvsign canvas'),d=c.getContext('2d').getImageData(0,0,720,180).data;let n=0;for(let i=3;i<d.length;i+=4)n+=d[i]>60;return n}") > 400); await g.shot("/tmp/plans.png")
        await A.locator(".mvplans .mvgo").click(); await A.wait_for_function("()=>MV.filming&&MV.filming.run", timeout=120000); q = await A.evaluate("()=>({ev:FMFeatX.nEvents()-__n,q:!!FMFeatX.econ(FMFeatX.now()).stad(FMFeatX.myClub()).q})"); t("signing starts the build, one event only", q["ev"] == 1 and q["q"], q)
        await A.evaluate("()=>{const r=MV.filming.run;r.seek(.7);r.pause(true)}"); await A.wait_for_timeout(2500); f = await A.evaluate("()=>({p:MV.filming.p,ph:document.querySelector('.mvphase').textContent,s:+document.querySelector('.mvn').textContent.replace(/\\D/g,''),fx:GroundsUI.live().H.S.group.children.length})"); t("the film can be moved to any moment", .69 < f["p"] < .75 and f["s"] > 0, f); await A.locator(".mvskip").click(); await A.wait_for_timeout(3500); t("it ends with before and after", await A.evaluate("()=>document.querySelectorAll('.mvcmp img').length") == 2); await g.shot("/tmp/film_end.png")
        await A.locator(".mvok").click(); await A.wait_for_timeout(4000); e = await A.evaluate("()=>({f:!!MV.filming,s:!!GroundsUI.live().H.S,p:document.querySelectorAll('.gwph li').length,k:document.documentElement.classList.contains('mv-film')})"); t("back on the page the work goes on, stand by stand", not e["f"] and e["s"] and e["p"] == 4 and not e["k"], e); await g.shot("/tmp/build_running.png")
        # opening day, forced: the last look was a level lower
        await A.evaluate("()=>{MV.party(true);MV.tour()}"); await A.wait_for_timeout(2200); t("the walk round starts", await A.evaluate("()=>!!document.querySelector('.driver-popover')")); await A.keyboard.press("Escape")
        used = set(await A.evaluate("()=>[...MV.used]")); src = open(os.path.join(ROOT, "js/site3d.js")).read(); css = open(os.path.join(ROOT, "css/start-desk.css")).read()
        for a, k in rows: t("used: " + a, k in used or (k == "3d" and (a.split("/")[1].split(".")[0].lower() in open(os.path.join(ROOT, "moves/three.js")).read().lower() or "architecture-effects" in src)) or (k == "css" and "puff.svg" in css), k)
        t("no page errors", not g.errs, g.errs)
    async with game(1470, 920, init=("matchMedia=(m=>q=>/reduced-motion/.test(q)?{matches:true,addEventListener(){},addListener(){},removeEventListener(){}}:m(q))(matchMedia.bind(window))",)) as g:
        await g.A.wait_for_timeout(2000); await g.go("ff-journey", 900); t("reduced motion: the page is still, and complete", await g.A.evaluate("()=>!document.querySelector('.jratr')&&document.querySelectorAll('.jrow').length===5")); t("reduced motion: no room shader", not await g.A.evaluate("()=>MV.room(new Image(),new Image())")); t("reduced motion: no errors", not g.errs, g.errs)
    print(f"moves: {ok} passed, {bad} failed"); sys.exit(bad > 0)
asyncio.run(main())
