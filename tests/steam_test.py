# The desktop app for real: Electron runs steam/ on a virtual screen, with its own profile and the MOCK league. Checks the page is sealed in, options, mods from the Mods folder, the too-old notice.
#   (cd steam && npm i && node node_modules/electron/install.js) ; xvfb-run -a python3 tests/steam_test.py
import asyncio, json, os, shutil, subprocess, sys, tempfile, time, http.server, threading
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); ST = ROOT + "/steam"; SHOT = os.environ.get("SHOT"); APP = os.environ.get("APP")
exec(open(HERE + "/desk_test.py").read().split("SCR = ")[0].split("import asyncio, subprocess, time, sys, os")[1].replace("os.path.abspath(__file__)", "HERE + '/x'"))
U = tempfile.mkdtemp(); ug = U + "/mods/test-mod"; os.makedirs(ug + "/data"); os.makedirs(ug + "/faces")
nm = lambda i: f"p_{i:08x}"; P = [dict(id=nm(c * 100 + k), name=f"Fake Player{c}x{k}", nationality="POR", age=24, role=["GK", "DC", "DL", "DR", "MC", "MC", "AML", "AMR", "ST", "ST"][k % 10]) for c in range(4) for k in range(22)]
json.dump(dict(format="wlf-mod", version=1, id="t", name="Test Mod", modVersion="1.0", author="A Tester", description=""), open(ug + "/wlf-mod.json", "w"))
json.dump(dict(clubs={f"c_{c:08x}": dict(name=f"Fake Club {c}", shortName=f"FC{c}") for c in range(4)}, leagues=dict(nat_por=dict(name="Fake League")), players={p["id"]: dict(rating=60 + i % 30) for i, p in enumerate(P)}, squads={}), open(ug + "/world.json", "w"))
json.dump({f"c_{c:08x}": [p for p in P if int(p["id"][2:], 16) // 100 == c] for c in range(4)}, open(ug + "/data/squads.json", "w")); open(ug + "/faces/x.exe", "w").write("no"); open(U + "/secret.json", "w").write("{}"); os.symlink(U + "/secret.json", ug + "/link.json")
class Q(http.server.BaseHTTPRequestHandler):
    def do_GET(s): s.send_response(200); s.end_headers(); s.wfile.write(b'{"rules": 999}')
    def log_message(s, *a): pass
srv = http.server.HTTPServer(("127.0.0.1", 0), Q); threading.Thread(target=srv.serve_forever, daemon=True).start()
def start(port, old): return subprocess.Popen(([APP] if APP else [ST + "/node_modules/electron/dist/electron", ST]) + ["--no-sandbox", f"--remote-debugging-port={port}", "--disable-gpu"], env=dict(os.environ, FML_USERDATA=U, FML_RULES_URL=f"http://127.0.0.1:{srv.server_port}/" if old else "http://127.0.0.1:9/"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
async def attach(p, port):
    for _ in range(80):
        try: b = await p.chromium.connect_over_cdp(f"http://127.0.0.1:{port}"); break
        except Exception: await asyncio.sleep(.25)
    for _ in range(80):
        L = [x for x in b.contexts[0].pages if x.url.startswith("app://")]
        if L: return b, L[0]
        await asyncio.sleep(.25)
async def main():
    async with async_playwright() as p:
        t0 = time.time(); ap = start(9791, False)
        try:
            b, A = await attach(p, 9791); await A.wait_for_function("()=>window.DK && document.querySelector('#front [data-o=open]')"); print("window to start screen, s", round(time.time() - t0, 1)); A.set_default_timeout(30000)
            errs = []; con = []; A.on("pageerror", lambda e: errs.append(str(e))); A.on("console", lambda m: con.append(m.text) if "Content Security" in m.text or "Refused" in m.text else None)
            for s in (MOCK, PIN, PAD): await A.add_init_script(s)
            await A.evaluate("()=>localStorage.setItem('kept','1')"); await enter(A, "app://game/index.html")
            ok("the game runs from its own files", (await A.evaluate("()=>location.href")).startswith("app://game/")); ok("saves stay between page loads", await A.evaluate("()=>localStorage.getItem('kept')") == "1")
            ok("the page has no Node and no Electron", await A.evaluate("()=>typeof require==='undefined'&&typeof process==='undefined'&&typeof module==='undefined'")); ok("the page only sees the short list", sorted(await A.evaluate("()=>Object.keys(__fmlApp)")) == sorted("start fullscreen zoom quit copy achieve keyboard modList modFiles modOpen on".split()))
            st = await A.evaluate("async()=>{const o={};for(const [k,u] of [['up','app://game/../main.js'],['enc','app://game/%2e%2e%2fmain.js'],['enc2','app://game/..%5cmain.js'],['git','app://game/__mod/x/y.json']])o[k]=(await fetch(u).catch(()=>({status:0}))).status;return o}"); ok("no file outside the game can be read", all(v != 200 for v in st.values()), st)
            ok("Steam is off without a Steam client, and nothing breaks", not await A.evaluate("()=>__fmlApp.start.steam"))
            if SHOT: await A.screenshot(path=SHOT + "/app.png")
            await A.click("#front [data-o=wsset0] >> visible=true"); await A.click("#dkopt [role=tab] >> text=Mods"); await A.wait_for_selector(".dkmods li"); ok("the Mods folder is listed with its author", "by A Tester" in await A.inner_text(".dkmods"))
            r = await A.evaluate("async()=>{const m=(await __fmlApp.modList())[0],f=await __fmlApp.modFiles(m.id),g=async x=>(await fetch('/__mod/'+m.id+'/'+x)).status;return{f,exe:await g('faces/x.exe'),up:await g('..%2f..%2fsecret.json'),link:await g('link.json'),good:await g('world.json')}}"); ok("a mod can only be read inside its own folder, and only data and pictures", r["good"] == 200 and r["exe"] != 200 and r["up"] != 200 and r["link"] != 200 and not any(x.endswith(".exe") for x in r["f"]), r)
            await A.click(".dkmods [data-dk=modin]"); await A.wait_for_function("()=>/is ready|could not|no wlf/i.test((document.querySelector('#dkopt #faceprog')||{}).textContent||'')", timeout=60000); t = await A.inner_text("#dkopt #faceprog"); n = await A.evaluate("async()=>{const d=await new Promise(r=>{const q=indexedDB.open('fml-ugandali',1);q.onsuccess=()=>r(q.result)});return new Promise(r=>{const g=d.transaction('kv').objectStore('kv').get('meta');g.onsuccess=()=>r(g.result&&[g.result.players,g.result.credits[0].author])})}"); ok("a mod loads from the folder with its credit", "is ready" in t and n == [88, "A Tester"], [t, n])
            if SHOT: await A.screenshot(path=SHOT + "/app-mods.png")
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
