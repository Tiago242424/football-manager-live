# FM megapack-style faces by UID: synthetic FM view with fake UIDs + synthetic facepack (plain coloured squares named face_<fake uid>.png,
# <uid>.png, nested folders, a config.xml map, decoys not in the league, a zip). No real facepack, no photos.
# Usage: python3 tests/fmfaces_test.py [port]
import asyncio, subprocess, time, sys, os, random, zipfile, zlib, struct, json, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,12,13,0); window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();"
from playwright.async_api import async_playwright
import _settle
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
D = "/tmp/fml_fmfaces"; shutil.rmtree(D, ignore_errors=True); os.makedirs(D + "/pack/faces/a/b", exist_ok=True); os.makedirs(D + "/pack/portraits", exist_ok=True)
SY = ["ka", "lo", "mi", "ra", "to", "vu", "ne", "si", "de", "ba", "zo", "pe"]
def png(path, rgb, s=64):
    raw = b"".join(b"\x00" + bytes(rgb) * s for _ in range(s)); ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", s, s, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw)) + ch(b"IEND", b""))
def fm_view():
    rd = random.Random(11); P = []; names = set(); POS = ["GK", "D (C)", "D (C)", "D (L)", "D (R)", "DM", "M (C)", "AM (C)", "AM (L)", "AM (R)", "ST (C)"]
    for c in range(20):
        for k in range(18):
            n = (rd.choice(SY) + rd.choice(SY)).title() + " " + (rd.choice(SY) + rd.choice(SY) + rd.choice(SY)).title()
            while n in names: n = (rd.choice(SY) + rd.choice(SY)).title() + " " + (rd.choice(SY) + rd.choice(SY) + rd.choice(SY)).title()
            names.add(n); P.append({"uid": str(91000000 + c * 100 + k), "n": n, "pos": POS[k % len(POS)], "club": f"Fake Town {c:02d}", "a": [rd.randint(6, 19) for _ in range(17)]})
    H = ["Unique ID", "Name", "Position", "Age", "Club", "Nat", "Pac", "Acc", "Fin", "Lon", "Pas", "Dri", "Tck", "Mar", "Str", "Sta", "Hea", "Ref", "Han", "Kic", "1v1", "Agi", "Pos"]
    rows = "".join("<tr>" + "".join(f"<td>{v}</td>" for v in [p["uid"], p["n"], p["pos"], 24, p["club"], "POR"] + p["a"]) + "</tr>" for p in P)
    open(D + "/fm_view.html", "w").write("<html><body><table><tr>" + "".join(f"<th>{h}</th>" for h in H) + "</tr>" + rows + "</table></body></html>")
    return P
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "8999"; P = fm_view()
    # folder pack: FM26 names, old names, nested, a config.xml mapping, a big image, decoys
    files = []
    for i, p in enumerate(P[:12]):
        f = D + (f"/pack/faces/a/b/face_{p['uid']}.png" if i % 2 else f"/pack/faces/{p['uid']}.png"); png(f, (40 + i * 10, 90, 160)); files.append(f)
    png(D + "/pack/portraits/zz_mapped.png", (200, 200, 30), 512); files.append(D + "/pack/portraits/zz_mapped.png")   # 512px -> 256px
    open(D + "/pack/config.xml", "w").write(f'<record>\n<list id="maps">\n<record from="portraits/zz_mapped" to="graphics/pictures/person/{P[12]["uid"]}/portrait"/>\n</list>\n</record>'); files.append(D + "/pack/config.xml")
    for k in range(40): f = D + f"/pack/faces/face_{70000000 + k}.png"; png(f, (9, 9, 9)); files.append(f)   # UIDs not in the league
    with zipfile.ZipFile(D + "/megapack.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for p in P[20:25]: png(D + "/z.png", (10, 200, 90)); z.write(D + "/z.png", f"cutout/face_{p['uid']}.png")
        for k in range(30): z.write(D + "/z.png", f"cutout/face_{80000000 + k}.png")
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as pw:
            b = await pw.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 900}); errs = []; reqs = []
            for s in (MOCK, PIN, SHIFT): await ctx.add_init_script(s)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(120000); url = f"http://localhost:{port}/index.html"
            await A.goto(url); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            await A.goto(url); await A.click("[data-o=open] >> visible=true")
            # UID columns, all spellings
            for h in ["UID", "Unique ID", "unique_id", "FM UID", "Person UID"]:
                r = await A.evaluate("([h,t])=>FMImp.parse(t.replace('Unique ID',h),'v.html').rows[0]", [h, open(D + "/fm_view.html").read()])
                ok(f"UID column '{h}' stored per player", r and r["id"] == P[0]["uid"], r and r["id"])
            # FM view -> preview -> world
            await A.set_input_files("#oimp", D + "/fm_view.html"); await A.wait_for_timeout(800)
            await A.click("[data-o=impmod]"); await A.wait_for_timeout(1000)
            ok("world built from the FM view, ids are UIDs", await A.evaluate("u=>!!FMMod.pack()&&FMMod.pack().players.some(p=>p.id===u)", P[0]["uid"]))
            A.on("request", lambda q: reqs.append(q.method + " " + q.url))
            # folder pack through the folder input
            await A.set_input_files("#ofd", D + "/pack"); await A.wait_for_function("()=>/faces matched/.test(document.body.innerText)", timeout=60000)
            t = await A.evaluate("()=>document.body.innerText"); import re; m = re.search(r"([\d,]+) faces matched to players · ([\d,]+) stored", t)
            ok("folder: 13 faces matched (face_<UID>, <UID>, nested, config.xml), decoys skipped", m and m.group(1) == "13" and m.group(2) == "13", m and m.group(0))
            st = await A.evaluate("()=>FMImp.faceCount()"); ok("only league UIDs stored", st == 13, st)
            info = await A.evaluate("""async u=>{const s=FMImp.photo('x',u); if(!s) return null; const i=new Image(); i.src=s; await i.decode(); return [s.slice(0,15), i.width]}""", P[12]["uid"])
            ok("config.xml-mapped 512px face stored as 256px WebP", info and info[0] == "data:image/webp" and info[1] == 256, info)
            stored = await A.evaluate("()=>new Promise(ok=>{const r=indexedDB.open('fml-mods',1); r.onsuccess=()=>{const q=r.result.transaction('faces').objectStore('faces').count(); q.onsuccess=()=>ok(q.result)}})")
            ok("faces persisted in IndexedDB", stored == 13, stored)
            # zip: filtered on the central directory, only league entries are inflated
            await A.set_input_files("#ofz", D + "/megapack.zip"); await A.wait_for_function("()=>/5 faces matched/.test(document.body.innerText)", timeout=60000)
            ok("zip: 5 league faces matched, 30 decoys skipped", await A.evaluate("()=>FMImp.faceCount()") == 18)
            # stats API: filter happens before reading
            await A.evaluate("()=>{const i=document.createElement('input'); i.type='file'; i.id='tmpz'; i.hidden=true; document.body.append(i)}"); await A.set_input_files("#tmpz", D + "/megapack.zip")
            s2 = await A.evaluate("async()=>{const f=document.getElementById('tmpz').files; const st=await FMImp.addFaces(f,{names:FMMod.pack().players.map(p=>p.n),stats:true}); return st}")
            ok("progress stats: 35 entries scanned, 5 kept and read", s2["total"] == 35 and s2["kept"] == 5 and s2["matched"] == 5, json.dumps(s2))
            ok("progress element shown", await A.evaluate("()=>!!document.getElementById('faceprog')"))
            await A.screenshot(path="/tmp/fmfaces_settings.png")
            up = [q for q in reqs if not q.startswith("GET http://localhost:" + port) or q.startswith("POST")]
            ok("nothing uploaded during the face import", not [q for q in up if "__nope__" not in q], up[:3])
            # card of a matched player uses the face
            await A.click("[data-o=resume] >> visible=true"); await A.wait_for_timeout(2500)
            pid = await A.evaluate("n=>{const E=window.__online.econ(Date.now()); const p=Object.values(E.players).find(x=>x.name===n); return p?p.id:null}", P[1]["n"])
            if pid is not None:
                await A.evaluate("id=>{const f=document.getElementById('front'),t=document.createElement('button'); t.dataset.o='player'; t.dataset.pid=id; f.prepend(t); t.click()}", pid); await A.wait_for_timeout(1200)
                ok("card shows the UID-matched face", await A.evaluate("()=>!!document.querySelector('.ph-card .mcard-svg image[href^=\"data:image/webp\"]')")); await A.screenshot(path="/tmp/fmfaces_card.png")
            else: ok("matched player is in the world", False, P[1]["n"])
            ok("no page errors", not [e for e in errs if "track is not a function" not in e], "; ".join(errs[:3]))
            await b.close()
    finally: srv.kill()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
