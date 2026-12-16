# FIFA-style cards: 12 cards over every tier and the S/M/L sizes, real-shaped names (long, hyphenated, single), GK stats.
# Checks: no text leaves its box (name plate, stat columns, card), aspect 240:340, stats in two aligned columns.
# Contact sheet: shots/cards-sheet.png. With Ugandali's sample faces on this machine (UG_FACES, local only) it is shots/ugandali-cards.png (gitignored).
import asyncio, subprocess, time, sys, os, glob, base64
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PORT = sys.argv[1] if len(sys.argv) > 1 else "9761"
UG = os.environ.get("UG_FACES", "/home/claude/ugandali/3852224054/faces")
from playwright.async_api import async_playwright
import json
faces = []; NAMES = {}
try:
    W = json.load(open(os.path.join(os.path.dirname(UG), "world.json"))).get("players", {})
except Exception: W = {}
for f in sorted(glob.glob(UG + "/*"))[:12]:
    pid = os.path.splitext(os.path.basename(f))[0]; P0 = W.get(pid) or {}; NAMES[len(faces)] = (P0.get("name"), P0.get("position"), P0.get("nationality"))
    mt = "image/webp" if f.endswith(".webp") else "image/png" if f.endswith(".png") else "image/jpeg"
    faces.append("data:%s;base64,%s" % (mt, base64.b64encode(open(f, "rb").read()).decode()))
CARDS = [("Rui Silva", "ST", 91, "", "", "POR", "l"), ("Trent Alexander-Arnold", "RB", 86, "", "", "ENG", "l"), ("Kevin De Bruyne", "CAM", 88, "", "inform", "BEL", "l"),
         ("Bruno", "CM", 79, "", "", "BRA", "m"), ("Diogo Costa", "GK", 84, "", "", "POR", "m"), ("Pierre-Emerick Aubameyang", "ST", 70, "", "", "GAB", "m"),
         ("Wojciech Szczęsny", "GK", 72, "", "", "POL", "m"), ("Chukwunonso Madueke-Osagie", "RW", 61, "", "", "NGA", "s"), ("Eusébio", "ST", 93, 1, "", "POR", "s"),
         ("João Mário Neto Lopes", "LM", 55, "", "", "POR", "s"), ("Iker Muniain Goñi", "LW", 77, "", "hero", "ESP", "s"), ("Mohamed Abdelrahman Elneny", "DM", 66, "", "", "EGY", "l")]
for i, (n, pos, nat) in NAMES.items():
    if n: c = list(CARDS[i]); c[0] = n; c[1] = (pos or c[1]) if (pos or "") .upper() in ("GK","CB","LB","RB","DM","CM","AM","CAM","LM","RM","LW","RW","ST","CF","LWB","RWB","CDM") else c[1]; c[5] = nat or ""; CARDS[i] = tuple(c)
async def main():
    srv = subprocess.Popen(["python3", "-m", "http.server", PORT, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1); bad = []
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1470, "height": 1000}, device_scale_factor=2)
            await pg.goto(f"http://localhost:{PORT}/index.html"); await pg.wait_for_function("()=>window.FMArt&&window.Badge")
            await pg.evaluate("()=>Promise.all([document.fonts.load(\"800 20px 'Barlow Condensed'\"),document.fonts.load(\"600 20px 'Barlow Condensed'\")])")
            js = """async ([L,F])=>{ const gk=[['DIV',84],['HAN',81],['KIC',72],['REF',86],['SPD',55],['POS',83]], out=[['PAC',91],['SHO',88],['PAS',79],['DRI',90],['DEF',38],['PHY',77]];
              for (const f of F) await FMArt.fitPhoto(f);
              const h=L.map((x,i)=>FMArt.cardHTML({uid:'t'+i,name:x[0],pos:x[1],r:x[2],legend:!!x[3],special:x[4],stats:x[1]==='GK'?gk:out,nat:x[5],club:'Club',
                face:FMArt.face(null,{a:'#c22',b:'#fff'},100,'t'+i),photo:F[i]||'',crest:(window.Badge2||Badge).svg({name:'Club '+i,a:'#1d4f9c',b:'#fff',year:1900,seed:i,idx:i},40)},{size:x[6]})).join('');
              document.body.innerHTML='<div id=sheet style="display:flex;flex-wrap:wrap;align-items:flex-end;gap:16px;padding:18px;background:#0d1117;width:1400px">'+h+'</div>'; }"""
            await pg.evaluate(js, [CARDS, faces]); await pg.wait_for_timeout(500)
            res = await pg.evaluate("""()=>[...document.querySelectorAll('.mcard')].map(c=>{ const r=c.getBoundingClientRect(), s=c.querySelector('svg'), nm=s.querySelector('.mc-name').getBBox(),
                sv=[...s.querySelectorAll('.mc-sv,.mc-sl')].map(t=>t.getBBox()), L=[...s.querySelectorAll('.mc-sv')].map(t=>t.getBBox()), tier=c.className.split(' ')[1];
                return {dbg:sv.map(b=>[b.x,b.y,b.width,b.height].map(Math.round)).join("|"),w:r.width,h:r.height,tier,cls:c.className,over:c.scrollWidth>c.clientWidth+1||c.scrollHeight>c.clientHeight+1,nm:[nm.x,nm.width],nt:s.querySelector('.mc-name').textContent,
                  st:sv.every(b=>b.x>=14&&b.x+b.width<=226&&b.y>=236&&b.y+b.height<=318), right:[L.slice(0,3).map(b=>Math.round(b.x+b.width)),L.slice(3).map(b=>Math.round(b.x+b.width))],
                  stOverlap:L.slice(0,3).every((b,i)=>{const lab=s.querySelectorAll('.mc-sl')[i].getBBox(); return lab.x+lab.width<=118;})}; })""")
            for i, r in enumerate(res):
                tag = f"card {i} {CARDS[i][0]} ({r['cls']})"
                if abs(r["w"] / r["h"] - 240 / 340) > 0.01: bad.append(tag + f" aspect {r['w']/r['h']:.3f}")
                if r["over"]: bad.append(tag + " container overflow")
                if r["nm"][0] < 31 or r["nm"][0] + r["nm"][1] > 209: bad.append(tag + f" name leaves plate {r['nm']} '{r['nt']}'")
                if not r["st"]: bad.append(tag + " stat outside its block " + r["dbg"])
                if not r["stOverlap"]: bad.append(tag + " left labels cross the centre line")
                if max(r["right"][0]) - min(r["right"][0]) > 1 or max(r["right"][1]) - min(r["right"][1]) > 1: bad.append(tag + f" numbers not right-aligned {r['right']}")
            tiers = {r["tier"] for r in res}; sizes = {r["cls"].split(" ")[2] for r in res}
            for t in ["bronze", "silver", "gold", "rare", "icon", "inform", "hero"]:
                if t not in tiers: bad.append("tier missing " + t)
            if sizes != {"sz-s", "sz-m", "sz-l"}: bad.append("sizes " + str(sizes))
            out = os.path.join(ROOT, "shots", "ugandali-cards.png" if faces else "cards-sheet.png")
            await pg.locator("#sheet").screenshot(path=out); print("sheet", out)
            print("names:", [r["nt"] for r in res]); await b.close()
    finally: srv.kill()
    for x in bad: print("FAIL", x)
    print("cards_test:", "FAIL" if bad else "passed", f"({len(CARDS)} cards)")
asyncio.run(main())
