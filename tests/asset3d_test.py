# Round 3: the office props are placed (desk set, tactics board, scouting files), and the whiteboard and paper close-ups are readable on desktop.
# Round 2: all 24 assets (art/3d/manifest.json) are valid, under 600 KB and rebuild byte for byte; the trophy cabinet shows only what was won; the training close-ups show the drill kit.
# 3D asset pipeline: the GLB built by tools/asset3d is valid and small, Model3D shows it in the trophy shelf close-up, re-colours the club slots,
# cleans up after itself and falls back to a drawing when the file or the library is missing.
# The two CDN scripts (three.js r128 and its GLTFLoader) are served from a local npm copy so the test runs offline.
import asyncio, subprocess, time, sys, os, io, json, struct, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,14,10,0); Date.now=()=>T+(d()-b);})();"
from playwright.async_api import async_playwright
from PIL import Image
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
GLB = os.path.join(ROOT, "art", "3d", "trophy-league.glb"); SHOTS = os.environ.get("SHOTS", "/tmp/props"); os.makedirs(SHOTS, exist_ok=True)
VEND = os.environ.get("THREE_DIR", os.path.join(HERE, ".vendor", "three-0.128.0"))   # git-ignored; filled by npm on the first run
def vendor():
    core = os.path.join(VEND, "node_modules/three/build/three.min.js")
    if not os.path.exists(core): subprocess.run(["npm", "install", "--prefix", VEND, "--silent", "three@0.128.0"], check=True)
    return core, os.path.join(VEND, "node_modules/three/examples/js/loaders/GLTFLoader.js")
def colours(png, box=None):
    im = Image.open(io.BytesIO(png)).convert("RGB"); im = im.crop(box) if box else im; return len(set(im.resize((48, 48)).get_flattened_data())), im
async def main():
    # ---- the file itself
    b = open(GLB, "rb").read(); magic, ver, total = struct.unpack_from("<4sII", b, 0); n = struct.unpack_from("<I", b, 12)[0]; js = json.loads(b[20:20 + n])
    ok("GLB is a valid glTF 2.0 binary under 1.5 MB", magic == b"glTF" and ver == 2 and total == len(b) < 1.5e6, f"{len(b) / 1024:.0f} KB")
    slots = [m["name"] for m in js["materials"]]; ok("GLB has the club colour slots and a textured base", {"club_primary", "club_secondary", "metal_gold", "plinth_wood"} <= set(slots) and len(js.get("images", [])) == 1, str(slots))
    tris = sum(js["accessors"][p["indices"]]["count"] for p in js["meshes"][0]["primitives"]) // 3; ok("GLB stays under 20k triangles", 2000 < tris < 20000, str(tris))
    with tempfile.TemporaryDirectory() as d:
        o = os.path.join(d, "t.glb"); subprocess.run([sys.executable, os.path.join(ROOT, "tools/asset3d/build_trophy.py"), "--out", o], check=True, stdout=subprocess.DEVNULL)
        ok("the build script reproduces the committed GLB byte for byte", open(o, "rb").read() == b)
    # ---- round 2: every asset in art/3d/manifest.json
    man = json.load(open(os.path.join(ROOT, "art/3d/manifest.json"))); names = {m["file"][:-4] for m in man}
    WANT = {"trophy-league", "trophy-cup", "trophy-super", "trophy-continental", "desk-lamp", "tactics-board", "football", "laptop", "phone", "coffee-mug", "filing-cabinet", "cones", "mannequin", "poles", "mini-goal", "ball-bag", "bibs", "treatment-bed", "ice-bath", "corner-flag", "dugout", "adboard-frame", "floodlight-head", "goal"}
    ok("the asset list is complete: 4 trophies, 7 office, 6 training, 2 medical, 5 stadium", names == WANT, str(sorted(WANT ^ names)))
    bad = []; big = 0
    for m in man:
        q = open(os.path.join(ROOT, "art/3d", m["file"]), "rb").read(); mg, vv, tt = struct.unpack_from("<4sII", q, 0); jn = struct.unpack_from("<I", q, 12)[0]; J = json.loads(q[20:20 + jn]); big = max(big, len(q))
        if not (mg == b"glTF" and vv == 2 and tt == len(q) and len(q) < 600_000 and len(q) == m["bytes"] and J["asset"]["extras"]["licence"].startswith("Original work") and [x["name"] for x in J["materials"]] == m["slots"] and 300 < m["triangles"] < 20000): bad.append(m["file"])
    ok("every asset is a valid GLB under 600 KB and under 20k triangles", not bad, f"largest {big / 1024:.0f} KB {bad}")
    CLUB = {"trophy-league", "trophy-cup", "trophy-super", "trophy-continental", "desk-lamp", "tactics-board", "football", "laptop", "phone", "coffee-mug", "filing-cabinet", "cones", "mannequin", "poles", "mini-goal", "ball-bag", "bibs", "treatment-bed", "ice-bath", "corner-flag", "dugout", "adboard-frame"}
    ok("club-colour slots where they make sense (not on the goal or the floodlight)", all(("club_primary" in m["slots"]) == (m["file"][:-4] in CLUB) for m in man), str([m["file"] for m in man if ("club_primary" in m["slots"]) != (m["file"][:-4] in CLUB)]))
    S3 = {m["file"][:-4]: m["size_m"] for m in man}; ok("stadium props are real size: goal 7.32 x 2.44 m inside, corner flag 1.5 m, dugout 5 m", abs(S3["goal"][0] - 7.56) < 0.01 and abs(S3["goal"][1] - 2.56) < 0.01 and abs(S3["corner-flag"][1] - 1.51) < 0.02 and 5.0 <= S3["dugout"][0] <= 5.4, str([S3["goal"], S3["corner-flag"], S3["dugout"]]))
    jb, _ = __import__("importlib").import_module("glb").read_glb(os.path.join(ROOT, "art/3d/adboard-frame.glb")) if (sys.path.insert(0, os.path.join(ROOT, "tools/asset3d")) or True) else (None, None)
    pf = jb["meshes"][0]["primitives"][[x["name"] for x in jb["materials"]].index("board_face")]; ok("the ad board face keeps 0..1 UVs for the sponsor canvas", "TEXCOORD_0" in pf["attributes"])
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([sys.executable, os.path.join(ROOT, "tools/asset3d/build_all.py"), "--out-dir", d], check=True, stdout=subprocess.DEVNULL)
        diff = [m["file"] for m in man if open(os.path.join(d, m["file"]), "rb").read() != open(os.path.join(ROOT, "art/3d", m["file"]), "rb").read()]; ok("build_all.py reproduces all 24 committed GLBs byte for byte", not diff, str(diff))
    wf = sorted(f for f in os.listdir(os.path.join(ROOT, "comfy/workflows")) if f.startswith("atlas-") and f.endswith(".json"))
    good = True
    for f in wf:
        W = json.load(open(os.path.join(ROOT, "comfy/workflows", f))); ks = [v for v in W.values() if isinstance(v, dict) and v.get("class_type") == "KSampler"]; lat = [v for v in W.values() if isinstance(v, dict) and v.get("class_type") == "EmptySD3LatentImage"]
        good = good and len(ks) == 1 and isinstance(ks[0]["inputs"]["seed"], int) and len(lat) == 1 and (lat[0]["inputs"]["width"], lat[0]["inputs"]["height"]) in ((1024, 1024), (1280, 720))
    ok("texture atlas workflows: fixed seed, 1024x1024 or 1280x720", len(wf) >= 4 and good, str(len(wf)))
    # ---- in the game
    core, loader = vendor(); port = sys.argv[1] if len(sys.argv) > 1 else "8992"
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            br = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]); ctx = await br.new_context(viewport={"width": 1470, "height": 900}); errs = []; cdn = {"on": True}
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT)
            async def lib(route):
                if not cdn["on"]: return await route.abort()
                u = route.request.url; await route.fulfill(path=loader if "GLTFLoader" in u else core, content_type="application/javascript")
            await ctx.route("**/three.min.js", lib); await ctx.route("**/GLTFLoader.js", lib)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(60000)
            await A.goto(f"http://localhost:{port}/index.html"); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            ok("three.js is not loaded before a model is shown", await A.evaluate("()=>!window.THREE && typeof Model3D.show==='function'"))
            HIT = "k=>{const e=document.querySelector('.ofcspot[data-k='+k+']');if(!e)return false;const r=e.getBoundingClientRect(),t=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return !!t&&e.contains(t)}"   # the rail's view transition (about half a second) swallows clicks until it ends: wait until the spot can be hit, not for a fixed time
            async def shelf():
                await A.click(".fmtop [data-o=office]"); await A.mouse.move(800, 450); await A.wait_for_timeout(300); await A.wait_for_function(HIT, arg="shelf", timeout=15000); await A.click(".ofcspot[data-k=shelf]", force=True); await A.wait_for_selector(".ofcclose.in", timeout=30000)
            await shelf(); await A.wait_for_selector(".ofcclose .m3d[data-state=ready] canvas", timeout=20000); await A.wait_for_timeout(900)
            ok("trophy shelf close-up mounts the viewer and the GLB loads", await A.locator(".ofcclose .m3d[data-state=ready] canvas").count() == 1 and await A.evaluate("()=>Model3D.live") == 1)
            ok("the viewer reports the model's triangles and slots", await A.evaluate("()=>{const e=document.querySelector('.m3d');return +e.dataset.tris>2000&&e.dataset.slots.includes('club_primary')}"), await A.evaluate("()=>document.querySelector('.m3d').dataset.tris"))
            ok("the league table is still in the close-up", await A.locator(".ofcclose .ctable div").count() >= 1)
            kit = await A.evaluate("()=>{const O=window.__online,W=O._world(),c=W.clubs.map(x=>x.name).indexOf('Atlético Ribeira'),e=document.querySelector('.m3d');return [W.clubs[c].kit.a,e.dataset.a,W.clubs[c].kit.b,e.dataset.b]}")
            ok("ribbons take the club's colours before the first match", kit[0] == kit[1] and kit[2] == kit[3], str(kit))
            nc, im = colours(await A.locator(".m3d").screenshot()); ok("the canvas shows a lit model (not blank)", nc > 150, f"{nc} colours"); await A.screenshot(path=f"{SHOTS}/asset3d_shelf_1470.png"); im.save(f"{SHOTS}/asset3d_trophy.png")
            # it turns by itself, and a drag turns it
            f0 = await A.evaluate("()=>document.querySelector('.m3d').__m3d.frames"); spun = True   # wait for frames, not for the clock: software WebGL on a busy box draws a few frames a second
            try: await A.wait_for_function("f=>document.querySelector('.m3d').__m3d.frames>f+5", arg=f0, timeout=45000)
            except Exception: spun = False
            ok("the model turns slowly on its own", spun)
            bx = await A.locator(".m3d").bounding_box(); s0 = await A.locator(".m3d").screenshot(); await A.mouse.move(bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] / 2); await A.mouse.down(); await A.mouse.move(bx["x"] + bx["width"] / 2 + 130, bx["y"] + bx["height"] / 2, steps=6); await A.mouse.up(); await A.wait_for_timeout(200)
            ok("dragging turns the model", s0 != await A.locator(".m3d").screenshot())
            ok("render budget: at most 6 draw calls, pixel ratio capped at 2", await A.evaluate("()=>{const h=document.querySelector('.m3d').__m3d,c=document.querySelector('.m3d canvas');return h.calls>0&&h.calls<=6&&c.width<=c.clientWidth*2+2}"), str(await A.evaluate("()=>document.querySelector('.m3d').__m3d.calls")))
            RAF = "()=>new Promise(ok=>{const d=[];let l=performance.now(),n=0;const f=t=>{d.push(t-l);l=t;if(++n<50)requestAnimationFrame(f);else{d.sort((a,b)=>a-b);ok(d[25])}};requestAnimationFrame(f)})"
            ft = await A.evaluate(RAF)
            # leaving the close-up frees the WebGL context
            await A.keyboard.press("Escape"); await A.wait_for_timeout(1200); ok("closing the close-up disposes the viewer", await A.evaluate("()=>Model3D.live") == 0 and await A.locator(".m3d canvas").count() == 0)
            base = await A.evaluate(RAF); print(f"INFO frame time with the model {ft:.1f} ms, same page without it {base:.1f} ms (software WebGL on a shared 2-core box: not a real-GPU figure)", flush=True)
            # tint: a slot given a new colour changes the picture; a missing file falls back to the drawing
            await A.evaluate("""()=>{for(const [id,c] of [['mA','#d01020'],['mB','#10a040'],['mX','']]){const d=document.createElement('div');d.id=id;d.className='m3d';d.style.cssText='position:fixed;z-index:99999;top:10px;width:220px;height:240px;background:#10141b;left:'+({mA:10,mB:240,mX:470})[id]+'px';document.body.appendChild(d);
                Model3D.show(d,id==='mX'?'art/3d/missing.glb':'art/3d/trophy-league.glb',{tint:{club_primary:c,club_secondary:'#ffffff'},spin:false,yaw:-0.5});}}""")
            await A.wait_for_selector("#mA[data-state=ready]"); await A.wait_for_selector("#mB[data-state=ready]"); await A.wait_for_selector("#mX[data-state=fallback] svg"); await A.wait_for_timeout(400)
            def share(png, pick): im = Image.open(io.BytesIO(png)).convert("RGB"); px = list(im.get_flattened_data()); return sum(1 for q in px if pick(q)) / len(px)
            red = lambda q: q[0] > q[1] + 60 and q[0] > q[2] + 60; grn = lambda q: q[1] > q[0] + 40 and q[1] > q[2] + 25; sa = await A.locator("#mA").screenshot(); sb = await A.locator("#mB").screenshot()
            ra, ga, rb, gb = share(sa, red), share(sa, grn), share(sb, red), share(sb, grn)
            ok("club_primary slot is re-coloured at run time (red on one, green on the other)", ra > 0.015 and gb > 0.015 and ga < 0.002 and rb < 0.002, f"A red {ra:.3f} green {ga:.3f} · B red {rb:.3f} green {gb:.3f}"); await A.screenshot(path=f"{SHOTS}/asset3d_tints.png")
            ok("a missing GLB falls back to the drawing", await A.locator("#mX svg").count() == 1)
            fa = await A.evaluate("()=>document.querySelector('#mA').__m3d.frames"); await A.wait_for_timeout(700); ok("spin:false draws once and then rests", await A.evaluate("()=>document.querySelector('#mA').__m3d.frames") == fa, str(fa))
            await A.evaluate("()=>{for(const id of ['mA','mB','mX']){const d=document.getElementById(id);Model3D.hide(d);d.remove();}}"); ok("hide() frees every viewer", await A.evaluate("()=>Model3D.live") == 0)
            # reduced motion: no spin
            await A.emulate_media(reduced_motion="reduce"); await shelf(); await A.wait_for_selector(".ofcclose .m3d[data-state=ready]"); await A.wait_for_timeout(1600); g0 = await A.evaluate("()=>document.querySelector('.m3d').__m3d.frames"); await A.wait_for_timeout(1500)
            ok("reduced motion: the model stays still", await A.evaluate("()=>document.querySelector('.m3d').__m3d.frames") == g0); await A.emulate_media(reduced_motion="no-preference")
            # phone
            await A.set_viewport_size({"width": 390, "height": 844}); await A.click(".ofcclose [data-o=closeback] >> nth=0"); await A.wait_for_timeout(500)
            await A.evaluate("()=>document.querySelector('.ofclist [data-k=shelf]').click()"); await A.wait_for_selector(".ofcclose .m3d[data-state=ready] canvas"); await A.wait_for_timeout(1000)
            ok("phone: the trophy sits inside the sheet", await A.evaluate("()=>{const r=document.querySelector('.m3d').getBoundingClientRect(),s=document.querySelector('.ofcclose').getBoundingClientRect();return r.left>=s.left&&r.right<=s.right&&r.top>=s.top&&r.height<=160&&s.bottom<=innerHeight}")); await A.screenshot(path=f"{SHOTS}/asset3d_shelf_390.png")
            # ---- round 2: the cabinet shows only what was won; the training close-ups show the drill kit
            await A.set_viewport_size({"width": 1470, "height": 900}); await A.click(".ofcclose [data-o=closeback] >> nth=0"); await A.wait_for_timeout(600)
            me = await A.evaluate("()=>{const O=window.__online;return O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira')}")
            ok("nothing won yet: no league, cup or continental honours", await A.evaluate("c=>{const H=window.__online._honours(c);return H.league.length+H.cup.length+H.ct.length}", me) == 0)
            # fixture: the season's league results, with another club top. Still nothing for us.
            FIX = """([c,win])=>{const O=window.__online,S=O.state;for(const M of Object.values(S.matches)){if(M.season!==0)continue;const sc=M.h===win?[2,0]:M.a===win?[0,2]:[1,1];M.result={score:sc,hash:1,by:'t',st:[],rid:0,ev:{at:M.kickoff+12e5,score:sc}};}
                return [O._honours(c),O._honours(win)]}"""
            other = (me + 1) % 20; h = await A.evaluate(FIX, [me, other]); ok("another club wins the league: their title, not ours", h[0]["league"] == [] and h[1]["league"] == [1], str(h))
            await shelf(); await A.wait_for_selector(".ofcclose .m3d[data-state=ready] canvas"); ok("an empty cabinet says so: the league trophy is marked not won", await A.locator(".m3dcab").count() == 0 and "not won yet" in (await A.locator(".ofcclose figcaption b").inner_text()).lower())
            await A.keyboard.press("Escape"); await A.wait_for_timeout(600)
            h = await A.evaluate(FIX, [me, me]); ok("we finish top of a finished season: one league title", h[0] == {"league": [1], "cup": [], "ct": []}, str(h[0]))
            await shelf(); await A.wait_for_selector(".m3dcab .m3d[data-state=ready] canvas"); await A.wait_for_timeout(600)
            ok("the cabinet shows the league trophy only", await A.evaluate("()=>document.querySelector('.m3dcab').dataset.won==='league:1'&&document.querySelectorAll('.m3dcab .m3d').length===1&&document.querySelector('.ofcclose header b').textContent.includes('1 won')"))
            await A.keyboard.press("Escape"); await A.wait_for_timeout(600)
            # fixture: the cup, round by round, with us winning every tie we are in
            CUPFIX = """c=>{const O=window.__online,S=O.state,K=O._cup;if(!K.on(0))return null;const R=K.draw(0).R;for(let r=0;r<R;r++)for(let i=0;i<(1<<(R-1-r));i++){const T=K.tie(0,r,i);if(T.bye||T.h==null||T.a==null||T.h<0||T.a<0)continue;
                const M=S.matches[T.mid]||(S.matches[T.mid]={mid:T.mid,h:T.h,a:T.a,kickoff:S.seasons[0].kickoffs[0],seed:1,round:-2,cup:{n:0,r},inputs:[],sheets:{},ready:{},timeouts:[],result:null});
                if(r===R-1&&!window.__final){window.__final=1;return {before:O._honours(c).cup,stop:1};}
                const sc=M.h===c?[1,0]:M.a===c?[0,1]:[1,0];M.result={score:sc,hash:1,by:'t',st:[],rid:0,ev:{at:M.kickoff+12e5,score:sc}};}
                return {after:O._honours(c).cup,ct:O._honours(c).ct}}"""
            c1 = await A.evaluate(CUPFIX, me); c2 = await A.evaluate(CUPFIX, me)
            ok("the cup is not ours before the final is played, and is after we win it", c1 and c1.get("before") == [] and c2 and c2.get("after") == [1] and c2.get("ct") == [], f"{c1} {c2}")
            await shelf(); await A.wait_for_function("()=>document.querySelectorAll('.m3dcab .m3d[data-state=ready] canvas').length===2", timeout=30000); await A.wait_for_timeout(900)
            ok("the cabinet shows league and cup, in our colours, and nothing we did not win", await A.evaluate("""()=>{const O=window.__online,k=O._world().clubs[O._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira')].kit,L=[...document.querySelectorAll('.m3dcab .m3d')];
                return L.map(e=>e.dataset.m3d.split('/').pop()).join()==='trophy-league.glb,trophy-cup.glb'&&L.every(e=>e.dataset.a===k.a&&e.dataset.b===k.b)&&!document.querySelector('.ofcclose').innerHTML.includes('trophy-super')&&!document.querySelector('.ofcclose').innerHTML.includes('trophy-continental')}"""))
            ok("two viewers, each within the draw-call budget", await A.evaluate("()=>Model3D.live===2&&[...document.querySelectorAll('.m3dcab .m3d')].every(e=>e.__m3d.calls>0&&e.__m3d.calls<=6)")); await A.screenshot(path=f"{SHOTS}/asset3d_cabinet_1470.png")
            await A.set_viewport_size({"width": 390, "height": 844}); await A.wait_for_timeout(700); ok("phone: the cabinet fits the sheet", await A.evaluate("()=>{const s=document.querySelector('.ofcclose').getBoundingClientRect();return [...document.querySelectorAll('.m3dcab .m3d')].every(e=>{const r=e.getBoundingClientRect();return r.left>=s.left&&r.right<=s.right+1&&r.height<=160})}")); await A.screenshot(path=f"{SHOTS}/asset3d_cabinet_390.png")
            await A.set_viewport_size({"width": 1470, "height": 900}); await A.click(".ofcclose [data-o=closeback] >> nth=0"); await A.wait_for_timeout(700); ok("leaving the cabinet frees both viewers", await A.evaluate("()=>Model3D.live") == 0)
            # training ground: the whiteboard shows the kit for the chosen drill, turning slowly, in club colours
            await A.click(".fmtop [data-o=office]"); await A.mouse.move(800, 450); await A.wait_for_timeout(300); await A.click(".ofcspot[data-k=training]", force=True); await A.wait_for_timeout(700)
            await A.click(".ofcspot[data-k=board]", force=True); await A.wait_for_selector(".ofcclose.in"); await A.wait_for_selector(".ofcclose .kit3d .m3d[data-state=ready] canvas", timeout=30000); await A.wait_for_timeout(500)
            ok("whiteboard: the first drill's kit is shown in 3D (finishing: the goal)", (await A.locator(".kit3d .m3d").get_attribute("data-m3d")).endswith("goal.glb") and "goal" in (await A.locator(".kit3d figcaption strong").inner_text()).lower())
            f0 = await A.evaluate("()=>document.querySelector('.kit3d .m3d').__m3d.frames"); spun = True   # the spin starts after 1.2 s of drawn time; software WebGL draws few frames a second, so wait for the frames rather than for the clock
            try: await A.wait_for_function("f=>document.querySelector('.kit3d .m3d').__m3d.frames>f+5", arg=f0, timeout=45000)
            except Exception: spun = False
            ok("the drill kit turns slowly on its own", spun)
            seen = {}
            for i, want in ((1, "football"), (2, "mannequin"), (3, "poles"), (4, "cones"), (7, "mini-goal"), (8, "ball-bag"), (10, "bibs"), (6, "treatment-bed")):
                await A.click(f".wbgrid [data-o=cdrill][data-i='{i}']"); await A.wait_for_selector(f".kit3d .m3d[data-m3d$='{want}.glb'][data-state=ready] canvas", timeout=30000); await A.wait_for_timeout(350)
                nc, im = colours(await A.locator(".kit3d .m3d").screenshot()); seen[want] = nc
                if want in ("cones", "bibs"): await A.screenshot(path=f"{SHOTS}/asset3d_drill_{want}.png")
            ok("each drill swaps in its own kit, and each one draws (cones, poles, mannequin, bibs, ball bag, mini goal, ball, bed)", len(seen) == 8 and min(seen.values()) > 40 and await A.evaluate("()=>Model3D.live") == 1, str(seen))
            kc = await A.evaluate("()=>{const O=window.__online,W=O._world(),k=W.clubs[W.clubs.map(x=>x.name).indexOf('Atlético Ribeira')].kit,e=document.querySelector('.kit3d .m3d');return [k.a,e.dataset.a,k.b,e.dataset.b,e.dataset.slots]}")
            ok("the kit is tinted with the club's colours", kc[0] == kc[1] and kc[2] == kc[3] and "club_primary" in kc[4], str(kc))
            ok("the drill list and the run button are still there", await A.locator(".wbgrid button").count() == 11 and await A.locator(".wbbig .cgo").count() == 1)
            await A.keyboard.press("Escape"); await A.wait_for_timeout(600); await A.click(".ofcspot[data-k=physio]", force=True); await A.wait_for_selector(".ofcclose .kit3d .m3d[data-state=ready] canvas", timeout=30000); await A.wait_for_timeout(500)
            ok("physio close-up: the treatment bed in 3D, above the squad's condition", (await A.locator(".kit3d .m3d").get_attribute("data-m3d")).endswith("treatment-bed.glb") and await A.locator(".ofcclose .cbig").count() == 1); await A.screenshot(path=f"{SHOTS}/asset3d_physio.png")
            await A.set_viewport_size({"width": 390, "height": 844}); await A.wait_for_timeout(600); await A.click(".ofcclose [data-o=closeback] >> nth=0"); await A.wait_for_timeout(500)
            await A.evaluate("()=>document.querySelector('.ofclist [data-k=board]').click()"); await A.wait_for_selector(".ofcclose .kit3d .m3d[data-state=ready] canvas", timeout=30000); await A.wait_for_timeout(700)
            ok("phone: the drill kit sits inside the sheet, above the fold", await A.evaluate("()=>{const r=document.querySelector('.kit3d').getBoundingClientRect(),s=document.querySelector('.ofcclose').getBoundingClientRect();const b=document.querySelector('.cbody').getBoundingClientRect();return r.left>=s.left&&r.right<=s.right+1&&r.height<=190&&r.bottom<=b.bottom+1}")); await A.screenshot(path=f"{SHOTS}/asset3d_drill_390.png")
            await A.click(".ofcclose [data-o=closeback] >> nth=0"); await A.wait_for_timeout(600); ok("leaving the close-up frees the viewer", await A.evaluate("()=>Model3D.live") == 0)
            # ---- round 3: office props in the close-ups, and readable light panels
            KIT = "()=>{const O=window.__online,W=O._world();return W.clubs[W.clubs.map(x=>x.name).indexOf('Atlético Ribeira')].kit}"
            async def office(k, phone=False):
                await A.evaluate("()=>document.querySelector('.fmtop [data-o=office]').click()"); await A.mouse.move(800, 450); await A.wait_for_timeout(400)
                if phone: await A.evaluate("k=>document.querySelector('.ofclist [data-k='+k+']').click()", k)
                else: await A.wait_for_function(HIT, arg=k, timeout=15000); await A.click(f".ofcspot[data-k={k}]", force=True)
                await A.wait_for_selector(".ofcclose.in", timeout=30000)
            async def turns(sel):
                f0 = await A.evaluate("s=>document.querySelector(s).__m3d.frames", sel)
                try: await A.wait_for_function("([s,f])=>document.querySelector(s).__m3d.frames>f+5", arg=[sel, f0], timeout=45000); return True
                except Exception: return False
            LUM = "c=>{const m=c.match(/[\\d.]+/g).map(Number),a=m[3]==null?1:m[3],l=v=>{v=v*a/255;return v<=.03928?v/12.92:Math.pow((v+.055)/1.055,2.4)};return .2126*l(m[0])+.7152*l(m[1])+.0722*l(m[2])}"   # luminance with the panel laid over black: the worst case for dark ink
            CONTRAST = "([sel,ink])=>{const L=" + LUM + ",p=getComputedStyle(document.querySelector('.ofcclose')),e=document.querySelector(sel),bg=L(p.backgroundColor),fg=L(ink||getComputedStyle(e).color);return [+((Math.max(bg,fg)+.05)/(Math.min(bg,fg)+.05)).toFixed(2),p.backgroundColor,getComputedStyle(e).color]}"
            await A.set_viewport_size({"width": 1470, "height": 900}); await A.wait_for_timeout(300); kit = await A.evaluate(KIT)
            # the desk: laptop, phone, mug and lamp stand on one desk top, in one viewer
            await office("desk"); await A.wait_for_selector(".ofcclose .set3d .m3d[data-state=ready] canvas", timeout=40000); await A.wait_for_timeout(600)
            d = await A.evaluate("()=>{const e=document.querySelector('.set3d .m3d');return {src:e.dataset.m3d,a:e.dataset.a,b:e.dataset.b,slots:e.dataset.slots,tris:+e.dataset.tris,calls:e.__m3d.calls,live:Model3D.live,cls:document.querySelector('.ofcclose').className,letters:document.querySelectorAll('.ofcclose .letters > div').length,clear:document.querySelector('.ofcclose .cbody').textContent.includes('The desk is clear')}}")
            ok("desk close-up: laptop, phone, mug and lamp in one viewer, on a desk top", all(f + ".glb" in d["src"] for f in ("laptop", "phone", "coffee-mug", "desk-lamp")) and d["live"] == 1 and "desk_top" in d["slots"] and d["slots"].count("club_primary") == 4 and 15000 < d["tris"] < 30000, str({k: d[k] for k in ("tris", "calls", "live")}))
            ok("the desk set is in club colours and within 24 draw calls", d["a"] == kit["a"] and d["b"] == kit["b"] and 0 < d["calls"] <= 24, str(d["calls"]))
            ok("the desk set turns slowly on its own", await turns(".set3d .m3d"))
            nc, _ = colours(await A.locator(".set3d .m3d").screenshot()); ok("the desk set draws (not blank), and the inbox letters are still under it", nc > 60 and (d["letters"] >= 1 or d["clear"]), f"{nc} colours, {d['letters']} letters")
            c1 = await A.evaluate(CONTRAST, [".ofcclose header b", None]); c2 = await A.evaluate(CONTRAST, [".ofcclose footer .cfull", None])
            ok("desktop: the paper close-up keeps its light sheet, so its dark ink reads (title and full-screen button at least 4.5:1)", c1[0] >= 4.5 and c2[0] >= 4.5, f"{c1} {c2}"); await A.screenshot(path=f"{SHOTS}/office_desk_1470.png")
            await A.keyboard.press("Escape"); await A.wait_for_timeout(700); ok("closing the desk frees its viewer", await A.evaluate("()=>Model3D.live") == 0)
            # the tactics board
            await office("tactics"); await A.wait_for_selector(".ofcclose .kit3d .m3d[data-state=ready] canvas", timeout=40000); await A.wait_for_timeout(500)
            tb = await A.evaluate("()=>{const e=document.querySelector('.kit3d .m3d');return [e.dataset.m3d,e.dataset.a,e.dataset.b,e.dataset.slots,document.querySelectorAll('.ofcclose .chpitch .chp').length,e.__m3d.calls]}")
            ok("tactics close-up: the tactics board in 3D, in club colours, under the starting eleven", tb[0].endswith("tactics-board.glb") and tb[1] == kit["a"] and tb[2] == kit["b"] and "club_primary" in tb[3] and tb[4] == 11 and 0 < tb[5] <= 8, str(tb))
            ok("the tactics board turns slowly on its own", await turns(".kit3d .m3d")); await A.screenshot(path=f"{SHOTS}/office_tactics_1470.png"); await A.keyboard.press("Escape"); await A.wait_for_timeout(700)
            # the scouting files
            await office("files"); await A.wait_for_selector(".ofcclose .kit3d .m3d[data-state=ready] canvas", timeout=40000); await A.wait_for_timeout(500)
            fl = await A.evaluate("()=>{const e=document.querySelector('.kit3d .m3d'),R=[...document.querySelectorAll('.ofcclose .ctable.files > div')];return [e.dataset.m3d,e.dataset.a,e.dataset.b,e.dataset.slots,R.map(r=>r.querySelector('em').textContent+':'+r.querySelector('b').textContent),document.querySelector('.ofcclose footer .cfull').dataset.o,R.reduce((n,r)=>n+parseInt(r.querySelector('span small').textContent.replace(/\\D/g,'')),0),window.__online.econ(Date.now()).squads[window.__online._world().clubs.map(x=>x.name).indexOf('Atlético Ribeira')].length]}")
            rates = [int(x.split(":")[1]) for x in fl[4] if x.split(":")[1].isdigit()]
            ok("files close-up: the filing cabinet in 3D, in club colours, opened from the scouting files", fl[0].endswith("filing-cabinet.glb") and fl[1] == kit["a"] and fl[2] == kit["b"] and "club_primary" in fl[3] and fl[5] == "market", str(fl[:4]))
            ok("the files list the squad by line (keepers, defence, midfield, attack) with ratings out of 99", [x.split(":")[0] for x in fl[4]] == ["GK", "DF", "MF", "FW"] and len(rates) == 4 and all(30 <= r <= 99 for r in rates) and fl[6] == fl[7], str(fl[4:]))
            ok("the filing cabinet turns slowly on its own", await turns(".kit3d .m3d")); await A.screenshot(path=f"{SHOTS}/office_files_1470.png"); await A.keyboard.press("Escape"); await A.wait_for_timeout(700)
            # the whiteboard: its white sheet must survive the desktop glass rule
            await A.evaluate("()=>document.querySelector('.fmtop [data-o=office]').click()"); await A.mouse.move(800, 450); await A.wait_for_function(HIT, arg="training", timeout=15000); await A.click(".ofcspot[data-k=training]", force=True); await A.wait_for_timeout(900); await A.wait_for_function(HIT, arg="board", timeout=15000); await A.click(".ofcspot[data-k=board]", force=True); await A.wait_for_selector(".ofcclose.wb.in"); await A.wait_for_selector(".ofcclose .kit3d .m3d[data-state=ready] canvas", timeout=40000); await A.wait_for_timeout(600)
            w = [await A.evaluate(CONTRAST, [s, None]) for s in (".ofcclose header b", ".wbbig b", ".wbsub", ".wbgrid button span", ".kit3d figcaption strong", ".ofcclose footer .cfull")]
            rgba = [float(x) for x in __import__("re").findall(r"[\d.]+", w[0][1])]
            ok("desktop whiteboard: the sheet is white again (light, at least 80% opaque)", min(rgba[:3]) >= 230 and (len(rgba) < 4 or rgba[3] >= 0.8), w[0][1])
            ok("desktop whiteboard: blue title, drill name, notes, drill labels, kit caption and the full-screen button all read at 4.5:1 or better", all(x[0] >= 4.5 for x in w), str([x[0] for x in w])); await A.screenshot(path=f"{SHOTS}/office_whiteboard_1470.png")
            await A.keyboard.press("Escape"); await A.wait_for_timeout(700)
            # phone: the three new close-ups fit the sheet
            await A.set_viewport_size({"width": 390, "height": 844}); await A.wait_for_timeout(600); fits = {}
            for k, sel in (("desk", ".set3d"), ("tactics", ".kit3d"), ("files", ".kit3d")):
                await office(k, True); await A.wait_for_selector(f".ofcclose {sel} .m3d[data-state=ready] canvas", timeout=40000); await A.wait_for_timeout(700)
                fits[k] = await A.evaluate("s=>{const r=document.querySelector('.ofcclose '+s).getBoundingClientRect(),p=document.querySelector('.ofcclose').getBoundingClientRect(),b=document.querySelector('.ofcclose .cbody');return r.left>=p.left&&r.right<=p.right+1&&r.height<=260&&b.scrollWidth<=b.clientWidth+1}", sel)
                await A.screenshot(path=f"{SHOTS}/office_{k}_390.png"); await A.evaluate("()=>document.querySelector('.ofcclose [data-o=closeback]').click()"); await A.wait_for_timeout(700)
            ok("phone: desk set, tactics board and filing cabinet sit inside the sheet with no sideways scroll", all(fits.values()), str(fits)); ok("leaving the close-ups frees every viewer", await A.evaluate("()=>Model3D.live") == 0)
            # every other prop loads in the game's own viewer (the stadium props are exported for the stadium agent; here they only have to open)
            await A.set_viewport_size({"width": 1470, "height": 900}); opened = []
            for f in ("trophy-super", "trophy-continental", "desk-lamp", "tactics-board", "laptop", "phone", "coffee-mug", "filing-cabinet", "ice-bath", "corner-flag", "dugout", "adboard-frame", "floodlight-head"):
                await A.evaluate("f=>{const d=document.createElement('div');d.id='mP';d.className='m3d';d.style.cssText='position:fixed;z-index:99999;top:10px;left:10px;width:240px;height:240px;background:#10141b';document.body.appendChild(d);Model3D.show(d,'art/3d/'+f+'.glb',{tint:{club_primary:'#d01020',club_secondary:'#ffffff'},spin:false})}", f)
                await A.wait_for_selector("#mP[data-state=ready]", timeout=30000); await A.wait_for_timeout(150); nc, _ = colours(await A.locator("#mP").screenshot()); opened.append((f, nc)); await A.evaluate("()=>{const d=document.getElementById('mP');Model3D.hide(d);d.remove()}")
            ok("the other 13 props open in the viewer and draw", all(n > 40 for _, n in opened), str([x for x in opened if x[1] <= 40]))
            # the hand-over to the stadium agent: the small reader in tools/asset3d/glb_min_loader.js builds the props without GLTFLoader
            await A.add_script_tag(path=os.path.join(ROOT, "tools/asset3d/glb_min_loader.js"))
            mini = await A.evaluate("""async()=>{const T=window.THREE,out={};for(const f of ['goal','corner-flag','dugout','adboard-frame','floodlight-head']){const g=glbToGroup(T,await (await fetch('art/3d/'+f+'.glb')).arrayBuffer(),{tint:{club_primary:'#d01020'}});
                const b=new T.Box3().setFromObject(g),s=b.getSize(new T.Vector3());out[f]={n:g.children.map(c=>c.name+(c.isLineSegments?':lines':'')).join(','),w:+s.x.toFixed(2),h:+s.y.toFixed(2),y0:+b.min.y.toFixed(2),red:g.children.filter(c=>c.name==='club_primary').every(c=>c.material.color.r>c.material.color.g*3),uv:g.children.some(c=>c.name==='board_face'&&!!c.geometry.attributes.uv)};
                g.traverse(o=>{o.geometry&&o.geometry.dispose();o.material&&o.material.dispose()});}return out}""")
            ok("stadium hand-over: the goal, flag, dugout, board and floodlight build with the minimal reader, on the ground, real size, slots by name", mini["goal"]["n"] == "goal_frame,goal_stays,net:lines" and mini["goal"]["w"] == 7.56 and mini["goal"]["h"] == 2.56 and all(abs(v["y0"]) < 0.01 for v in mini.values()) and mini["dugout"]["red"] and mini["corner-flag"]["red"] and mini["adboard-frame"]["uv"], str(mini))
            await A.evaluate("()=>{const d=document.createElement('div');d.id='mQ';d.className='m3d';d.style.cssText='position:fixed;top:10px;left:10px;width:200px;height:200px';document.body.appendChild(d);Model3D.show(d,'art/3d/missing-prop.glb')}"); await A.wait_for_selector("#mQ[data-state=fallback] svg")
            ok("a missing prop falls back to a plain crate, not a cup", "M60 38" in await A.locator("#mQ").inner_html()); await A.evaluate("()=>{const d=document.getElementById('mQ');Model3D.hide(d);d.remove()}")
            # the CDN is down: fallback drawing, the table still shows, nothing throws
            B = await ctx.new_page(); B.on("pageerror", lambda e: errs.append(str(e))); B.set_default_timeout(60000); cdn["on"] = False; await B.set_viewport_size({"width": 1470, "height": 900})
            await B.goto(f"http://localhost:{port}/index.html"); await B.wait_for_function("()=>window.Model3D")
            await B.evaluate("()=>{const d=document.createElement('div');d.id='mC';d.className='m3d';d.style.cssText='position:fixed;z-index:99999;top:10px;left:10px;width:220px;height:240px;background:#10141b';document.body.appendChild(d);Model3D.show(d,'art/3d/trophy-league.glb')}")
            await B.wait_for_selector("#mC[data-state=fallback] svg", timeout=15000); ok("library unreachable: the fallback drawing shows and nothing throws", await B.evaluate("()=>!window.THREE") and await B.locator("#mC svg").count() == 1)
            errs = [e for e in errs if "wch.track" not in e]; ok("no page errors", not errs, str(errs[:3]))
            await br.close()
    finally: srv.terminate()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
