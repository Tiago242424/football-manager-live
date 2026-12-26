# The desktop app for real: Electron runs steam/ on a virtual screen, with its own profile and the MOCK league. Checks the page is sealed in, options, the mod shelf with a made-up Steam library (find, get, notice, one press, 5,000 faces from disk), zips, the too-old notice. FACES=<n> changes the size.
#   (cd steam && npm i && node node_modules/electron/install.js) ; xvfb-run -a python3 tests/steam_test.py
import asyncio, base64, io, json, os, zipfile, shutil, subprocess, sys, tempfile, time, http.server, threading
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); ST = ROOT + "/steam"; SHOT = os.environ.get("SHOT"); APP = os.environ.get("APP")
exec(open(HERE + "/desk_test.py").read().split("SCR = ")[0].split("import asyncio, subprocess, time, sys, os")[1].replace("os.path.abspath(__file__)", "HERE + '/x'"))
sys.path.insert(0, HERE); from ugandali_synth import make, crowd, CREDITS
U = tempfile.mkdtemp(); FACES = int(os.environ.get("FACES", "5000")); STEAM = tempfile.mkdtemp() + "/Steam"; DISK = tempfile.mkdtemp() + "/Games disk"; ITEM = DISK + "/steamapps/workshop/content/777/3852224054"
# a Steam that has World League Football on a second disk, and nothing from its Workshop yet
for d in (STEAM + "/steamapps", DISK + "/steamapps/workshop/content/777"): os.makedirs(d)
open(STEAM + "/steamapps/libraryfolders.vdf", "w").write('"libraryfolders"\n{\n\t"0"\n\t{\n\t\t"path"\t\t"%s"\n\t}\n\t"1"\n\t{\n\t\t"path"\t\t"%s"\n\t}\n}\n' % (STEAM, DISK)); open(DISK + "/steamapps/appmanifest_777.acf", "w").write('"AppState"\n{\n\t"appid"\t"777"\n\t"name"\t"World League Football"\n}\n')
# the mod itself waits elsewhere until "Steam" has downloaded it: the synthetic one, with FACES more players and faces
tmp = tempfile.mkdtemp(); SYN, SI = make(tmp); FB = crowd(SYN, FACES); open(SYN + "/faces/x.exe", "w").write("no"); open(U + "/secret.json", "w").write("{}"); open(U + "/secret.png", "wb").write(b"no"); os.symlink(U + "/secret.png", SYN + "/faces/link.png")
own = U + "/mods/friday-mod"; os.makedirs(own); json.dump(dict(format="football-mod", formatVersion=1, id="friday-mod", name="Friday mod", author="A Friend", look=dict(kits=dict(home=dict(pat="sash")))), open(own + "/mod.json", "w"))
def rss(pid):   # every process of the app, MB
    try:
        P = {}
        for x in subprocess.run(["ps", "-eo", "pid,ppid,rss"], capture_output=True, text=True).stdout.split("\n")[1:]:
            if x.strip(): a, b, c = map(int, x.split()); P[a] = (b, c)
        S = {pid}
        for _ in range(6): S |= {k for k, v in P.items() if v[0] in S}
        return round(sum(P[k][1] for k in S if k in P) / 1024)
    except Exception: return 0
def zipped(F):
    b = io.BytesIO(); Z = zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED)
    for k, v in F.items(): Z.writestr(k, v)
    Z.close(); return base64.b64encode(b.getvalue()).decode()
class Q(http.server.BaseHTTPRequestHandler):
    def do_GET(s): s.send_response(200); s.end_headers(); s.wfile.write(b'{"rules": 999}')
    def log_message(s, *a): pass
srv = http.server.HTTPServer(("127.0.0.1", 0), Q); threading.Thread(target=srv.serve_forever, daemon=True).start()
def start(port, old): return subprocess.Popen(([APP] if APP else [ST + "/node_modules/electron/dist/electron", ST]) + ["--no-sandbox", f"--remote-debugging-port={port}", "--disable-gpu"], env=dict(os.environ, FML_USERDATA=U, FML_STEAM=STEAM, FML_RULES_URL=f"http://127.0.0.1:{srv.server_port}/" if old else "http://127.0.0.1:9/"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
async def attach(p, port):
    for _ in range(80):
        try: b = await p.chromium.connect_over_cdp(f"http://127.0.0.1:{port}"); break
        except Exception: await asyncio.sleep(.25)
    for _ in range(80):
        L = [x for x in b.contexts[0].pages if x.url.startswith("app://")]
        if L: return b, L[0]
        await asyncio.sleep(.25)
CALM = "(()=>{const g=Storage.prototype.getItem;Storage.prototype.getItem=function(k){return /^fml-(tut$|reveal:|mods-all$)/.test(k)?'1':g.call(this,k)}})();"   # the first-day squad scene and tips count as seen, so nothing lies over what the test clicks; the shelf for many mods is open (closed for players since 23 Dec)
async def main():
    async with async_playwright() as p:
        t0 = time.time(); ap = start(9791, False)
        try:
            b, A = await attach(p, 9791); await A.wait_for_function("()=>window.DK && document.querySelector('#front [data-o=open]')"); print("window to start screen, s", round(time.time() - t0, 1)); A.set_default_timeout(30000)
            errs = []; con = []; A.on("pageerror", lambda e: errs.append(str(e))); A.on("console", lambda m: con.append(m.text) if "Content Security" in m.text or "Refused" in m.text else None)
            for s in (CALM, MOCK, PIN, PAD): await A.add_init_script(s)
            await A.evaluate("()=>localStorage.setItem('kept','1')"); await enter(A, "app://game/index.html")
            ok("the game runs from its own files", (await A.evaluate("()=>location.href")).startswith("app://game/")); ok("saves stay between page loads", await A.evaluate("()=>localStorage.getItem('kept')") == "1")
            ok("the page has no Node and no Electron", await A.evaluate("()=>typeof require==='undefined'&&typeof process==='undefined'&&typeof module==='undefined'")); ok("the page only sees the short list", sorted(await A.evaluate("()=>Object.keys(__fmlApp)")) == sorted("start fullscreen zoom quit copy achieve keyboard modLook modFiles modOpen modGet modPick modPut modRemove modPublish on".split()))
            st = await A.evaluate("async()=>{const o={};for(const [k,u] of [['up','app://game/../main.js'],['enc','app://game/%2e%2e%2fmain.js'],['enc2','app://game/..%5cmain.js'],['git','app://game/__mod/x/y.json']])o[k]=(await fetch(u).catch(()=>({status:0}))).status;return o}"); ok("no file outside the game can be read", all(v != 200 for v in st.values()), st)
            ok("Steam is off without a Steam client, and nothing breaks", not await A.evaluate("()=>__fmlApp.start.steam"))
            if SHOT: await A.screenshot(path=SHOT + "/app.png")
            # ---- the mod shelf: Steam is there, the mod is not ----
            await A.click("#front [data-o=wsset0] >> visible=true"); await A.click("#dkopt [role=tab] >> text=Mods"); await A.click("#dkopt [data-dk=shelf]"); await A.wait_for_selector(".mdrack [data-id=friday-mod]", timeout=20000); t = await A.inner_text(".ugmod")
            ok("not downloaded: one button to Steam, and one plain sentence why", await A.inner_text(".mdgo") == "Get it on Steam" and "you need that game in your Steam library" in t, t[-300:]); ok("the Mods folder and the mods that ship are on the shelf", await A.locator(".mdrack [data-id]").count() == 7)
            if SHOT: await A.screenshot(path=SHOT + "/app-not-yet.png")
            await A.click(".mdgo"); await A.wait_for_timeout(400); ok("the button opens the item's page in Steam, and only that page", "steam://url/CommunityFilePage/3852224054" in open(U + "/log.txt").read() and "Press Subscribe" in await A.inner_text(".ugmod"))
            os.makedirs(os.path.dirname(ITEM), exist_ok=True); shutil.move(SYN, ITEM); await A.wait_for_function("()=>document.querySelector('.mdgo')&&document.querySelector('.mdgo').textContent==='Turn on'", timeout=15000); ok("the shelf notices by itself when the download is there", "on this computer" in (await A.inner_text(".ugmod")).lower()); m0 = rss(ap.pid)
            if SHOT: await A.screenshot(path=SHOT + "/app-found.png")
            # ---- one press; then the menus are used while it is read ----
            if SHOT: await A.click(".mdgo"); await A.wait_for_selector(".mdjob", timeout=15000); await A.wait_for_timeout(250); await A.screenshot(path=SHOT + "/app-reading.png")
            r = await A.evaluate("""async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms)); if(!FMods.state.job&&!FMUg.info()){document.querySelector('.mdgo').click(); for(let i=0;i<400&&!FMods.state.job;i++)await w(5)} const had=!!FMods.state.job; let b=null; for(let i=0;i<40&&!b&&FMods.state.job;i++){b=document.querySelector('[data-m=cancel]');await w(5)} if(b)b.click(); await w(400); return [had,!!b,FMods.state.job,(document.querySelector('.mdmsg')||{}).textContent||'',!!FMUg.info()]}"""); ok("it can be stopped and says so" if r[1] else "it was done before it could be stopped", r[4] if not r[1] else r[2] is None and "Stopped" in r[3], r); await A.evaluate("async()=>{await FMUg.clear();FMMod.removePack()}"); await A.wait_for_timeout(300)
            t1 = time.time(); seen = await A.evaluate("""async()=>{const w=ms=>new Promise(r=>setTimeout(r,ms)); window.__gap=0; let l=performance.now(); (function f(){const n=performance.now();window.__gap=Math.max(window.__gap,n-l);l=n;setTimeout(f,10)})(); FMods.close(); await w(300); FMods.open('ugandali'); await w(700); document.querySelector('.mdgo').click(); for(let i=0;i<400&&!FMods.state.job;i++)await w(5); FMods.close(); await w(30); return document.querySelectorAll('#mdchip').length}"""); await A.evaluate("()=>{const b=document.querySelector('#front [data-o=squad]');b&&b.click()}"); top = 0
            for _ in range(900):
                top = max(top, rss(ap.pid)); s = await A.evaluate("()=>FMods.state")
                if not s["job"] and await A.evaluate("()=>!!FMMod.pack()"): break
                await asyncio.sleep(.1)
            dt = round(time.time() - t1, 1); I = await A.evaluate("()=>{const I=FMUg.info();return [I.players,I.faces,I.logos,I.credits[0].author,!!I.disk,FMMod.pack().id]}"); gap = await A.evaluate("()=>Math.round(window.__gap)")
            print(f"     {I[0]:,} players and {I[1]:,} faces: {dt} s, memory {m0} -> {top} MB at most, longest stop of the page {gap} ms", flush=True); ok("one press did it all: read, league chosen, on, with his credit", I[3] == CREDITS["author"] and I[4] and I[1] >= FACES and I[5].startswith("ugandali-"), I); ok("a small sign shows it working behind the menus", seen == 1); ok("the page was never held up for two seconds", gap < 2000, gap)
            r = await A.evaluate("""async()=>{const M=await __fmlApp.modLook(),m=M.mods.find(x=>x.kind==='wlf'),g=async x=>(await fetch('/__mod/'+m.id+'/'+x).catch(()=>({status:0}))).status,f=(await __fmlApp.modFiles(m.id)).map(x=>x[0]);return{steam:M.steam,paths:JSON.stringify(M).includes('/tmp'),exe:await g('faces/x.exe'),up:await g('..%2f..%2fsecret.json'),up2:await g('%2e%2e/%2e%2e/secret.json'),abs:await g('%2fetc%2fpasswd'),link:await g('faces/link.png'),good:await g('world.json'),un:(await fetch('/__mod/0123456789/world.json')).status,listed:f.some(x=>x.endsWith('.exe')||x.endsWith('link.png'))}}"""); ok("a mod can only be read inside its own folder, only data, pictures and sounds, and the page never sees a path", r["good"] == 200 and not r["paths"] and not r["listed"] and all(r[k] != 200 for k in ("exe", "up", "up2", "abs", "link", "un")), r)
            f = await A.evaluate("""async()=>{const W=__online._world(),P=Object.values(W.players).filter(p=>p.real&&FMUg.hasFace(p.real.id)&&FMUg.photo(p.real.id)).slice(0,300),U=P.map(p=>FMUg.photo(p.real.id)),t=performance.now();const L=await Promise.all(U.map(u=>new Promise(r=>{const i=new Image;i.onload=()=>r(i.naturalWidth);i.onerror=()=>r(0);i.src=u})));return [U.length,U[0]||'',L.filter(Boolean).length,Math.round(performance.now()-t)]}"""); print(f"     {f[0]} faces from the mod's own folder in {f[3]} ms", flush=True); ok("faces come straight from the mod's folder", f[0] > 5 and f[0] == f[2] and f[1].startswith("/__mod/"), f)
            n = await A.evaluate("async()=>{const d=await new Promise(r=>{const q=indexedDB.open('fml-ugandali',1);q.onsuccess=()=>r(q.result)});return new Promise(r=>{const c=d.transaction('faces').objectStore('faces').count();c.onsuccess=()=>r(c.result)})}"); ok("no picture was copied", n == 0, n)
            # ---- our own mods next to it; adding and refusing a zip; the page cannot reach further ----
            await A.evaluate("()=>FMods.open('friday-mod')"); await A.wait_for_selector(".mdrack [data-id=friday-mod]"); await A.wait_for_timeout(1500); await A.evaluate("()=>document.querySelector('.mdrack [data-id=friday-mod]').click()"); await A.wait_for_timeout(200); await A.click(".mdgo"); await A.wait_for_timeout(300); ok("a mod from the Mods folder goes on", "friday-mod" in await A.evaluate("()=>FMods.state.on")); ok("no Publish button without Steam", await A.locator("[data-m=publish]").count() == 0 and "Steam" in await A.evaluate("async()=>(await __fmlApp.modPublish(FMods._cat().get('friday-mod').key,'')).error"))
            if SHOT: await A.screenshot(path=SHOT + "/app-mods.png")
            MJ = lambda i: json.dumps(dict(format="football-mod", formatVersion=1, id=i, name="Zip mod", author="Z", look=dict(match=dict(light="dusk")))); put = "async b=>__fmlApp.modPut(Uint8Array.from(atob(b),c=>c.charCodeAt(0)))"
            r = [await A.evaluate(put, zipped(F)) for F in ({"a/mod.json": MJ("zip-mod")}, {"a/mod.json": MJ("evil-a"), "../../evil.json": "x"}, {"a/mod.json": MJ("evil-b"), "a/x.js": "x"}, {"a/mod.json": MJ("evil-c"), "a/b.json": b"\0" * 9000000}, {"x.txt": "x"})]; L = sorted(os.listdir(U + "/mods")); ok("a zip is unpacked into the Mods folder; bad ones are refused and leave nothing", "id" in r[0] and all("error" in x for x in r[1:]) and L == ["friday-mod", "zip-mod"] and not os.path.exists(U + "/evil.json"), [r, L])
            ok("Steam's own folders cannot be removed from the page", "Steam looks after" in await A.evaluate("async()=>(await __fmlApp.modRemove(FMods.state.found.mods.find(x=>x.kind==='wlf').id)).error") and os.path.exists(ITEM + "/wlf-mod.json")); await A.click(".mdclose"); await A.wait_for_timeout(300)
            await A.reload(); await A.wait_for_function("()=>window.FMods&&FMUg.info()"); await A.wait_for_timeout(1500); ok("after a restart both are still on, and faces are found again", await A.evaluate("async()=>{if(!FMMod.pack()||FMods.state.on.length!==2)return false;await FMUg.activate(FMMod.pack().id);const p=FMMod.pack().players.find(p=>FMUg.hasFace(p.id));return !!p&&(await fetch(FMUg.photo(p.id))).ok}"))
            await A.click("#dkgear")
            await A.click("#dkopt [role=tab] >> text=Display"); z = await A.evaluate("()=>innerWidth"); await A.click("#dkopt [data-dk=zoom][data-v='1.3']"); await A.wait_for_timeout(500); z2 = await A.evaluate("()=>innerWidth"); ok("interface size changes", z2 < z * .85, [z, z2]); await A.click("#dkopt [data-dk=zoom][data-v='1']"); await A.wait_for_timeout(300)
            await A.click("#dkopt [role=tab] >> text=About"); ok("Quit to desktop is there", await A.locator("#dkopt [data-dk=quit]").count() == 1); await A.click("#dkopt [data-dk=credits]"); await A.wait_for_selector(".dkpre"); ok("the licences ship with the game", len(await A.inner_text(".dkpre")) > 20000)
            await A.keyboard.press("Escape"); await A.wait_for_timeout(300); three = await A.evaluate("async()=>{const m=await import('./vendor/three-0.170.module.min.js');return !!m.WebGLRenderer}"); ok("the 3D engine loads offline", three)
            ok("nothing was refused by the security rules", not con, con[:3]); e2 = [e for e in errs if "track" not in e]; ok("no page errors", not e2, e2[:3])
            await A.evaluate("()=>{__fmlApp.quit()}")
            for _ in range(40):
                if ap.poll() is not None: break
                await asyncio.sleep(.25)
            ok("Quit closes the app", ap.poll() is not None)
        finally:
            if ap.poll() is None: ap.kill()
        ap = start(9792, True)
        try: b, A = await attach(p, 9792); await A.wait_for_selector("#dkold", timeout=20000); ok("a copy older than the league's rules says so and stops", "update" in (await A.inner_text("#dkold")).lower())
        except Exception as x: ok("a copy older than the league's rules says so and stops", False, str(x)[:200])
        finally: ap.kill()
    print(f"{sum(R)} passed, {len(R) - sum(R)} failed"); shutil.rmtree(U, ignore_errors=True); sys.exit(0 if all(R) else 1)
asyncio.run(main())
