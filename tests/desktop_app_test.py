# The packaged desktop app, as the owner gets it:  KEEP=1 tools/build_desktop.sh linux ; APP=steam/dist/linux-unpacked/game xvfb-run -a python3 tests/desktop_app_test.py
# 1) no website and no mock: it starts, asks nobody but the league database, and nothing tells the player to update. Only the start screen is opened and nothing is written.
# 2) with the MOCK league: a club is made and every section is opened; no file is missing, no page error.   steam_test.py covers options, mods and the "too old" notice.
import asyncio, http.server, json, os, re, threading, shutil, subprocess, sys, tempfile, time
from urllib.parse import urlparse
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
from _open import MOCK, PIN, SHIFT
from playwright.async_api import async_playwright
APP = os.path.abspath(os.environ["APP"]); SHOT = os.environ.get("SHOT"); NAME = json.load(open(ROOT + "/steam/package.json"))["productName"]; R = []
DB = urlparse(re.search(r'url: "([^"]+)"', open(ROOT + "/config.js").read())[1]).hostname
def ok(n, c, x=""): R.append(bool(c)); print("PASS" if c else "FAIL", n, x, flush=True)
# every connection of the whole app, not only the page, goes to this door: it notes the host and lets nobody through. So the test never reaches the real league either.
ASKED = set(); LIVE = urlparse(json.load(open(ROOT + "/build.json"))["live"]).hostname; OPTIONAL = ("art/cards/card-", "media/title/title.mp4")   # pictures the page asks for "if they exist"; missing on the website too
class Door(http.server.BaseHTTPRequestHandler):
    def do_CONNECT(s): ASKED.add(s.path.split(":")[0]); s.send_response(403); s.end_headers()
    def do_GET(s): ASKED.add(urlparse(s.path).hostname or s.path); s.send_response(403); s.end_headers()
    do_POST = do_HEAD = do_GET
    def log_message(s, *a): pass
door = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Door); threading.Thread(target=door.serve_forever, daemon=True).start()
def start(port, U): e = {k: v for k, v in os.environ.items() if not k.lower().endswith("_proxy") and k != "FML_RULES_URL"}; e["FML_USERDATA"] = U; return subprocess.Popen([APP, "--no-sandbox", f"--proxy-server=http://127.0.0.1:{door.server_port}", "--proxy-bypass-list=<-loopback>", f"--remote-debugging-port={port}", "--disable-gpu"], env=e, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
async def attach(p, port):
    for _ in range(400):
        try: b = await p.chromium.connect_over_cdp(f"http://127.0.0.1:{port}"); break
        except Exception: await asyncio.sleep(.25)
    for _ in range(400):
        L = [x for x in b.contexts[0].pages if x.url.startswith("app://")]
        if L: return L[0]
        await asyncio.sleep(.25)
def watch(A):
    W = dict(out=set(), miss=set(), err=[], files=set()); inapp = lambda u: u.startswith(("app://", "data:", "blob:", "devtools:"))
    A.on("request", lambda r: (W["out"].add(urlparse(r.url).hostname) if not inapp(r.url) else W["files"].add(r.url.split("?")[0]))); A.on("response", lambda r: W["miss"].add(r.url) if r.url.startswith("app://") and r.status >= 400 and not any(o in r.url for o in OPTIONAL) else None); A.on("pageerror", lambda e: W["err"].append(str(e)) if "track" not in str(e) else None)
    A.on("websocket", lambda w: W["out"].add(urlparse(w.url).hostname)); A.on("console", lambda m: W["err"].append(m.text) if "Content Security" in m.text else None); return W
async def shot(A, n):
    if not SHOT: return
    try: await A.screenshot(path=SHOT + "/" + n, timeout=60000)
    except Exception as x: print("     no picture:", str(x)[:80])
CALM = "(()=>{const g=Storage.prototype.getItem;Storage.prototype.getItem=function(k){return /^fml-(tut$|reveal:)/.test(k)?'1':g.call(this,k)}})();"   # the first-day squad scene and tips count as seen, so nothing lies over what the test clicks
async def main():
    async with async_playwright() as p:
        U = tempfile.mkdtemp(); ap = start(9793, U)
        try:
            t = time.time(); A = await attach(p, 9793); await A.wait_for_selector("#front [data-o=open]", timeout=60000); print("     start screen after", round(time.time() - t, 1), "s"); W = watch(A); await A.reload(); await A.wait_for_selector("#front [data-o=open]"); await A.wait_for_timeout(10000)
            ok("the window carries the app's name", await A.title() == NAME, await A.title()); log = open(U + "/log.txt").read() if os.path.exists(U + "/log.txt") else ""
            ok("without the website it plays on and says nothing about updates", LIVE in ASKED and "rules check:" in log and await A.locator("#dkold").count() == 0, log.strip()[-160:]); ok("the whole app asks nobody but the league database and the website's rules number", ASKED | W["out"] <= {DB, LIVE}, ASKED | W["out"]); ok("start screen: nothing missing, no errors", not W["miss"] and not W["err"], [W["miss"], W["err"][:3]])
            ASKED.clear(); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(9000); msg = await A.evaluate("()=>document.body.innerText"); ok("Play goes straight to the league database, not through the website", DB in ASKED and LIVE not in ASKED, ASKED); print("     with no connection at all it says:", " | ".join(x for x in msg.split("\n") if re.search("reach|connect|online|try again", x, re.I))[:300]); ok("no crash without a connection", not W["err"], W["err"][:3])
            await shot(A, "desktop-start.png")
        finally: ap.kill(); ap.wait(); shutil.rmtree(U, ignore_errors=True)
        U = tempfile.mkdtemp(); ap = start(9794, U)
        try:
            A = await attach(p, 9794); await A.wait_for_selector("#front [data-o=open]", timeout=60000); A.set_default_timeout(60000)
            for s in (CALM, MOCK, PIN, SHIFT % "2026,11,28,13,0"): await A.add_init_script(s)
            W = watch(A); await A.goto("app://game/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500); await A.fill("#lbcname", "Atletico Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(3500)
            for t in ("^Skip$", "my office$", "^Later$", "Not now"): await A.evaluate("r=>{const b=[...document.querySelectorAll('button')].find(e=>new RegExp(r).test(e.textContent.trim())); b&&b.click()}", t); await A.wait_for_timeout(1000)
            seen = set(); go = "o=>{const t=document.createElement('button');t.dataset.o=o;t.hidden=true;document.getElementById('front').prepend(t);t.click();t.remove()}"
            todo = "overview squad training calendar club cup market inbox stats world office skills mkacad fpstad fpfin fllobby flrank flfind bzworld ff-journey".split()
            for n in todo:
                await A.evaluate(go, n); await A.wait_for_timeout(1300); seen.add(await A.evaluate("()=>document.getElementById('front').dataset.scr||''"))
                if n == "overview": await shot(A, "desktop-office.png")
            print("     sections opened:", sorted(seen)); ok("the sections open", len(seen) >= 12); print("     files read:", len(W["files"]), "| media:", sum("/media/" in f for f in W["files"]))
            for f in ("media/people3d/" + sorted(os.listdir(ROOT + "/media/people3d"))[0], "art/3d/" + next(x for x in sorted(os.listdir(ROOT + "/art/3d")) if x.endswith(".glb")), "vendor/three-0.170.module.min.js"): ok("in the app: " + f, await A.evaluate("async f=>(await fetch('/'+f)).ok", f))
            ok("no file is missing", not W["miss"], sorted(W["miss"])[:8]); ok("no page errors", not W["err"], W["err"][:3]); ok("in play too, nobody else is asked", not W["out"] and ASKED <= {DB, LIVE}, [W["out"], ASKED])
        finally: ap.kill(); ap.wait(); shutil.rmtree(U, ignore_errors=True)
    print(f"{sum(R)} passed, {len(R) - sum(R)} failed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
