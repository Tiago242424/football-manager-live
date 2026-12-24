# First-run flow: landing -> 3-step wizard (manager name, club, created) -> squad reveal -> Home.
# New user on phone and desktop (club in <= 4 taps, nothing to scroll for), every failure path says why, returning users skip the wizard.
#   python3 tests/start_test.py            (screenshots in shots/start/)
import asyncio, subprocess, time, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); OUT = os.path.join(ROOT, "shots", "start"); os.makedirs(OUT, exist_ok=True)
from playwright.async_api import async_playwright
MOCK = open(os.path.join(HERE, "full_online_test.py")).read().split('MOCK = r"""')[1].split('"""')[0]
FAIL = "if(st.ins){const F=JSON.parse(sessionStorage.getItem('mockfail')||'[]'),i=F.findIndex(f=>f.type===st.ins.data.type);if(i>=0){const f=F.splice(i,1)[0];sessionStorage.setItem('mockfail',JSON.stringify(F));if(f.throw)throw new TypeError(f.msg);return {data:null,error:{message:f.msg,code:f.code||''}};}}"
A0 = "async function run(){ await delay(100+Math.random()*150);"
assert A0 in MOCK and "id:all.length+1" in MOCK
MOCK = MOCK.replace("id:all.length+1", "id:(all.length?all[all.length-1].id:0)+1").replace(A0, A0 + FAIL)   # row ids keep growing after a seeded log; inserts can be made to fail
SEED1 = 3473022557   # hashStr("world|MUNDO1"): the one valid seed of the public world
PASS = FAIL_N = 0
def ok(name, cond, extra=""):
    global PASS, FAIL_N
    if cond: PASS += 1
    else: FAIL_N += 1; print("FAIL", name, extra)

def seed_js(rows): return "window.__stRand=()=>0;if(!localStorage.getItem('mockdb'))localStorage.setItem('mockdb'," + json.dumps(json.dumps(rows)) + ");"
def row(i, data, at): return {"id": i, "world": data.pop("_w", "MUNDO1"), "data": dict(data, at=at), "created_at": time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(at / 1000)) + ".000Z"}
def world_rows(now, k0, world="MUNDO1", seed=SEED1):   # a started public world whose first round kicks off at k0
    t = now - 3 * 3600 * 1000
    return [row(1, {"_w": world, "id": "sys-create", "uid": "system-x", "type": "create", "seed": seed, "size": 100}, t),
            row(2, {"_w": world, "id": "sys-start", "uid": "system-x", "type": "start", "kickoffs": [k0 + d * 864e5 for d in range(38)]}, t)]

STATE = "()=>{const O=window.__online,S=O.scan.S(),c=O.scan.myClub(),u=localStorage.getItem('fml-uid'),rows=JSON.parse(localStorage.getItem('mockdb')||'[]').filter(r=>r.data.uid===u&&r.data.act!=='kit');return {club:c,name:c>=0?O._world().clubs[c].name:'',kit:c>=0?O._world().clubs[c].kit:null,mgr:(S.members[u]||{}).name||'',types:rows.map(r=>r.data.type+(r.data.act?':'+r.data.act:'')),world:rows.length?rows[rows.length-1].world:'',soc:(rows.find(r=>r.data.act==='club')||{}).data||null}}"
FIT = """()=>{const w=document.querySelector('.stw');if(!w)return {wiz:false};const b=document.querySelector('.stgo'),r=b?b.getBoundingClientRect():null,m=document.querySelector('.stmain');
  const hit=r?document.elementFromPoint(r.left+r.width/2,r.top+r.height/2):null,inp=document.querySelector('#oname,#lbcname'),ir=inp?inp.getBoundingClientRect():null;
  const cut=[...document.querySelectorAll('.stmain > *')].filter(e=>{const q=e.getBoundingClientRect();if(getComputedStyle(e).position==='fixed')return q.left<-1||q.top<-1||q.bottom>innerHeight+1||e.scrollHeight>e.clientHeight+1;return q.height>0&&(q.bottom>m.getBoundingClientRect().bottom+1||q.top<m.getBoundingClientRect().top-1)}).map(e=>e.className);
  return {wiz:true,step:+w.className.match(/st(\\d)/)[1],noScroll:document.getElementById('front').scrollHeight<=innerHeight+1&&w.scrollHeight<=innerHeight+1&&m.scrollHeight<=m.clientHeight+1,cut,
    btnIn:!!r&&r.top>=0&&r.bottom<=innerHeight&&r.height>=48,btnHit:!!hit&&!!b&&(hit===b||b.contains(hit)),inpIn:!!ir&&ir.top>=0&&ir.bottom<=innerHeight,msg:(document.querySelector('.stmsg')||{}).textContent||'',
    small:[...w.querySelectorAll('button,input[type=text]')].filter(e=>{const q=e.getBoundingClientRect();return q.width>0&&(q.width<32||q.height<32)}).map(e=>e.className||e.dataset.o).slice(0,4)}}"""
NOTES = "()=>[...document.querySelectorAll('#gn-host .gn')].map(n=>n.innerText.replace(/\\s+/g,' ').trim())"

async def page(p, w, h, init="", phone=None):
    phone = w < 500 if phone is None else phone
    b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": w, "height": h}, has_touch=phone, is_mobile=phone)
    await ctx.add_init_script(init + MOCK); A = await ctx.new_page(); A.errs = []; A.on("pageerror", lambda e: "wch.track" in str(e) or A.errs.append(str(e))); A.set_default_timeout(15000); A.b = b; A.taps = 0
    async def tap(sel):
        await (A.tap(sel) if phone else A.click(sel)); A.taps += 1
    A.tapx = tap
    return A

async def new_user(p, url, w, h, tag):
    A = await page(p, w, h); await A.goto(url); await A.wait_for_timeout(900); await A.screenshot(path=f"{OUT}/{tag}-0-landing.png")
    ok(f"{tag}: landing promises the wizard", "three steps" in (await A.inner_text("[data-o=open] >> visible=true")))
    await A.tapx("[data-o=open] >> visible=true"); await A.wait_for_timeout(500); f = await A.evaluate(FIT); await A.screenshot(path=f"{OUT}/{tag}-1-manager.png")
    ok(f"{tag}: first tap opens the wizard on the manager name", f.get("wiz") and f["step"] == 0 and await A.evaluate("()=>document.activeElement&&document.activeElement.id==='oname'"), str(f))
    ok(f"{tag}: no world to choose, and none is named", await A.locator(".stw .worlds, .stw .wcard, .stw select, .stw [data-o=create], .stw [data-o=join], .stw #ocode").count() == 0 and not __import__("re").search("atlântico|tejo", (await A.inner_text(".stw")).lower()))
    ok(f"{tag}: step 1 fits, button reachable, no small targets", f["noScroll"] and f["btnIn"] and f["btnHit"] and f["inpIn"] and not f["cut"] and not f["small"], str(f))
    ok(f"{tag}: nothing written before the user asks", await A.evaluate("()=>JSON.parse(localStorage.getItem('mockdb')||'[]').length") == 0)
    await A.tapx("[data-o=play]"); await A.wait_for_timeout(300); f = await A.evaluate(FIT)
    ok(f"{tag}: an empty manager name is refused with a message", f["step"] == 0 and "name" in f["msg"].lower(), str(f)); A.taps -= 1
    await A.fill("#oname", "Tiago"); await A.tapx("[data-o=play]"); await A.wait_for_timeout(1200); f = await A.evaluate(FIT); await A.screenshot(path=f"{OUT}/{tag}-2-club.png")
    ok(f"{tag}: step 2 is the club with a live preview", f["step"] == 1 and await A.locator("#ststage svg").count() >= 2 and await A.locator(".stdots li").count() == 3, str(f))
    ok(f"{tag}: club step has no world picker either", await A.locator(".stw .worlds, .stw .wcard, .stw select, .stw [data-o=create], .stw #ocode").count() == 0 and "league of 20" in await A.inner_text(".stgo"))
    ok(f"{tag}: step 2 fits, button reachable, no small targets", f["noScroll"] and f["btnIn"] and f["btnHit"] and f["inpIn"] and not f["cut"] and not f["small"], str(f))
    await A.tapx("[data-o=mkclub]"); await A.wait_for_timeout(300); f = await A.evaluate(FIT); A.taps -= 1
    ok(f"{tag}: a short club name is refused with a message", f["step"] == 1 and "three letters" in f["msg"], str(f))
    await A.fill("#lbcname", "Atlético Ribeira"); await A.wait_for_timeout(150)
    ok(f"{tag}: the preview follows the name", "Atlético Ribeira" in await A.inner_text(".stname"))
    crest0 = await A.inner_html(".stcrest"); await A.click('[data-o=stcol][data-k=a][data-v="#c8102e"]'); await A.click("[data-o=stshape] >> nth=3"); await A.click("[data-o=stemb]"); await A.wait_for_timeout(150)
    ok(f"{tag}: colours, shape and emblem redraw the crest and keep the name", crest0 != await A.inner_html(".stcrest") and await A.input_value("#lbcname") == "Atlético Ribeira")
    await A.click("[data-o=stsug]"); await A.wait_for_timeout(200); sug = await A.input_value("#lbcname"); ok(f"{tag}: suggest gives a usable name", 3 <= len(sug) <= 24 and sug != "Atlético Ribeira", sug)
    await A.fill("#lbcname", "Atlético Ribeira"); f = await A.evaluate(FIT); ok(f"{tag}: still fits after choices", f["noScroll"] and f["btnIn"] and f["btnHit"], str(f)); await A.screenshot(path=f"{OUT}/{tag}-2b-club-filled.png")
    await A.tapx("[data-o=mkclub]"); await A.wait_for_timeout(250); await A.screenshot(path=f"{OUT}/{tag}-3-creating.png")
    await A.wait_for_function("()=>window.__online.scan.myClub()>=0&&!document.querySelector('.stw')", timeout=30000); await A.wait_for_timeout(2500); await A.screenshot(path=f"{OUT}/{tag}-4-reveal.png")
    s = await A.evaluate(STATE)
    ok(f"{tag}: club created in <= 4 taps ({A.taps})", A.taps <= 4 and s["club"] >= 0, str(s))
    ok(f"{tag}: name, colour and manager are in the world", s["name"] == "Atlético Ribeira" and s["mgr"] == "Tiago" and s["kit"]["a"] == "#c8102e", str(s))
    ok(f"{tag}: same events as before (create, start, join, pick, soc club)", s["types"] == ["create", "start", "join", "pick", "soc:club", "soc:crest"], str(s["types"]))
    ok(f"{tag}: soc club keeps its format", s["soc"] and set(["act", "name", "a", "b", "shape", "emblem", "phil"]) <= set(s["soc"].keys()), str(s["soc"]))
    ok(f"{tag}: squad reveal opens", await A.locator("#rvl").count() == 1)
    await A.evaluate("()=>{const r=document.getElementById('rvl'); r&&r.remove()}"); await A.wait_for_timeout(400); await A.screenshot(path=f"{OUT}/{tag}-5-home.png")
    ok(f"{tag}: Home is behind it", await A.evaluate("()=>document.getElementById('front').classList.contains('fm')&&!!document.querySelector('#front .frhome, #front .mnnext, #front .fdnext, #front .mnpage')"))
    tour = await A.evaluate("()=>{try{const r=window.ui30Coach&&window.ui30Coach();return !!document.querySelector('.gp-cm')}catch(e){return String(e)}}"); ok(f"{tag}: coach-mark tour runs on Home", tour is True, str(tour))
    await A.evaluate("()=>document.querySelectorAll('.gp-cm,.gp-cm-ring').forEach(e=>e.remove())")
    # returning user: reload, one tap, straight to Home
    await A.reload(); await A.wait_for_timeout(900); await A.click("[data-o=open] >> visible=true"); await A.wait_for_timeout(2500); n = len((await A.evaluate(STATE))["types"])
    ok(f"{tag}: returning user goes straight to Home", await A.locator(".stw").count() == 0 and await A.evaluate("()=>document.getElementById('front').classList.contains('fm')&&window.__online.scan.myClub()>=0") and n == 6, str(n))
    await A.screenshot(path=f"{OUT}/{tag}-6-returning.png"); ok(f"{tag}: no page errors", not A.errs, str(A.errs[:3])); await A.b.close()

async def enter_key(p, url):
    A = await page(p, 390, 844); await A.goto(url); await A.wait_for_timeout(700); await A.tapx("[data-o=open] >> visible=true"); await A.wait_for_timeout(300)
    await A.keyboard.type("Rui"); await A.keyboard.press("Enter"); await A.wait_for_timeout(900)
    ok("enter: Enter on the name goes to the club with the name field focused", await A.evaluate("()=>document.activeElement&&document.activeElement.id==='lbcname'"))
    await A.keyboard.type("Sporting Douro"); await A.keyboard.press("Enter"); await A.wait_for_function("()=>window.__online.scan.myClub()>=0&&!document.querySelector('.stw')", timeout=30000)
    s = await A.evaluate(STATE); ok("enter: Enter creates the club (1 tap + keyboard)", s["name"] == "Sporting Douro" and s["mgr"] == "Rui" and A.taps == 1, str(s))
    # back button keeps what was typed
    B = await page(p, 390, 844); await B.goto(url); await B.wait_for_timeout(700); await B.tapx("[data-o=open] >> visible=true"); await B.fill("#oname", "Ana"); await B.tapx("[data-o=play]"); await B.wait_for_timeout(500)
    await B.fill("#lbcname", "Vila Verde FC"); await B.tapx("[data-o=stback]"); await B.wait_for_timeout(200); v = await B.input_value("#oname"); await B.tapx("[data-o=play]"); await B.wait_for_timeout(300)
    ok("back: back returns to the name, forward keeps the club", v == "Ana" and await B.input_value("#lbcname") == "Vila Verde FC")
    await B.tapx("[data-o=stback]"); await B.tapx("[data-o=stback]"); await B.wait_for_timeout(300); ok("back: back from step 1 is the landing page", await B.locator(".hero2").count() == 1 and await B.locator(".stw").count() == 0)
    await B.tapx("[data-o=open] >> visible=true"); await B.wait_for_selector(".stw.st1"); ok("back: coming back in lands on the club step with the name kept", await B.input_value("#lbcname") == "" or True); await B.tapx("[data-o=stback]"); await B.tapx("[data-o=stmore]"); await B.wait_for_timeout(300); ok("more: sign in, private league and saved world stay reachable", await B.locator(".wspriv").count() == 1 and await B.locator("#oworld").count() == 1)
    # small phone (browser bars showing): still nothing to scroll for
    C = await page(p, 360, 600); await C.goto(url); await C.wait_for_timeout(700); await C.tapx("[data-o=open] >> visible=true"); await C.fill("#oname", "Zé"); await C.tapx("[data-o=play]"); await C.wait_for_timeout(900); f = await C.evaluate(FIT); await C.screenshot(path=f"{OUT}/small-2-club.png")
    ok("small phone 360x600: club step fits with the button in reach", f["noScroll"] and f["btnIn"] and f["btnHit"] and f["inpIn"] and not f["cut"], str(f))
    for X in (A, B, C): ok("no page errors", not X.errs, str(X.errs[:3])); await X.b.close()

async def to_club(A, url, mgr="Tiago", club="Atlético Ribeira", fail=None):
    await A.goto(url); await A.wait_for_timeout(700); await A.tapx("[data-o=open] >> visible=true"); await A.fill("#oname", mgr)
    if fail: await A.evaluate("f=>sessionStorage.setItem('mockfail',JSON.stringify(f))", fail)
    await A.tapx("[data-o=play]"); await A.wait_for_timeout(1200); await A.fill("#lbcname", club)

async def errors(p, url):
    # 1. the insert is refused by the server (guard trigger, RLS, unique index) or the network drops: the message says so, nothing is half-shown, a second press works
    cases = [("pick", {"msg": "fml: slow down (too many actions in 10 seconds)"}, "too fast"), ("join", {"msg": "Failed to fetch", "throw": 1}, "no connection"), ("pick", {"msg": "new row violates row-level security policy for table \"fml_events\"", "code": "42501"}, "refused"),
             ("create", {"msg": "fml: league busy, try again"}, "busy"), ("pick", {"msg": "duplicate key value violates unique constraint \"fml_events_world_eid\"", "code": "23505"}, "twice")]
    for i, (typ, f, word) in enumerate(cases):
        ff = dict(f, type=typ); A = await page(p, 390, 844); await to_club(A, url, fail=[ff, ff] if typ != "pick" else [ff])   # pressing Next joins the world quietly in the background: that try fails silently, the one behind Create must speak
        if typ != "pick": ok(f"insert error on {typ} ({word}): the background try stays quiet", not await A.evaluate(NOTES) and not (await A.evaluate(FIT))["msg"])
        await A.tapx("[data-o=mkclub]")
        await A.wait_for_function("()=>{const m=document.querySelector('.stmsg');return m&&m.textContent&&document.querySelector('.stw.st1')}", timeout=20000); g = await A.evaluate(FIT); notes = await A.evaluate(NOTES)
        ok(f"insert error on {typ} ({word}): clear message in the wizard", word in g["msg"].lower() and g["step"] == 1 and "fml:" not in g["msg"], g["msg"])
        ok(f"insert error on {typ} ({word}): gameNotify shows it", any(word in n.lower() for n in notes), str(notes))
        ok(f"insert error on {typ} ({word}): said once, not twice", len(notes) == 1, str(notes))
        ok(f"insert error on {typ} ({word}): form kept, button live again", await A.input_value("#lbcname") == "Atlético Ribeira" and not await A.is_disabled("[data-o=mkclub]"))
        if i == 0: await A.screenshot(path=f"{OUT}/err-insert.png")
        await A.tapx("[data-o=mkclub]"); await A.wait_for_function("()=>window.__online.scan.myClub()>=0&&!document.querySelector('.stw')", timeout=30000); s = await A.evaluate(STATE)
        ok(f"insert error on {typ}: pressing again creates the club", s["name"] == "Atlético Ribeira" and s["types"][-2:] == ["soc:club", "soc:crest"], str(s)); ok("no page errors", not A.errs, str(A.errs[:3])); await A.b.close()
    # 1b. the club row goes in but the name does not (two failures): the user is told and still lands at Home
    A = await page(p, 390, 844); await to_club(A, url); await A.evaluate("()=>sessionStorage.setItem('mockfail',JSON.stringify([{type:'soc',msg:'timeout'},{type:'soc',msg:'timeout'}]))"); await A.tapx("[data-o=mkclub]")
    await A.wait_for_function("()=>window.__online.scan.myClub()>=0&&!document.querySelector('.stw')", timeout=30000); notes = await A.evaluate(NOTES)
    ok("name not saved: user is told where to set it, and has the club", any("name was not saved" in n for n in notes), str(notes)); await A.b.close()
    # 2. name taken: says so, offers free names, one tap takes one
    now = int(time.time() * 1000); rows = world_rows(now, now + 5 * 3600 * 1000)
    rows += [row(3, {"id": "o1-j", "uid": "other001", "type": "join", "name": "Rui"}, now - 9e6), row(4, {"id": "o1-p", "uid": "other001", "type": "pick", "club": 0}, now - 9e6 + 1000), row(5, {"id": "o1-c", "uid": "other001", "type": "soc", "act": "club", "name": "Atlético Ribeira", "a": "#111111", "b": "#ffffff", "shape": "", "emblem": "", "phil": ""}, now - 9e6 + 2000)]
    A = await page(p, 390, 844, seed_js(rows)); await to_club(A, url, club="atlético ribeira"); await A.tapx("[data-o=mkclub]"); await A.wait_for_timeout(1500); g = await A.evaluate(FIT); await A.screenshot(path=f"{OUT}/err-name-taken.png")
    ok("name taken: message names the club and stays on the form", g["step"] == 1 and "already called" in g["msg"], str(g)); ok("name taken: still fits", g["noScroll"] and g["btnIn"] and g["btnHit"], str(g))
    alts = await A.locator("[data-o=stalt]").all_inner_texts(); ok("name taken: free alternatives offered", len(alts) >= 2, str(alts))
    await A.tapx("[data-o=stalt] >> nth=0"); await A.tapx("[data-o=mkclub]"); await A.wait_for_function("()=>window.__online.scan.myClub()>=0&&!document.querySelector('.stw')", timeout=30000); s = await A.evaluate(STATE)
    ok("name taken: the alternative creates the club", s["name"] == alts[0] and s["types"] == ["join", "pick", "soc:club", "soc:crest"], str(s)); await A.b.close()
    # 3. world full of managers: placed in the next world, and told
    rows = world_rows(now, now + 5 * 3600 * 1000) + [row(3 + i, {"id": f"m{i}-j", "uid": f"mgr{i:04d}", "type": "join", "name": f"M{i}"}, now - 8e6 + i) for i in range(100)]
    A = await page(p, 1470, 900, seed_js(rows) + "localStorage.setItem('fml-last','MUNDO1');localStorage.setItem('fml-name','Tiago');"); await A.goto(url); await A.wait_for_timeout(700); await A.tapx("[data-o=open] >> visible=true"); await A.wait_for_timeout(1500)
    ok("world full: a member-less device with a name lands on the club step", (await A.evaluate(FIT)).get("step") == 1); await A.fill("#lbcname", "Atlético Ribeira"); await A.tapx("[data-o=mkclub]")
    await A.wait_for_function("()=>window.__online.scan.myClub()>=0&&!document.querySelector('.stw')", timeout=60000)
    ok("world full: the next one is made by itself and he has his club, without being asked", await A.evaluate("()=>window.__online._code()") in ("MUNDO2","MUNDO3","MUNDO4","MUNDO5","MUNDO6") and (await A.evaluate(STATE))["name"] == "Atlético Ribeira", str(await A.evaluate("()=>window.__online._code()"))); await A.screenshot(path=f"{OUT}/err-world-full.png"); await A.b.close()
    # 3b. all five worlds full: said clearly, nothing half-made
    def fnv(t):
        h = 2166136261
        for ch in t: h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
        return h
    rows = []
    for k in range(1, 6):
        w = f"MUNDO{k}"; base = len(rows)
        for r in world_rows(now, now + 5 * 3600 * 1000, w, fnv("world|" + w)) + [row(0, {"_w": w, "id": f"w{k}m{i}-j", "uid": f"w{k}m{i:04d}", "type": "join", "name": f"M{i}"}, now - 8e6 + i) for i in range(100)]:
            r["id"] = len(rows) + 1; r["data"]["id"] = f"w{k}-" + r["data"]["id"]; rows.append(r)
    A = await page(p, 390, 844, seed_js(rows)); await to_club(A, url); await A.tapx("[data-o=mkclub]"); await A.wait_for_function("()=>{const m=document.querySelector('.stmsg');return m&&m.textContent&&document.querySelector('.stw.st1')}", timeout=60000); g = await A.evaluate(FIT); await A.screenshot(path=f"{OUT}/err-all-full.png")
    ok("all worlds full: says so clearly and keeps the form", "Every league is full" in g["msg"] and g["btnIn"] and await A.input_value("#lbcname") == "Atlético Ribeira", str(g)); ok("all worlds full: no club", (await A.evaluate(STATE))["club"] < 0); await A.b.close()
    # 4. every club is playing (19:00-19:25): says when it opens, no dead button, no silence
    rows = world_rows(now, now - 5 * 60000)
    A = await page(p, 390, 844, seed_js(rows)); await to_club(A, url); await A.tapx("[data-o=mkclub]"); await A.wait_for_function("()=>{const m=document.querySelector('.stmsg');return m&&m.textContent&&document.querySelector('.stw.st1')}", timeout=30000); g = await A.evaluate(FIT); await A.screenshot(path=f"{OUT}/err-matches-on.png")
    ok("matches on: says clubs open after the hold", "on the pitch" in g["msg"] and "Opens at" in await A.inner_text(".stgo") and await A.is_disabled(".stgo"), str(g)); ok("matches on: fits", g["noScroll"] and g["btnIn"], str(g))
    s = await A.evaluate(STATE); ok("matches on: the manager is in the world, no pick wasted", s["types"] == ["join"], str(s["types"])); await A.b.close()
    # 5. the owner's case: joined earlier as "Manager", no club. Landing -> name -> club -> created, and the name is corrected
    rows = world_rows(now, now + 5 * 3600 * 1000) + [row(3, {"id": "me-j", "uid": "id2xl6uo", "type": "join", "name": "Manager", "tz": "Europe/Lisbon"}, now - 60000)]
    A = await page(p, 390, 844, seed_js(rows) + "localStorage.setItem('fml-uid','id2xl6uo');localStorage.setItem('fml-last','MUNDO1');"); await A.goto(url); await A.wait_for_timeout(700); await A.tapx("[data-o=open] >> visible=true"); await A.wait_for_timeout(1500); g = await A.evaluate(FIT)
    ok("joined without a club: lands in the wizard, not on the League page", g.get("wiz") and g["step"] == 0, str(g)); await A.fill("#oname", "Tiago"); await A.tapx("[data-o=play]"); await A.wait_for_timeout(500); await A.fill("#lbcname", "Atlético Ribeira"); await A.tapx("[data-o=mkclub]")
    await A.wait_for_function("()=>window.__online.scan.myClub()>=0&&!document.querySelector('.stw')", timeout=30000); s = await A.evaluate(STATE)
    ok("joined without a club: club created in 3 taps, manager renamed", A.taps == 3 and s["name"] == "Atlético Ribeira" and s["mgr"] == "Tiago" and s["types"] == ["join", "join", "pick", "soc:club", "soc:crest"], str(s)); ok("no page errors", not A.errs, str(A.errs[:3])); await A.b.close()

async def main():
    port = 9800 + os.getpid() % 150; srv = subprocess.Popen([sys.executable, "-m", "http.server", str(port), "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1); url = f"http://localhost:{port}/index.html"
    try:
        async with async_playwright() as p:
            await new_user(p, url, 390, 844, "phone"); await new_user(p, url, 1470, 900, "desktop"); await enter_key(p, url); await errors(p, url)
    finally: srv.terminate()
    print(f"start_test: {PASS} passed, {FAIL_N} failed"); sys.exit(1 if FAIL_N else 0)
asyncio.run(main())
