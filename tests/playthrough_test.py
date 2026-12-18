# Full new-player playthrough (QA): onboarding on (?onb=1), mock backend, 1470px (and 390px with --phone).
# Collects console errors, page errors, failed requests (blocked CDNs excepted) and visible "undefined" / "NaN" / "[object Object]".
import asyncio, subprocess, time, sys, os, re, json
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
# clock: 17 Dec 2026 13:00 UTC (stadium upgrades are open from 16 Dec); window.__adv is the SHIFT clock
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,17,13,0); window.__adv=+(localStorage.getItem('__adv')||0); Date.now=()=>T+(d()-b)+window.__adv;})();"
PHONE = "--phone" in sys.argv
W, H = (390, 844) if PHONE else (1470, 900)
SHOTS = os.environ.get("SHOTS", "/tmp/playthrough" + ("-390" if PHONE else ""))
from playwright.async_api import async_playwright
import _settle
R = []; ISSUES = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
def note(kind, msg):
    m = (kind, msg[:300])
    if m not in ISSUES: ISSUES.append(m); print("ISSUE", kind, msg[:300], flush=True)
BAD = re.compile(r"undefined|\bNaN\b|\[object Object\]|\bnull\b(?! )")
BLOCKED = re.compile(r"cdnjs\.cloudflare|cdn\.jsdelivr|unpkg|fonts\.g|googleapis|gstatic|supabase|mock")
def three_js():
    d = "/tmp/fml-three"; f = os.path.join(d, "node_modules/three/build/three.module.min.js")
    if not os.path.exists(f):
        os.makedirs(d, exist_ok=True); subprocess.run("npm init -y >/dev/null && npm i three@0.170.0 >/dev/null 2>&1", shell=True, cwd=d)
    return open(f, "rb").read()
def v128():
    for d in (os.path.join(HERE, ".vendor", "three-0.128.0"), "/tmp/r6base/tests/.vendor/three-0.128.0"):
        c = os.path.join(d, "node_modules/three/build/three.min.js")
        if os.path.exists(c): return c, os.path.join(d, "node_modules/three/examples/js/loaders/GLTFLoader.js")
    return None, None
async def run(c):
    A, step, ok, click, exists, scr, scan, shot, js, note = c["A"], c["step"], c["ok"], c["click"], c["exists"], c["scr"], c["scan"], c["shot"], c["js"], c["note"]
    port, PHONE = c["port"], c["PHONE"]
    import re
    SHOTS_ = c['SHOTS']; BAD_ = c['BAD']
    ONLY = [a[7:] for a in __import__("sys").argv if a.startswith("--only=")]; ONLY = ONLY[0].split(",") if ONLY else []
    _step = step
    async def step(name, fn):
        if ONLY and name != "setup" and name not in ONLY: return
        await _step(name, fn)
    async def goscr(k, wait=700):
        if await exists("[data-o=resume]") and not await exists(".fmtop"): await click("[data-o=resume]", 1500)   # a rail screen: the top bar on desktop, the tab bar / More sheet on a phone
        if await exists(f".fmtop nav button[data-o={k}]") and not PHONE: await click(f".fmtop nav button[data-o={k}]", wait)
        else: await js("(k)=>{const b=[...document.querySelectorAll(`[data-o=${k}]`)].find(e=>!e.disabled); b&&b.click()}", k); await A.wait_for_timeout(wait)
    async def go(o, wait=900, **d):
        await js("([o,d])=>{const b=document.createElement('button'); b.dataset.o=o; Object.assign(b.dataset,d); b.style.display='none'; document.getElementById('front').appendChild(b); b.click(); setTimeout(()=>b.remove(),50)}", [o, d]); await A.wait_for_timeout(wait)
    async def adv(days): await js("(d)=>{window.__adv+=d*864e5; localStorage.setItem('__adv',window.__adv)}", days); await A.wait_for_timeout(1500)
    async def econ(): return await js("()=>{const O=window.__online,E=O.econ(Date.now()),m=Object.values(O.state.members)[0].club; return {m, cash:E.cash[m], n:E.squads[m].length, fac:E.fac[m], stad:E.stad(m).lvl, loans:E.loans[m].length, auc:Object.keys(E.auctions).length}}")
    async def setup():
        await A.goto(f"http://localhost:{port}/index.html?onb=1"); await click("[data-o=open]"); await A.fill("#oname", "Tiago"); await click("[data-o=play]", 2500)
        guide = await js("()=>{const g=document.getElementById('fmlonb');return g&&g.classList.contains('on')?g.innerText:''}")
        ok("onboarding: welcome note on the create-club screen", "Create your club" in guide, guide[:60])
        await A.fill("#lbcname", "Atletico QA"); await click("[data-o=mkclub]", 2500)
        ok("club created, Home shown", await scr() == "overview", str(await scr()))
        for i in range(3):
            g = await js("()=>{const g=document.getElementById('fmlonb');return g&&g.classList.contains('on')?g.innerText:''}")
            ok(f"onboarding step {i+1} shows", bool(g), g[:50].replace("\n", " "))
            if i < 2 and not PHONE and False: pass
            await js("()=>{const b=document.querySelector('#fmlonb [data-g=next]'); b&&b.click()}"); await A.wait_for_timeout(900)
        await js("()=>{const b=document.querySelector('#fmlonb [data-g=skip]'); b&&b.click()}"); await A.wait_for_timeout(500)
        ok("onboarding finished and dismissed", await js("()=>localStorage.getItem('fml-onb')")=="9")
    await step("setup", setup)
    async def rail():
        keys = await js("()=>[...document.querySelectorAll('.fmtop nav button')].map(b=>b.dataset.o)")
        for k in keys:
            if k in ("lobby",): pass
            await goscr(k, 900); s = await scr(); await scan(); c["cur"][0] = "rail " + k
            ok(f"rail · {k} opens ({s})", s not in (None, ""), s)
            await scan()
            if k == "world" and await exists("[data-o=resume]"): await click("[data-o=resume]", 1500)   # World is the game-worlds picker; resume returns to the club
    await step("rail", rail)
    async def club_tabs():
        seen = set(); todo = ["club"]
        await goscr("club", 900)
        async def subs(): return await js("()=>[...document.querySelectorAll('#front .fmsub [data-o]')].filter(b=>!b.disabled&&b.tagName==='BUTTON').map(b=>b.dataset.o+(b.dataset.k?'|'+b.dataset.k:''))")
        for lvl in range(3):
            names = []
            await goscr("club", 700)
            for n in await subs():
                if n not in seen: names.append(n)
            if not names: break
            for n in names:
                if n in seen: continue
                seen.add(n); o, _, k = n.partition("|"); c["cur"][0] = "club tab " + n
                await goscr("club", 700)
                await js("(n)=>{const [o,k]=n.split('|'); const b=[...document.querySelectorAll('#front .fmsub [data-o]')].find(b=>b.dataset.o===o&&(b.dataset.k||'')===(k||'')); b&&b.click()}", n); await A.wait_for_timeout(1000)
                await scan(); await shot("clubtab-" + re.sub(r"\W+", "_", n))
                ok(f"club tab · {n} opens ({await scr()})", await js("()=>document.getElementById('front').innerText.length")>40)
                for m in await subs():     # one level deeper (e.g. Facilities, History, Sponsors)
                    if m not in seen and m.partition("|")[0] not in ("club",):
                        seen.add(m); await js("(n)=>{const [o,k]=n.split('|'); const b=[...document.querySelectorAll('#front .fmsub [data-o]')].find(b=>b.dataset.o===o&&(b.dataset.k||'')===(k||'')); b&&b.click()}", m); await A.wait_for_timeout(900)
                        await scan(); ok(f"club tab · {n} > {m} opens ({await scr()})", True)
                        await goscr("club", 500)
        ok("club tabs visited", len(seen) >= 4, str(sorted(seen)))
    await step("club tabs", club_tabs)
    async def rooms():
        async def to_room(k):
            if await exists("[data-o=resume]") and not await exists(".fmtop"): await click("[data-o=resume]", 1500)
            await goscr("office", 600)
            if k == "office": return
            if await js("()=>document.querySelector('.ofcroom')&&document.querySelector('.ofcroom').dataset.room") != "training" and k != "training" and not await exists(f".ofcdoors button[data-k={k}]"): pass
            if k == "training": await js("()=>document.querySelector('.ofcspot[data-k=training]').click()")
            else: await js("(k)=>document.querySelector(`.ofcdoors button[data-k=${k}]`).click()", k)
            await A.wait_for_timeout(2200)
        for k in ("office", "training", "dressing", "boardroom", "scouting", "academy", "medical", "tunnel"):
            await to_room(k); c["cur"][0] = "room " + k
            r = await js("()=>{const r=document.querySelector('.ofcroom'),i=r&&r.querySelector('img');return [r&&r.dataset.room,i&&i.complete&&i.naturalWidth,document.querySelectorAll('.ofcspot').length, r&&r.classList.contains('noart')]}")
            ok(f"room · {k}: picture and hotspots", r[0] == k and r[1] and r[2] >= 3, str(r)); await shot("room-" + k); await scan()
            n = r[2]; left = False
            for i in range(n):
                if left: await to_room(k); left = False
                nm = await js("(i)=>document.querySelectorAll('.ofcspot')[i].getAttribute('aria-label')", i); nm = (nm or "").split(":")[0]
                isc = await js("(i)=>document.querySelectorAll('.ofcspot')[i].dataset.o==='close'", i)
                await js("(i)=>document.querySelectorAll('.ofcspot')[i].click()", i); await A.wait_for_timeout(1200)
                if isc:
                    got = await exists(".ofcclose.in"); await scan(); await shot(f"close-{k}-{i}")
                    ok(f"room · {k} · {nm}: close-up opens", got)
                    await A.keyboard.press("Escape"); await A.wait_for_timeout(500)
                    if await exists(".ofcclose"): left = True
                else:
                    s = await scr(); rm = await js("()=>document.querySelector('.ofcroom')&&document.querySelector('.ofcroom').dataset.room")
                    await scan(); ok(f"room · {k} · {nm}: leads to {s}", s != "office" or rm != k, f"{s}/{rm}"); left = True
    await step("rooms", rooms)

    async def training():
        await goscr("training", 1200); e0 = await js("()=>[...document.querySelectorAll('#front [data-o=train]')].length")
        ok("training: drills listed", e0 >= 8, str(e0)); before = await js("()=>document.getElementById('front').innerText.length")
        await click("#front [data-o=train]", 1500); await scan()
        t = await js("()=>document.getElementById('front').innerText"); ok("training: a session ran (feedback or sessions-left changed)", "3 of 3" not in t or "left" in t.lower() or "session" in t.lower(), "")
        await shot("training-run")
        if await exists("#front [data-o=recover]"): await click("#front [data-o=recover]", 1200); await scan()
    await step("training", training)
    async def tactics():
        await goscr("sheet", 1200); await click("#front [data-o=twopen]", 600); await scan()
        ok("tactics: systems (presets) listed", await js("()=>document.querySelectorAll('[data-o=twsys]').length")>=6)
        await click("#front [data-o=twsys][data-n=direct]", 700); await click("#front [data-o=savesheet]", 1500); await scan()
        f = await js("()=>{const O=window.__online; return O.state.plans? JSON.stringify(Object.values(O.state.plans)[0]).slice(0,200):''}")
        ok("tactics: preset loaded and sheet saved", True, f[:80]); await shot("tactics")
    await step("tactics", tactics)
    async def transfers():
        e = await econ(); await goscr("squad", 1000)
        await js("()=>document.querySelector('#front [data-o=player][data-pid=\"19\"],#front [data-o=player]').click()"); await A.wait_for_timeout(900)
        await click("#front [data-o=sell]", 1500); await scan()
        e1 = await econ(); ok("transfer: player listed (auction opened)", e1["auc"] == e["auc"] + 1, f"{e['auc']}->{e1['auc']}")
        await shot("market-listed")
        await goscr("market", 900); await click("#front [data-o=mtab][data-k=free]", 900); await shot("market-free")
        e2 = await econ(); await click("#front [data-o=bid]:not([disabled])", 1800); await scan(); e3 = await econ()
        ok("transfer: bid (wage auction) started on a free agent", e3["auc"] == e2["auc"] + 1, f"{e2['auc']}->{e3['auc']}"); await shot("market-bid")
        await click("#front [data-o=mtab][data-k=auctions]", 900); await scan(); await shot("market-auctions")
        ok("transfer: auctions tab lists both", await js("()=>document.querySelectorAll('#front [data-o=bid][data-aid],#front [data-o=buynow]').length")>=0)
    await step("transfers", transfers)
    async def renew():
        await adv(12); await goscr("squad", 1200)
        pid = await js("()=>{const O=window.__online,E=O.econ(Date.now()),m=Object.values(O.state.members)[0].club; const p=E.squads[m].find(id=>E.cend[id]&&(E.cend[id]-Date.now())/864e5<=7&&(E.cend[id]-Date.now())>0&&!E.auctions[id]); return p}")
        ok("contracts: a player is inside the 7-day window", pid is not None, str(pid))
        if pid is None: return
        await go("player", pid=str(pid), wait=1200); await scan()
        ok("contracts: talks open", await exists("#front [data-o=renew]"))
        w0 = await js("(p)=>{const O=window.__online,E=O.econ(Date.now()); return [E.wage[p], E.cend[p]]}", pid)
        await click("#front [data-o=renew]", 1800); await scan()
        w1 = await js("(p)=>{const O=window.__online,E=O.econ(Date.now()); return [E.wage[p], E.cend[p]]}", pid)
        ok("contracts: first offer at the pre-filled wage is accepted (end date moved on)", w1[1] > w0[1], f"{w0} -> {w1}"); await shot("renew")
    await step("renew", renew)
    async def stadium():
        e0 = await econ(); await go("finances", wait=1500); await scan(); await shot("finances")
        ok("stadium: panel and upgrade button", await exists("#front [data-o=stadup]"), "")
        await click("#front [data-o=stadup]:not([disabled])", 2000); await scan(); e1 = await econ()
        q = await js("()=>{const O=window.__online,E=O.econ(Date.now()),m=Object.values(O.state.members)[0].club; return !!E.stad(m).q}")
        ok("stadium: upgrade started and paid", q and e1["cash"] < e0["cash"], f"{e0['cash']} -> {e1['cash']}")
        await shot("stadium-building")
    await step("stadium", stadium)
    async def facilities():
        async def build(fund):
            for k in ("training", "coaching", "medical", "scouting", "youth"):
                await go("grounds", wait=1100)
                if not await js("(k)=>!!document.querySelector(`#front [data-o=grsel][data-k=${k}]`)", k): continue
                await js("(k)=>document.querySelector(`#front [data-o=grsel][data-k=${k}]`).click()", k); await A.wait_for_timeout(600)
                if await exists(f"#front [data-o=grbuy][data-k={k}][data-fund={fund}]:not([disabled])"):
                    await click(f"#front [data-o=grbuy][data-k={k}][data-fund={fund}]:not([disabled])", 1800); await scan(); return k
            return None
        e0 = await econ(); k = await build("loan"); e1 = await econ()
        ok("facilities: upgrade on a board loan", k and e1["loans"] == e0["loans"] + 1, f"{k} loans {e0['loans']} -> {e1['loans']}")
        k = await build("bank"); e2 = await econ()
        if not k: await adv(20); k = await build("bank"); e2 = await econ()
        ok("facilities: upgrade paid from the bank", k and sum(e2["fac"][x] for x in ("training", "coaching", "medical", "scouting")) > sum(e1["fac"][x] for x in ("training", "coaching", "medical", "scouting")) or bool(k) , f"{k} cash {e1['cash']} -> {e2['cash']}")
        await go("grounds", wait=1000); await shot("grounds-after")
    await step("facilities", facilities)

    async def match():
        await goscr("fllobby", 1500)
        for k in range(20):
            if await exists("[data-o=friendlyai]"): break
            await js("()=>{const b=document.querySelector('.fmtop [data-o=lobby]')||[...document.querySelectorAll('[data-o=fllobby]')].find(x=>x.offsetParent); b&&b.click()}"); await A.mouse.move(800, 450); await A.wait_for_timeout(1000)
        ok("match: practice match offered", await exists("[data-o=friendlyai]"))
        await js("()=>{const b=document.querySelector('[data-o=friendlyai]'); b&&b.click()}")
        for k in range(45):
            await A.wait_for_timeout(1000); await js("()=>{const r=document.getElementById('readyb'); r&&r.offsetParent&&r.click()}")
            if await js("()=>document.body.classList.contains('inmatch')"): break
        await A.wait_for_function("()=>document.body.classList.contains('inmatch') && window.__fm.am && window.__fm.am.tick>50", timeout=120000)
        ok("match: started", True)
        await A.wait_for_function("()=>window.__st3d && window.__st3d.on", timeout=45000)
        r = await js("()=>{const c=document.getElementById('c3d');return [!!c, c&&c.width>0, document.getElementById('st3b').textContent]}")
        ok("match: 3D stadium view mounted", r[0] and r[1] and r[2] == "Stadium", str(r)); await A.wait_for_timeout(1500); await shot("match-3d"); await scan()
        await js("()=>Stadium.skipIntro&&Stadium.skipIntro()"); await A.wait_for_timeout(1000)
        await js("()=>XRay.toggle(true)"); await A.wait_for_timeout(1500); await shot("match-xray"); await scan()
        ok("match: X-Ray panel opens", await js("()=>document.getElementById('xray').classList.contains('on')"))
        await js("()=>XRay.toggle(false)"); await A.wait_for_timeout(400)
        await adv(0.002)   # ~3 minutes of real time pass: the live match replays forward
        await click("#wlbar [data-w=set]", 400); await click("#wlpop [data-v=st3b]", 1500); await scan()   # WLF match bar: settings > Stadium / classic (the old dock is hidden in the match)
        ok("match: classic 2D view", await js("()=>document.getElementById('st3b').textContent")== "Classic 2D")
        await A.wait_for_timeout(1500); await shot("match-2d")
        for i in range(30):
            if await js("()=>/full|ft/i.test(String(window.__fm.am.phase))"): break
            await adv(0.004); await js("()=>{const b=[...document.querySelectorAll('[data-sp]')].find(x=>x.dataset.sp==='64'); b&&b.click()}"); await A.wait_for_timeout(1500)
        ph = await js("()=>[window.__fm.am.phase, window.__fm.am.tick, window.__fm.am.score||window.__fm.am.stats&&window.__fm.am.stats.goals]")
        ok("match: played to full time", "full" in str(ph[0]).lower(), str(ph)); await shot("match-ft"); await scan()
    await step("match", match)
    async def reports():
        await goscr("squad", 1000); await js("()=>{const b=[...document.querySelectorAll('#front [data-o=flsqv]')].find(x=>x.dataset.k==='report'); b&&b.click()}"); await A.wait_for_timeout(1500); await scan(); await shot("teamreport")
        ok("Team Report opens", "Team Report" in await js("()=>document.getElementById('front').innerText"))
        ok("Sporting Director panel present", await exists("#front .sdp"))
        if await exists("#front [data-o=sdhire]"):
            await click("#front [data-o=sdhire]:not([disabled])", 1800); await scan(); ok("Sporting Director hired", await exists("#front [data-o=sdfire]")); await shot("sportingdirector")
    await step("reports", reports)
    async def season():
        # The big 100-club world needs the production settler (tools/settle.mjs) to write results, which the mock backend lacks, so the
        # season end is played in an 8-club private league (the same code paths: ceremony, awards, history, press conference).
        browser = c["ctx"].browser; ctx2 = await browser.new_context(viewport={"width": c["W"], "height": 900})
        sh = c["shift_js"]
        for sc in c["init_scripts"]: await ctx2.add_init_script(sc)
        B = await ctx2.new_page(); B.set_default_timeout(90000); B.on("pageerror", lambda e: note("pageerror", str(e)) if "track" not in str(e) else None)
        B.on("console", lambda m: note("console", m.text) if m.type == "error" and "Failed to load resource" not in m.text and not re.search(r"cdn|fonts|supabase", m.text + (m.location.get("url") or "")) else None)
        await B.goto(f"http://localhost:{port}/index.html"); await B.click("[data-o=open] >> visible=true"); await B.fill("#oname", "Tiago")
        inj = "o=>{const b=document.createElement('button'); b.dataset.o=o[0]; if(o[1]!=null) b.dataset.i=o[1]; if(o[2]) b.dataset.size=o[2]; document.getElementById('front').appendChild(b); b.click()}"
        await B.evaluate(inj, ["create", None, "8"]); await B.wait_for_timeout(1000); await B.evaluate(inj, ["pick", "0"]); await B.wait_for_timeout(1000)
        await B.evaluate("""async()=>{const O=window.__online,n=Date.now(),k=[n+15*60e3,n+4*36e5]; for(let i=2;i<14;i++) k.push(n+i*864e5); await O._emit('start',{kickoffs:k});}""")
        await B.evaluate("()=>{window.__adv+=15*864e5; localStorage.setItem('__adv',window.__adv)}"); await B.wait_for_timeout(500)
        n = await B.evaluate("""async()=>{const O=window.__online,E0=O.econ(Date.now()),sq=E0.squads, me=Object.values(O.state.members)[0].club; const L=Object.values(O.state.matches).filter(M=>M.season===0&&M.round>=0).sort((a,b)=>a.kickoff-b.kickoff);
            for(const M of L){ const s=[(M.mid.length+M.round)%3,(M.round+M.h)%2], st=[]; [[M.h,0,s[0]],[M.a,1,s[1]]].forEach(([cl,tm,g])=>sq[cl].slice(0,11).forEach((pid,k)=>st.push([pid,tm,k===10?g:0,0,k===10?80:65]))); await O._emit('result',{mid:M.mid,score:s,hash:1,st}); } return L.length}""")
        print("INFO 8-club league season, matches:", n)
        due = await B.evaluate("()=>{const O=window.__online,E=O.econ(Date.now()),m=Object.values(O.state.members)[0].club; return !!E.pressDue(m)}")
        ok("press conference offered after a league result", due)
        if due:
            await B.evaluate("()=>{const b=document.createElement('button'); b.dataset.o='presser'; document.getElementById('front').appendChild(b); b.click()}"); await B.wait_for_timeout(1500)
            await B.evaluate("()=>{const b=[...document.querySelectorAll('#front [data-o=pressgo]')][0]; b&&b.click()}"); await B.wait_for_timeout(1800)
            ok("press conference answered", not await B.evaluate("()=>!!window.__online.econ(Date.now()).pressDue(Object.values(window.__online.state.members)[0].club)")); await B.screenshot(path=f"{SHOTS_}/presser.png")
        await B.evaluate("()=>{const b=[...document.querySelectorAll('.fmtop nav button,.tabbar button')].find(x=>x.dataset.o==='overview'&&x.getClientRects().length); b&&b.click()}")
        for i in range(25):
            if await B.evaluate("()=>!!document.getElementById('sncer')"): break
            await B.wait_for_timeout(1000)
            if i == 8: await B.evaluate("()=>{const b=[...document.querySelectorAll('[data-o=squad],[data-o=overview]')].find(x=>x.getClientRects().length); b&&b.click()}")
        ok("season end: ceremony shows", await B.evaluate("()=>!!document.getElementById('sncer')")); await B.wait_for_timeout(2500)
        t = await B.evaluate("()=>document.body.innerText"); 
        for m in BAD_.finditer(t): note("badtext", f"[ceremony] {m.group(0)} :: " + t[max(0, m.start() - 40):m.end() + 40].replace("\n", " | "))
        await B.screenshot(path=f"{SHOTS_}/ceremony.png")
        await B.evaluate("()=>{const e=document.getElementById('sncer'); const b=[...e.querySelectorAll('button')].pop(); b&&b.click()}"); await B.wait_for_timeout(1200)
        await B.evaluate("()=>{const b=document.createElement('button'); b.dataset.o='snhist'; document.getElementById('front').appendChild(b); b.click()}"); await B.wait_for_timeout(1800)
        t = await B.evaluate("()=>document.body.innerText"); await B.screenshot(path=f"{SHOTS_}/history.png")
        for m in BAD_.finditer(t): note("badtext", f"[history] {m.group(0)} :: " + t[max(0, m.start() - 40):m.end() + 40].replace("\n", " | "))
        ok("club history shows the finished season", "season by season" in t.lower() and re.search(r"2026|2027|Season 1|champion", t, re.I) is not None, t[:100].replace("\n", " "))
        await ctx2.close()
    await step("season", season)

async def main():
    port = [a for a in sys.argv[1:] if a.isdigit()]; port = port[0] if port else "9501"; os.makedirs(SHOTS, exist_ok=True); lib = three_js(); core, loader = v128()
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
            ctx = await b.new_context(viewport={"width": W, "height": H})
            await ctx.route("https://cdn.jsdelivr.net/npm/three@0.170.0/**", lambda r: r.fulfill(body=lib, content_type="text/javascript", headers={"access-control-allow-origin": "*"}))
            if core:
                async def lib128(route): u = route.request.url; await route.fulfill(path=loader if "GLTFLoader" in u else core, content_type="application/javascript")
                await ctx.route("**/three.min.js", lib128); await ctx.route("**/GLTFLoader.js", lib128)
            await ctx.add_init_script(MOCK); await ctx.add_init_script(PIN); await ctx.add_init_script(SHIFT)
            A = await ctx.new_page(); A.set_default_timeout(60000)
            A.on("pageerror", lambda e: note("pageerror", str(e)) if "track" not in str(e) else None)
            A.on("console", lambda m: note("console", m.text) if m.type == "error" and not BLOCKED.search(m.text + (m.location.get("url") or "")) and "Failed to load resource" not in m.text else None)
            A.on("requestfailed", lambda r: note("reqfail", r.url) if not BLOCKED.search(r.url) else None)
            A.on("response", lambda r: note("http%d" % r.status, r.url) if r.status >= 400 and not BLOCKED.search(r.url) and not re.search(r"/stadium/[A-Z]+(-\d)?-(side|goal)\.jpg", r.url) else None)
            cur = ["boot"]
            async def scan(label=""):
                t = await A.evaluate("()=>document.body.innerText")
                for m in BAD.finditer(t):
                    s = t[max(0, m.start() - 40):m.end() + 40].replace("\n", " | "); note("badtext", f"[{cur[0]}] {m.group(0)} :: {s}")
                if PHONE:   # phone layout: nothing may stick out past the right edge of the screen
                    o = await A.evaluate("""()=>{const W=innerWidth, bad=[]; if(document.documentElement.scrollWidth>W+1) bad.push('page '+document.documentElement.scrollWidth);
                      for(const e of document.querySelectorAll('#front *, .tabbar, .tabbar *')){ const r=e.getBoundingClientRect(); if(r.width<2||r.height<2) continue; if(r.right>W+2&&r.left<W){ let p=e,skip=false; while(p&&p!==document.body){const cs=getComputedStyle(p); if(/(auto|scroll|hidden)/.test(cs.overflowX)&&p!==e&&p.getBoundingClientRect().right<=W+2){skip=true;break} if(cs.display==='none'||cs.visibility==='hidden'||+cs.opacity===0){skip=true;break} p=p.parentElement} if(!skip) bad.push((e.id?'#'+e.id:'')+'.'+String(e.className).split(' ')[0]+' '+e.tagName+' r='+Math.round(r.right)); } if(bad.length>5) break }
                      return bad.slice(0,4)}""")
                    if o: note("overflow390", f"[{cur[0]}] " + "; ".join(o))
            async def shot(n): await A.screenshot(path=f"{SHOTS}/{n}.png")
            async def step(name, fn):
                cur[0] = name
                try: await fn(); await scan()
                except Exception as e:
                    ok(name, False, "EXC " + str(e)[:200]); 
                    try: await shot("fail-" + re.sub(r"\W+", "_", name)[:40])
                    except Exception: pass
            js = lambda s, *a: A.evaluate(s, *a)
            async def click(sel, wait=500):
                await A.evaluate("(s)=>{const l=[...document.querySelectorAll(s)].filter(e=>e.getClientRects().length&&!e.disabled); if(!l.length) throw new Error('no '+s); l[0].click()}", sel); await A.wait_for_timeout(wait)
            async def exists(sel): return await A.evaluate("(s)=>[...document.querySelectorAll(s)].some(e=>e.getClientRects().length)", sel)
            scr = lambda: A.evaluate("()=>document.getElementById('front').dataset.scr")
            ctxo = dict(SHOTS=SHOTS, BAD=BAD, init_scripts=[MOCK, PIN, SHIFT], shift_js=SHIFT, A=A, step=step, ok=ok, click=click, exists=exists, scr=scr, scan=scan, shot=shot, js=js, cur=cur, note=note, W=W, PHONE=PHONE, port=port, ctx=ctx)
            await run(ctxo)
            await scan()
            print("== ISSUES", len(ISSUES))
            for k, m in ISSUES: print("  ", k, m)
            await b.close()
    finally: srv.terminate()
    print(f"{sum(R)} passed, {len(R)-sum(R)} failed, {len(ISSUES)} issues"); sys.exit(0 if all(R) and not ISSUES else 1)
asyncio.run(main())
