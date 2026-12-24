# Ugandali's mod: the only source of real players. A synthetic folder with the mod's shape (tests/ugandali_synth.py, made-up names) is picked on the
# mod shelf (js/mods.js); checks the import in the worker, the credits, the league that is chosen, faces on cards, our own mods over it, switching off, forgetting, and that no other real-player entry point is left.
import asyncio, subprocess, time, sys, os, tempfile, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
sys.path.insert(0, HERE); from ugandali_synth import make, CREDITS
from playwright.async_api import async_playwright
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "9751"
    tmp = tempfile.mkdtemp(); folder, S = make(tmp)
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        # ---- no other real-player source in the code or the repo ----
        src = open(os.path.join(ROOT, "index.html"), encoding="utf8").read()
        for bad in ['id="oimp"', 'id="ofz"', 'id="ofd"', 'id="omod"', 'data-o="packon"', 'data-o="impmod"', "Build a world from this file", "BUNDLED", 'id="ougd"', "FMModSets", '"Real names: ', "Install mod file"]:
            ok("no entry point: " + bad, bad not in src)
        ok("LEGENDS and RETIRED carry no real names", not re.search(r"Cavani|Maldini|Zidane|Buffon|Ronaldinho|Drogba|Pirlo|Casillas|Kahn|Henry\"", src))
        packs = [d for d in os.listdir(os.path.join(ROOT, "mods")) if os.path.isdir(os.path.join(ROOT, "mods", d))]
        ok("no real-name packs in mods/", packs == [], str(packs))
        ok("real-name build tools removed", not any(os.path.exists(os.path.join(ROOT, "tools", f)) for f in ["build_realmod.py", "build_mod_pack.py"]))
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1470, "height": 950}); errs = []
            await ctx.add_init_script("localStorage.setItem('fml-mods-all','1')"); await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(120000); url = f"http://localhost:{port}/index.html"
            await A.goto(url); await A.wait_for_function("()=>window.FMods"); await A.evaluate("()=>localStorage.setItem('fml-modpack',JSON.stringify({format:'fml-mod',id:'liga-portugal',clubs:[],players:[]}))"); await A.reload(); await A.wait_for_function("()=>window.FMods")
            ok("a stored non-Ugandali pack is not used", await A.evaluate("()=>FMMod.pack()===null && FMMod.fetchPack('liga-portugal').then(m=>m==='Unknown mod.')"))
            await A.click(".mddoor"); await A.wait_for_selector(".mdinfo.ugmod"); ok("the shelf shows Ugandali's mod with his name before it is there", "by Ugandali" in await A.inner_text(".ugmod") and await A.locator(".mdgo").count() == 1)
            ok("old mods are not offered", await A.locator("[data-o=packon], #oimp, #ofz, #omod, [data-o=impmod]").count() == 0)
            # ---- the folder, picked on the shelf; the menus stay alive while it is read ----
            await A.set_input_files("#mddir", folder); await A.wait_for_function("()=>FMUg.info() && !FMods.state.job && FMMod.pack()", timeout=120000); await A.wait_for_timeout(500)
            I = await A.evaluate("()=>{const I=FMUg.info(); return {players:I.players, faces:I.faces, logos:I.logos, lg:I.leagues.map(l=>[l.id,l.name,l.clubs.length,l.players,l.faces])}}")
            lg = {x[0]: x for x in I["lg"]}
            ok("import: three leagues, clubs placed by country and strength", set(lg) == {"nat_eng", "nat_eng_2", "nat_por"} and lg["nat_eng"][2] == 20 and lg["nat_eng_2"][2] == 24 and lg["nat_por"][2] == 18, str(I["lg"]))
            ok("import: every player, with add / move / remove applied", I["players"] == 62 * 22, str(I["players"]))
            ok("import: faces and crests stored", I["faces"] == S["faces"] and I["logos"] == 63, str([I["faces"], I["logos"]]))
            r = await A.evaluate("""async()=>{const id=%r, mv=%r, rm=%r; const R=[...await new Promise(ok=>{const q=indexedDB.open('fml-ugandali');q.onsuccess=()=>{const t=q.result.transaction('rows').objectStore('rows').getAll();t.onsuccess=()=>ok(t.result.flat())}})];
              const a=R.find(x=>x.id==='mod_pl_synth_one'), m=R.find(x=>x.id===mv); return {add:a&&[a.n,a.ovr,a.cid===id], moved:m&&m.cid!==id, removed:!R.some(x=>x.id===rm), fm:!!(a&&a.fm&&a.fm.fin>=1&&a.fm.fin<=20), six:a&&a.six.length, val:R[0].val>0&&R[0].wage>0}}""" % (S["first"], S["moved"], S["removed"]))
            ok("ratings: overall 1-99, card six and Sim.FMA 1-20; values and wages", r["add"] == ["Added Synthplayer", 77, True] and r["moved"] and r["removed"] and r["fm"] and r["six"] == 6 and r["val"], str(r))
            # ---- credits, exactly as the files give them ----
            t = await A.inner_text(".ugmod")
            ok("credits: title, author, version", CREDITS["name"] in t and "by " + CREDITS["author"] in t and "version " + CREDITS["modVersion"] in t, t[:200])
            ok("credits: description verbatim", await A.evaluate("()=>document.querySelector('.ugdesc').textContent") == CREDITS["description"])
            ok("credits line under the data", CREDITS["name"] + " by " + CREDITS["author"] + ", v" + CREDITS["modVersion"] == await A.evaluate("()=>FMUg.creditLine()"))
            lgs = await A.evaluate("()=>[...document.querySelectorAll('#mdlg option')].map(o=>o.textContent)"); ok("every league can be chosen, first divisions first", len(lgs) == 3 and "Synth League Two" in lgs[2] and "20 clubs" in " ".join(lgs), str(lgs))
            ok("one press chose a league by itself: the manager's own country", await A.evaluate("()=>FMMod.pack().id") == ("ugandali-nat-por" if await A.evaluate("()=>Intl.DateTimeFormat().resolvedOptions().timeZone") in ("Europe/Lisbon",) else "ugandali-nat-eng"), await A.evaluate("()=>[FMMod.pack().id,Intl.DateTimeFormat().resolvedOptions().timeZone,navigator.languages]"))
            await A.screenshot(path="/tmp/ugandali_card.png"); await A.select_option("#mdlg", "nat_eng"); await A.wait_for_timeout(1200)
            ok("another league with one choice", await A.evaluate("()=>FMMod.pack().id==='ugandali-nat-eng' && FMMod.pack().first===20 && FMMod.pack().clubs.length>=60 && !!FMMod.pack().clubs[0].u")); await A.keyboard.press("Escape"); await A.wait_for_timeout(300)
            # ---- a club of his own in that world; faces, ratings and crests on the screens ----
            await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500); await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(3000)
            W = await A.evaluate("()=>{const W=window.__online._world(); return W.clubs.slice(0,20).map((c,i)=>({n:c.name,custom:!!c.custom,real:Object.values(W.players).filter(p=>p.club===i&&p.real).length}))}")
            names = {c["name"] for c in S["clubs"].values()}; mc = [w for w in W if not w["custom"]]
            ok("pack clubs take the mod's club names and players", mc and all(w["n"] in names for w in mc) and all(w["real"] >= 10 for w in mc)   # this small made-up mod has 1,364 players for a world of 1,920; the real one fills every place
                , str(mc[:3]))
            pid = await A.evaluate("()=>{const W=window.__online._world(); const p=Object.values(W.players).find(p=>p.real&&FMUg.hasFace(p.real.id)&&p.club<20&&!W.clubs[p.club].custom); return p&&p.id}")
            await A.evaluate("()=>document.querySelectorAll('#rvl,.gp-cm,.gp-cm-ring,#fmlonb,#fmlring').forEach(e=>e.remove())"); await A.evaluate("id=>{const b=document.createElement('button');b.id='tp';b.dataset.o='player';b.dataset.tab='stats';b.dataset.pid=id;b.hidden=true;document.querySelector('#front').prepend(b);b.click()}", pid); await A.wait_for_timeout(2000)
            ok("player card shows the mod's face", await A.evaluate("()=>!!document.querySelector('.mcard-svg image[href^=\"data:image\"], .mcard image[href^=\"data:image\"]')"))
            ok("player card shows the strength he plays with", await A.evaluate("id=>{const p=window.__online._world().players[id]; return document.querySelector('.mcard').textContent.includes(String(fmOVR(p)))}", pid))
            ok("credits line beside the card", CREDITS["name"] in await A.evaluate("()=>[...document.querySelectorAll('.ugline')].map(e=>e.textContent).join()"))
            ok("club badges stay the game's own", await A.evaluate("()=>document.querySelectorAll('img.ugcrest').length") == 0); await A.screenshot(path="/tmp/ugandali_player.png")
            # ---- over it, a mod of ours; then off, and gone ----
            r = await A.evaluate("""async()=>{await FMods.open(); await new Promise(r=>setTimeout(r,900)); document.querySelector('.mdrack [data-id=retro-1978]').click(); await new Promise(r=>setTimeout(r,200)); document.querySelector('.mdgo').click(); await new Promise(r=>setTimeout(r,300)); return [FMods.state.on, __online._world().clubs[1].name, document.querySelector('.mdclash').textContent]}""")
            ok("both on: Ugandali keeps the names, ours the shirts, and the shelf says who wins", set(r[0]) == {"ugandali", "retro-1978"} and r[1] in names and "wins" in r[2], str(r))
            await A.click(".mdrack [data-id=ugandali]"); await A.wait_for_timeout(200); await A.click(".mdgo.off"); await A.wait_for_timeout(500); ok("one press off: the game's own names again", await A.evaluate("()=>!FMMod.pack()") and await A.evaluate("()=>__online._world().clubs[1].name") not in names)
            await A.click("[data-m=clear]"); await A.wait_for_timeout(700); ok("forgotten: nothing of the mod stays on this device", await A.evaluate("""async()=>{const d=await new Promise(r=>{const q=indexedDB.open('fml-ugandali');q.onsuccess=()=>r(q.result)});const n=[];for(const s of ['kv','rows','faces','logos'])n.push(await new Promise(r=>{const c=d.transaction(s).objectStore(s).count();c.onsuccess=()=>r(c.result)}));return n.join()}""") == "0,0,0,0")
            errs = [e for e in errs if "wch.track" not in e]   # the Supabase mock has no presence tracking
            ok("no page errors", not errs, str(errs[:3]))
            await b.close()
    finally: srv.terminate()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
