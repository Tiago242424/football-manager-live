# Renders the still pictures of the grounds from the live scenes (js/grounds-*.js): shown while the 3D loads and on machines without WebGL.
#   python3 tools/grounds_stills.py [name ...]   ->  art/grounds/complex-0|2|5[-night].webp, stadium-1..5.webp (1920 x 1080, under 300 kB) and spots.json (where the signposts stand)
import asyncio, base64, io, json, os, socket, subprocess, sys
from PIL import Image
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(ROOT, "art", "grounds")
HTML = '<!doctype html><link rel="stylesheet" href="/fonts/ui.css"><script type="importmap">{"imports":{"three":"/vendor/three-0.170.module.min.js","three/addons/":"/vendor/three-addons/"}}</script><style>html,body{margin:0}#h{position:fixed;inset:0}canvas{width:100%;height:100%}</style><div id="h"></div>'
CREST = '<svg viewBox="0 0 100 120"><path d="M50 4 92 16v46c0 28-20 44-42 54C28 106 8 90 8 62V16Z" fill="#23415f" stroke="#fff" stroke-width="5"/><path d="M50 34 66 62H34Z" fill="#fff"/></svg>'
LV = lambda n: {k: max(n, 1) if k == "youth" else n for k in ("training", "coaching", "medical", "scouting", "youth")}
JOBS = [("complex-0", dict(lv=LV(0), stad=1, time="day")), ("complex-2", dict(lv=LV(2), stad=2, time="day")), ("complex-5", dict(lv=LV(5), stad=5, time="day")), ("complex-5-night", dict(lv=LV(5), stad=5, time="night")), ("complex-2-night", dict(lv=LV(2), stad=2, time="night")), ("complex-0-night", dict(lv=LV(0), stad=1, time="night"))] + [(f"stadium-{n}", dict(lvl=n, time="day", look=dict(seat="solid", c1=None, c2=None, net="classic", pitch="stripes", text=""))) for n in range(1, 6)]
async def main():
    want = sys.argv[1:]; os.makedirs(OUT, exist_ok=True); sp = os.path.join(OUT, "spots.json"); spots = json.load(open(sp)) if os.path.exists(sp) else {}; spots.update(w=1920, h=1080)
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close(); srv = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--bind", "127.0.0.1", "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); await asyncio.sleep(.8)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader"]); A = await b.new_page(viewport={"width": 1920, "height": 1080}); A.set_default_timeout(240000); await A.route("**/stills.html", lambda r: r.fulfill(body=HTML, content_type="text/html")); await A.goto(f"http://localhost:{port}/stills.html"); A.on("pageerror", lambda e: print("ERR", e)); kind = None
            for name, o in JOBS:
                if want and name not in want: continue
                k = name.split("-")[0]; r = await A.evaluate("""async([k,o,crest,fresh])=>{ const B={a:"#23415f",b:"#ffffff",crest,name:"Club",season:"winter",quality:"high"}; if(fresh){ if(window.HH) HH.dispose(); const m=await import(k==="complex"?"/js/grounds-complex.js":"/js/grounds-stadium.js"); window.HH=await (k==="complex"?m.mountComplex:m.mountStadium)(document.getElementById("h"),Object.assign(B,o)); await new Promise(r=>setTimeout(r,1500)); } else { HH.set(o); if(HH.go) HH.go("out",true); await new Promise(r=>setTimeout(r,900)); }
                  const w=HH.world; w.safe(0,120,0,40,true); w.draw(); const url=w.picture(1920,1080,.95), sp={}; if(HH.tops){ for(const q in HH.tops) sp[q]=w.toScreen(...HH.tops[q]).slice(0,2).map(Math.round); if(HH.stadAt) sp.stadium=w.toScreen(...HH.stadAt).slice(0,2).map(Math.round); } return [url,sp]; }""", [k, o, CREST, k != kind]); kind = k
                im = Image.open(io.BytesIO(base64.b64decode(r[0].split(",")[1]))).convert("RGB")
                for q in (84, 78, 72, 66, 60, 54, 48, 42):
                    f = io.BytesIO(); im.save(f, "WEBP", quality=q, method=6)
                    if f.tell() < 295000: break
                open(os.path.join(OUT, name + ".webp"), "wb").write(f.getvalue()); print(name, im.size, f.tell(), "q", q, flush=True)
                if r[1]: spots[name] = r[1]
            json.dump(spots, open(sp, "w"), separators=(",", ":")); await b.close()
    finally: srv.terminate()
asyncio.run(main())
