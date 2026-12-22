# Ugandali's mod: the only source of real players. A synthetic folder with the mod's shape (tests/ugandali_synth.py, made-up names) is picked on the
# Mods card; checks the import, the credits, the per-league report, a league played as a pack, faces on cards, and that no other real-player entry point is left.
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
        for bad in ['id="oimp"', 'id="ofz"', 'id="ofd"', 'id="omod"', 'data-o="packon"', 'data-o="impmod"', "Build a world from this file", "BUNDLED", '"Real names: ', "Install mod file"]:
            ok("no entry point: " + bad, bad not in src)
        ok("LEGENDS and RETIRED carry no real names", not re.search(r"Cavani|Maldini|Zidane|Buffon|Ronaldinho|Drogba|Pirlo|Casillas|Kahn|Henry\"", src))
        packs = [d for d in os.listdir(os.path.join(ROOT, "mods")) if os.path.isdir(os.path.join(ROOT, "mods", d))]
        ok("no real-name packs in mods/", packs == [], str(packs))
        ok("real-name build tools removed", not any(os.path.exists(os.path.join(ROOT, "tools", f)) for f in ["build_realmod.py", "build_mod_pack.py"]))
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1470, "height": 950}); errs = []
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(120000); url = f"http://localhost:{port}/index.html"
            await A.goto(url); await A.click("[data-o=open] >> visible=true"); await A.click("text=/Sign in . private league/ >> visible=true"); await A.wait_for_timeout(800); await A.fill("#oname", "Tiago")
            ok("Mods shows the Ugandali's mod card with a folder picker", await A.locator(".ugmod #ougd").count() == 1 and "Ugandali's mod" in await A.inner_text(".ugmod"))
            ok("old mods are not offered", await A.locator("[data-o=packon], #oimp, #ofz, #omod, [data-o=impmod]").count() == 0)
            await A.evaluate("()=>localStorage.setItem('fml-modpack',JSON.stringify({format:'fml-mod',id:'liga-portugal',clubs:[],players:[]}))"); await A.reload()
            await A.wait_for_timeout(1500); await A.click("[data-o=open] >> visible=true"); await A.wait_for_timeout(600); await A.evaluate("()=>{const b=document.querySelector('[data-o=stmore]'); b&&b.click()}"); await A.wait_for_timeout(600)
            ok("a stored non-Ugandali pack is not used", await A.evaluate("()=>FMMod.pack()===null && FMMod.fetchPack('liga-portugal').then(m=>m==='Unknown mod.')"))
            # ---- import the folder ----
            await A.set_input_files("#ougd", folder); await A.wait_for_function("()=>FMUg.info() && document.querySelector('.ugrep')", timeout=120000)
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
            ok("credits line under the data", CREDITS["name"] + " by " + CREDITS["author"] + ", v" + CREDITS["modVersion"] in await A.inner_text(".ugline"))
            # ---- per-league report ----
            rows = await A.evaluate("()=>[...document.querySelectorAll('.ugrep tbody tr')].map(tr=>[...tr.cells].map(c=>c.textContent.trim()))")
            byn = {x[0]: x for x in rows}
            ok("per-league report: clubs, players, faces, no face", "Synth League One" in byn and byn["Synth League One"][1] == "20" and byn["Synth Liga"][3].startswith("0") and byn["Synth League One"][2] == str(lg["nat_eng"][3]), str(rows))
            await A.screenshot(path="/tmp/ugandali_card.png")
            # ---- play a league as a pack; faces and crests on cards ----
            await A.click("[data-o=ugon][data-id=ugandali-nat-eng]"); await A.wait_for_timeout(1500)
            ok("league installs as a pack", await A.evaluate("()=>FMMod.pack() && FMMod.pack().id==='ugandali-nat-eng' && FMMod.pack().clubs.length===20 && !!FMMod.pack().clubs[0].u"))
            await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            W = await A.evaluate("()=>{const W=window.__online._world(); return W.clubs.slice(0,20).map((c,i)=>({n:c.name,custom:!!c.custom,real:Object.values(W.players).filter(p=>p.club===i&&p.real).length}))}")
            names = {c["name"] for c in S["clubs"].values()}
            mc = [w for w in W if not w["custom"]]
            ok("pack clubs take the mod's club names and players", mc and all(w["n"] in names for w in mc) and all(w["real"] >= 18 for w in mc), str(mc[:3]))
            pid = await A.evaluate("()=>{const W=window.__online._world(); const p=Object.values(W.players).find(p=>p.real&&FMUg.hasFace(p.real.id)&&p.club<20&&!W.clubs[p.club].custom); return p&&p.id}")
            await A.evaluate("id=>document.querySelector('#front').insertAdjacentHTML('afterbegin','<button id=tp data-o=player data-tab=stats data-pid='+id+'>p</button>')", pid)
            await A.click("#tp"); await A.wait_for_timeout(1500)
            ok("player card shows the mod's face", await A.evaluate("()=>!!document.querySelector('.ph-card .mcard-svg image[href^=\"data:image\"]')"))
            ok("player card shows the mod's ratings", await A.evaluate("id=>{const p=window.__online._world().players[id], r=FMUg.row(p.real.id); return !!r && document.querySelector('.ph-card').textContent.includes(String(r.ovr))}", pid))
            ok("credits line beside the card", CREDITS["name"] in await A.inner_text(".ph-card"))
            ok("club crest from the mod", await A.evaluate("()=>document.querySelectorAll('img.ugcrest').length") > 0)
            await A.screenshot(path="/tmp/ugandali_player.png")
            # ---- remove ----
            await A.click("[data-o=open] >> visible=true") if await A.locator("[data-o=open] >> visible=true").count() else None
            await A.wait_for_timeout(600); await A.evaluate("()=>{const b=document.querySelector('[data-o=stmore]'); b&&b.click()}"); await A.wait_for_timeout(600)
            errs = [e for e in errs if "wch.track" not in e]   # the Supabase mock has no presence tracking
            ok("no page errors", not errs, str(errs[:3]))
            await b.close()
    finally: srv.terminate()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
