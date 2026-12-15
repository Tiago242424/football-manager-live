# Contact sheet of 24 cards from the Liga Portugal pack (plus legends) -> /tmp/cards3.png. Usage: python3 tests/cards_sheet.py [port]
import asyncio, subprocess, time, sys, os, json
OUT = sys.argv[2] if len(sys.argv) > 2 else '/tmp/cards3.png'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from playwright.async_api import async_playwright
async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "8975"
    pk = os.path.join(ROOT, "mods", "liga-portugal"); pl = json.load(open(pk + "/players.json")); cl = {c["s"]: c for c in json.load(open(pk + "/clubs.json"))}
    pick = sorted(pl, key=lambda p: -p["r"])[:8] + sorted(pl, key=lambda p: abs(p["r"] - 68))[:6] + sorted(pl, key=lambda p: p["r"])[:6] + [dict(c["legend"], club=s, legend=True, age=27) for s, c in list(cl.items())[:2]] + [dict(x, special='inform') for x in pl[30:32]]
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1300, "height": 1100}, device_scale_factor=2)
            await pg.goto(f"http://localhost:{port}/index.html"); await pg.wait_for_function("()=>window.FMArt&&window.Badge")
            await pg.evaluate("""([P,C])=>{const S=a=>a.pos==='GK'?[['DIV',a.a.kee],['HAN',a.a.kee],['KIC',a.a.pas],['REF',a.a.kee],['SPD',a.a.pac],['POS',a.a.kee]]:[['PAC',a.a.pac],['SHO',a.a.sho],['PAS',a.a.pas],['DRI',a.a.dri],['DEF',a.a.tac],['PHY',(a.a.sta+a.a.hea)/2]];
              const h=P.map((x,i)=>{const c=C[x.club]; return FMArt.cardHTML({uid:'s'+i,name:x.n,pos:x.pos,r:x.r,legend:!!x.legend,special:x.special||(i===13?'hero':''),stats:S(x),nat:x.nat,club:c.n,face:FMArt.face(x.face,{a:c.a,b:c.b},100,'s'+i),crest:(window.Badge2||Badge).svg({name:c.n,a:c.a,b:c.b,year:1900,seed:1,idx:i},40)})}).join('');
              document.body.innerHTML='<div id=sheet style="display:grid;grid-template-columns:repeat(8,150px);gap:12px;padding:16px;background:#0d1117;width:max-content">'+h+'</div>';}""", [pick, cl])
            await pg.evaluate("()=>Promise.all([document.fonts.load(\"800 20px 'Barlow Condensed'\"),document.fonts.load(\"600 20px 'Barlow Condensed'\")])"); await pg.wait_for_timeout(400); await pg.locator("#sheet").screenshot(path=OUT); await b.close()
    finally: srv.kill()
    print(OUT)
asyncio.run(main())
