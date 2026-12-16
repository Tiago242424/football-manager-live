# Imports: a synthetic EA-FC-style CSV (fake names), a synthetic FM view (HTML) and a synthetic facepack (plain coloured squares, no photos).
# Usage: python3 tests/import_test.py [port]
import asyncio, subprocess, time, sys, os, csv, random, zipfile, zlib, struct, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,12,13,0); window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();"
from playwright.async_api import async_playwright
import _settle
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
D = "/tmp/fml_import"; os.makedirs(D, exist_ok=True)
SY = ["ka", "lo", "mi", "ra", "to", "vu", "ne", "si", "de", "ba", "zo", "pe"]
def fake(rd): return (rd.choice(SY) + rd.choice(SY)).title() + " " + (rd.choice(SY) + rd.choice(SY) + rd.choice(SY)).title()
def make_csv():
    rd = random.Random(7); rows = []; names = set()
    POS = ["GK", "CB", "CB", "LB", "RB", "CDM", "CM", "CAM", "LW", "RW", "ST"]
    for c in range(20):
        for k in range(22):
            n = fake(rd)
            while n in names: n = fake(rd)
            names.add(n); pos = POS[k % len(POS)]; o = rd.randint(55, 90)
            rows.append({"player_id": str(100000 + c * 100 + k), "short_name": n, "long_name": n + " Junior", "player_positions": pos + (", CM" if pos != "GK" else ""), "overall": o, "potential": min(99, o + rd.randint(0, 8)), "age": rd.randint(18, 35), "club_name": f"Clube Ficticio {c:02d}", "nationality_name": rd.choice(["Portugal", "Brazil", "France", "Spain", "Nigeria"]),
                         "pace": rd.randint(40, 95), "shooting": rd.randint(30, 95), "passing": rd.randint(40, 92), "dribbling": rd.randint(40, 95), "defending": rd.randint(20, 90), "physic": rd.randint(40, 90),
                         "goalkeeping_diving": rd.randint(40, 90) if pos == "GK" else "", "goalkeeping_handling": rd.randint(40, 90) if pos == "GK" else "", "goalkeeping_kicking": rd.randint(40, 90) if pos == "GK" else "", "goalkeeping_reflexes": rd.randint(40, 90) if pos == "GK" else "", "goalkeeping_speed": rd.randint(30, 70) if pos == "GK" else "", "goalkeeping_positioning": rd.randint(40, 90) if pos == "GK" else ""})
    rows.append({"short_name": "Broken Row", "overall": ""})   # skipped
    with open(D + "/players_fake.csv", "w", newline="") as f: w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); [w.writerow({k: r.get(k, "") for k in rows[0]}) for r in rows]
    return rows[:-1]
def png(path, rgb):
    raw = b"".join(b"\x00" + bytes(rgb) * 64 for _ in range(64)); chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xffffffff)
    open(path, "wb").write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 64, 64, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))
FMHTML = """<html><body><table><tr><th>UID</th><th>Name</th><th>Position</th><th>Age</th><th>Club</th><th>Nat</th><th>Pac</th><th>Acc</th><th>Fin</th><th>Lon</th><th>Pas</th><th>Dri</th><th>Tck</th><th>Mar</th><th>Str</th><th>Sta</th><th>Hea</th></tr>
<tr><td>9001</td><td>Fakeo Testinho</td><td>AM (RL), ST (C)</td><td>24</td><td>Clube X</td><td>POR</td><td>16</td><td>18</td><td>15</td><td>13</td><td>12</td><td>17</td><td>5</td><td>6</td><td>10</td><td>14</td><td>9</td></tr></table></body></html>"""
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "8975"; rows = make_csv(); open(D + "/fm_view.html", "w").write(FMHTML)
    tgt = rows[5]; png(D + "/face1.png", (200, 80, 60)); fn = tgt["short_name"]
    with zipfile.ZipFile(D + "/faces.zip", "w", zipfile.ZIP_DEFLATED) as z: z.write(D + "/face1.png", f"pack/{fn}.png"); z.write(D + "/face1.png", f"pack/{tgt['player_id']}.png")
    png(D + f"/{rows[1]['short_name']}.png", (60, 120, 200))
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1280, "height": 900}); errs = []
            for s in (MOCK, PIN, SHIFT): await ctx.add_init_script(s)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(120000); url = f"http://localhost:{port}/index.html"
            await A.goto(url); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            sig = "()=>{const O=window.__online,E=O.econ(Date.now()); return JSON.stringify([E.cash, E.squads])}"; before = await A.evaluate(sig)
            await A.goto(url); await A.click("[data-o=open] >> visible=true")
            # FM view parse: 1-20 -> 1-100 as round(a*5)
            fm = await A.evaluate("t=>FMImp.parse(t,'fm.html')", FMHTML)
            r0 = fm["rows"][0]; six = dict(r0["six"])
            ok("FM view: 1-20 attributes become a*5 (PAC=avg(Pac,Acc)*5, PAS=Pas*5)", fm["kind"] == "FM view" and six["PAC"] == 85 and six["PAS"] == 60 and six["DRI"] == 85 and r0["pos"] == "RW", json.dumps(r0))
            # EA CSV through the file input: preview + match report
            await A.set_input_files("#oimp", D + "/players_fake.csv"); await A.wait_for_timeout(800)
            t = await A.evaluate("()=>document.querySelector('.impprev')?.innerText||''")
            ok("CSV preview with a match report", "EA FC dataset" in t and "players read" in t or "matched" in t, t[:120].replace("\n", " | "))
            ok("one broken row skipped", "1 rows skipped" in t)
            await A.screenshot(path="/tmp/import_preview.png")
            await A.click("[data-o=impmod]"); await A.wait_for_timeout(1000)
            ok("world built from the file through installPack", await A.evaluate("()=>FMMod.pack()&&FMMod.pack().id==='import'&&FMMod.pack().clubs.length===20"))
            # faces: zip and loose image
            await A.set_input_files("#ofz", [D + "/faces.zip", D + f"/{rows[1]['short_name']}.png"]); await A.wait_for_timeout(1200)
            ok("facepack stored locally (zip + image)", await A.evaluate("()=>FMImp.faceCount()") >= 3)
            await A.click("[data-o=resume] >> visible=true"); await A.wait_for_timeout(2500)
            ok("economy unchanged", before == await A.evaluate(sig))
            # the card of the imported player shows the file's numbers exactly and the imported face
            info = await A.evaluate("n=>{const E=window.__online.econ(Date.now()); const p=Object.values(E.players).find(x=>x.name===n); return p?p.id:null}", fn)
            ok("imported player is in the world", info is not None, fn)
            if info is not None:
                await A.evaluate("id=>{const f=document.getElementById('front'),t=document.createElement('button'); t.dataset.o='player'; t.dataset.pid=id; f.prepend(t); t.click()}", info); await A.wait_for_timeout(1200)
                txt = await A.evaluate("()=>{const s=document.querySelector('.ph-card .mcard-svg'); return s?[...s.querySelectorAll('text')].map(t=>t.textContent).join(' '):''}")
                want = [str(tgt["overall"]), str(tgt["pace"]), str(tgt["shooting"]), str(tgt["passing"]), str(tgt["dribbling"]), str(tgt["defending"]), str(tgt["physic"])] if not tgt["player_positions"].startswith("GK") else [str(tgt["overall"])]
                ok("card rating and six stats equal the CSV", all(w in txt.split() for w in want), f"want {want} got {txt[:140]}")
                ok("card shows the imported face as the cut-out", await A.evaluate("()=>!!document.querySelector('.ph-card .mcard-svg image[href^=\"data:image/\"]')"))
                await A.screenshot(path="/tmp/import_profile.png")
            ok("imports never reach the league events", await A.evaluate("()=>!Object.keys(localStorage).some(k=>k.startsWith('fml-e-')&&/data:image|players_fake/.test(localStorage.getItem(k)))"))
            await A.goto(url); await A.click("[data-o=open] >> visible=true"); await A.click("[data-o=impoff]"); await A.wait_for_timeout(300); await A.click("[data-o=facesoff]"); await A.wait_for_timeout(300)
            ok("ratings and faces removable", await A.evaluate("()=>!FMImp.info()&&FMImp.faceCount()===0"))
            ok("no page errors", not [e for e in errs if "track is not a function" not in e], "; ".join(errs[:3]))
            await b.close()
    finally: srv.kill()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
