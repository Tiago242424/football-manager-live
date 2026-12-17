# Live trade simulation: two human managers (Tiago, Miguel) negotiate a striker in a DM thread: chat, Buy offer, counter, counter, accept.
# MOCK backend, two pages sharing one browser context (the mock db lives in localStorage). Default clock 17 Dec 2026 13:00 UTC (live today, before the 21 Dec economy gate); --gate runs 22 Dec.
# Writes PNG frames and an MP4 (caption bar = who acts) to shots/trade-sim/. Ports 9891-9895 (first free one is used).  Usage: python3 tests/trade_sim_test.py [port]
import re, asyncio, subprocess, time, sys, os, json, socket
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
GATE = "--gate" in sys.argv   # --gate: clock 22 Dec (after the 21 Dec economy gate: 12% levy and the between-managers minimum fee)
SHIFT = "(()=>{const d=Date.now,k=Date.UTC(2026,11,%d,%d,0)-%d; window.__adv=0; Date.now=()=>d()+k+window.__adv;})();" % ((22, 12, int(time.time() * 1000)) if GATE else (17, 13, int(time.time() * 1000)))
OUT = os.path.join(ROOT, "shots", "trade-sim-gate" if GATE else "trade-sim"); MP4 = os.path.join(OUT, "trade-tiago-miguel.mp4")
from playwright.async_api import async_playwright
R = []; FR = []; NOTES = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
E = "const O=window.__online,E=O.econ(Date.now()),W=O._world().clubs.map(x=>x.name),A=W.indexOf('Atlético Ribeira'),B=W.indexOf('Sporting Douro');"
STATE = "a=>{%s const D=Object.values(E.mk.deals).find(D=>D.pid===a); return {st:D&&D.status,why:D&&D.why,owner:E.owner[a]===A?'T':E.owner[a]===B?'M':'?',cA:E.cash[A],cB:E.cash[B],fee:D&&D.terms.fee,so:D&&D.terms.sellon,wage:D&&D.terms.wage,hist:D&&D.hist.map(h=>h.act),inA:E.squads[A].includes(a),inB:E.squads[B].includes(a),feed:E.mk.feed.filter(f=>f.pid===a).length,log:E.log.filter(x=>x.pid===a&&x.kind==='deal').map(x=>[x.price,x.wage,x.from===B,x.to===A]),led:(E.ledger||[]).filter(x=>(x.club===A||x.club===B)&&(x.kind==='transfer'||x.kind==='loan'||x.kind==='sellon'||x.kind==='signing'||String(x.why).includes(E.players[a].name))).map(x=>[x.club===A?'T':'M',x.amt,x.why,x.kind])}}" % E
def free_port():
    for p in (9891, 9892, 9893, 9894, 9895):
        s = socket.socket()
        try: s.bind(("127.0.0.1", p)); s.close(); return str(p)
        except OSError: s.close()
    raise SystemExit("no free port 9891-9895")
async def main():
    port = next((a for a in sys.argv[1:] if a.isdigit()), None) or free_port(); os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith(".png"): os.remove(os.path.join(OUT, f))
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1470, "height": 900}); errs = []
            for s in (MOCK, PIN, SHIFT): await ctx.add_init_script(s)
            async def page():
                pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e))); pg.set_default_timeout(60000); return pg
            PT = await page(); PM = await page(); url = f"http://localhost:{port}/index.html"
            async def shot(pg, who, cap, name):
                fn = f"{len(FR) + 1:02d}-{name}.png"; await pg.wait_for_timeout(350); await pg.screenshot(path=os.path.join(OUT, fn)); FR.append((fn, who, cap)); print("  shot", fn, flush=True)
            async def say(pg, text, to=None):   # type like a person, then send
                await pg.click("#mkdmin"); await pg.wait_for_timeout(300 + 40 * len(text)); await pg.fill("#mkdmin", text); await pg.wait_for_timeout(500);   # fill, not type: real keystrokes are eaten by the global match hotkeys (space, s, n, 1-3), see the report
                await pg.click("[data-o=mkdmsend]"); await pg.wait_for_timeout(1400)
            async def setfee(pg, v):   # the picker re-renders on background events and drops an unsent fee back to its prefill (see report); re-assert it before sending
                for _ in range(4):
                    await pg.fill("#mkpkfee", str(v)); await pg.wait_for_timeout(250)
                    if await pg.input_value("#mkpkfee") == str(v): return True
                return False
            go = lambda pg, o, ds: pg.evaluate("a=>window.FMMk.click(a[0],{dataset:a[1],disabled:false})", [o, ds])
            for pg, n, cn in ((PT, "Tiago", "Atlético Ribeira"), (PM, "Miguel", "Sporting Douro")):
                await pg.goto(url); await pg.click("[data-o=open] >> visible=true"); await pg.fill("#oname", n); await pg.click("[data-o=play] >> visible=true"); await pg.wait_for_timeout(2500)
                await pg.fill("#lbcname", cn); await pg.click("[data-o=mkclub]"); await pg.wait_for_function(f"()=>window.__online._world().clubs.some(x=>x.name==='{cn}')", timeout=20000)
            for pg in (PT, PM):   # dismiss the 'your starting squad' reveal
                try:
                    await pg.wait_for_selector("#rvl", timeout=6000); await pg.click("#rvl [data-rv=skip]"); await pg.wait_for_timeout(800)
                    if await pg.locator("#rvl [data-rv=done]").count(): await pg.click("#rvl [data-rv=done]")
                    await pg.wait_for_selector("#rvl", state="detached", timeout=8000)
                except Exception: pass
            await PT.wait_for_timeout(1500)
            uT = await PT.evaluate("()=>sessionStorage.getItem('fml-uid')"); uM = await PM.evaluate("()=>sessionStorage.getItem('fml-uid')")
            # ---- 1. DM chat ----
            await go(PT, "mkdm", {"u": uM}); await PT.wait_for_timeout(800); await go(PM, "mkdm", {"u": uT}); await PM.wait_for_timeout(500)
            await PT.wait_for_timeout(1800); await say(PT, "Miguel, are you selling your striker? I need goals.")
            await PM.wait_for_timeout(1500)
            await shot(PT, "Tiago", "Tiago opens a DM: are you selling your striker?", "dm-tiago-asks")
            await PM.wait_for_timeout(2200); await say(PM, "Depends. What are you offering?")
            await PT.wait_for_timeout(1200)
            seen = await PT.evaluate("()=>document.querySelector('.mkmsgs').innerText"); seenM = await PM.evaluate("()=>document.querySelector('.mkmsgs').innerText")
            ok("1 DM exchange shows on both devices", "are you selling your striker" in seen and "What are you offering" in seen and "are you selling your striker" in seenM and "What are you offering" in seenM)
            await shot(PM, "Miguel", "Miguel answers: Depends. What are you offering?", "dm-miguel-replies")
            # ---- 2. + Transfer, best ST, Buy offer just below fair ----
            await PT.wait_for_timeout(1800); await PT.click("[data-o=mkpick]"); await PT.wait_for_timeout(700)
            pid = await PT.evaluate(f"()=>{{{E} const ST=['ST','CF','FW','SS'], L=E.squads[B].filter(i=>ST.includes(E.players[i].pos)); const l=(L.length?L:E.squads[B].filter(i=>E.players[i].pos.match(/F|S/))); return l.sort((x,y)=>window.Career.ovr(E.players[y])-window.Career.ovr(E.players[x]))[0]}}")
            info = await PT.evaluate(f"a=>{{{E} const p=E.players[a]; return [p.name,p.pos,window.Career.ovr(p),window.Career.fair(p), E.cash[A], E.cash[B]]}}", pid); name, pos, ovr, F, cA0, cB0 = info
            print("  target", name, pos, round(ovr, 1), F, "cash T/M", cA0, cB0, flush=True)
            await PT.click("[data-o=mkpkpos][data-k=ATT]"); await PT.wait_for_timeout(500)
            ok("2a picker lists Miguel's striker", await PT.locator(f".mkpc [data-pid='{pid}']").count() == 1, f"{name} {pos}")
            await PT.click(f".mkpc [data-pid='{pid}']"); await PT.wait_for_timeout(900)
            fee1 = max(F["lo"], int(round(F["fee"] * 0.9 / 10000) * 10000)); fee1 = min(fee1, F["fee"] - 10000) if F["fee"] - 10000 >= F["lo"] else fee1
            await setfee(PT, fee1); await PT.wait_for_timeout(900)
            await shot(PT, "Tiago", f"+ Transfer: Buy {name} ({pos}) at {fee1:,} (fair {F['fee']:,})", "picker-tiago-offer")
            if GATE:   # 21 Dec rule: an offer below the market fee is blocked before it can be posted
                blocked = await PT.eval_on_selector("[data-o=mkpksend]", "b => b.disabled")
                ok("2g below-minimum offer is blocked before posting", blocked, f"fee1={fee1} fair={F['fee']}")
                fee1 = F["fee"]; await setfee(PT, fee1); await PT.wait_for_timeout(900)
            await setfee(PT, fee1); await PT.click("[data-o=mkpksend]"); await PT.wait_for_timeout(1500)
            D = await PT.evaluate(f"a=>{{{E} const D=Object.values(E.mk.deals).find(D=>D.pid===a&&D.status==='open'); return D&&[D.chat,D.buyer===A,D.seller===B,D.terms.fee,D.terms.sellon]}}", pid)
            ok("2 Buy offer posted as a chat deal, below fair value", D and D[0] == 1 and D[1] and D[2] and D[3] == fee1 and (fee1 <= F["fee"] if GATE else fee1 < F["fee"]), f"{D} fair={F['fee']}")
            await shot(PT, "Tiago", "Deal card posted in the thread", "dealcard-tiago-sent")
            # ---- 3. Miguel sees the card, writes, counters at fair + sell-on ----
            await PM.wait_for_timeout(2500)
            ok("3a Miguel sees Accept / Counter on the card", await PM.locator(".mkchat.turn [data-o=mkacc]").count() == 1 and await PM.locator(".mkchat.turn [data-o=mkctr]").count() == 1)
            await shot(PM, "Miguel", "Miguel sees the deal card with Accept / Counter / Decline", "dealcard-miguel-sees")
            await PM.wait_for_timeout(2500); await say(PM, "Too low, he's my top scorer")
            await PM.click(".mkchat.turn [data-o=mkctr]"); await PM.wait_for_timeout(900)
            fee2 = int(round(F["fee"] * (1.2 if GATE else 1.0) / 10000) * 10000)   # --gate: the 21 Dec rule refuses any fee below his market fee between managers, so the ask goes higher and halfway still clears it; await setfee(PM, fee2); await PM.wait_for_timeout(900)
            await shot(PM, "Miguel", f"Miguel counters at {fee2:,} (fair {F['fee']:,}) (+ default 10% sell-on)", "counter-miguel-picker")
            await setfee(PM, fee2); await PM.click("[data-o=mkpksend]"); await PM.wait_for_timeout(1500)
            D = await PT.evaluate(f"a=>{{{E} const D=Object.values(E.mk.deals).find(D=>D.pid===a&&D.status==='open'); return D&&[D.by===B,D.terms.fee,D.terms.sellon,D.hist.length]}}", pid)
            if not (D and D[1] == fee2): print("  DBG counter refused:", await PM.evaluate(f"()=>{{{E} return [JSON.stringify(E.mk.notes), document.body.innerText.match(/Refused[^\\n]*/g)]}}"), await PM.evaluate("()=>document.querySelector('.mkmsgs').innerText.slice(-400)"), flush=True)
            ok("3 Miguel's counter at fair value with a sell-on lands on Tiago's device", D and D[0] and D[1] == fee2 and D[2] >= 1, str(D))
            # ---- 4. Tiago: meet me halfway ----
            await PT.wait_for_timeout(2200)
            await shot(PT, "Tiago", "Tiago sees Miguel's message and counter", "counter-tiago-sees")
            await PT.wait_for_timeout(1800); await say(PT, "Meet me halfway?")
            await PT.click(".mkchat.turn [data-o=mkctr]"); await PT.wait_for_timeout(900)
            fee3 = int(round((fee1 + fee2) / 2 / 10000) * 10000); await setfee(PT, fee3); await PT.wait_for_timeout(900)
            await shot(PT, "Tiago", f"Tiago counters halfway: {fee3:,}", "counter-tiago-halfway")
            await setfee(PT, fee3); await PT.click("[data-o=mkpksend]"); await PT.wait_for_timeout(1500)
            D = await PM.evaluate(f"a=>{{{E} const D=Object.values(E.mk.deals).find(D=>D.pid===a&&D.status==='open'); return D&&[D.by===A,D.terms.fee,D.hist.length]}}", pid)
            ok("4 halfway counter lands on Miguel's device", D and D[0] and D[1] == fee3 and D[2] == 3 and fee1 < fee3 < fee2, f"{D} {fee1}<{fee3}<{fee2}")
            # ---- 5. Miguel accepts ----
            await PM.wait_for_timeout(2500); await shot(PM, "Miguel", "Miguel sees the halfway counter", "halfway-miguel-sees")
            await PM.wait_for_timeout(2000); await PM.click(".mkchat.turn [data-o=mkacc]"); await PM.wait_for_timeout(2200)
            sT = await PT.evaluate(STATE, pid); sM = await PM.evaluate(STATE, pid)
            ok("5 Miguel accepts: deal done at the halfway fee", sM["st"] == "done" and sM["fee"] == fee3, f"{sM['st']} {sM['why']}")
            await shot(PM, "Miguel", "Miguel accepts: deal done", "accepted-miguel")
            # ---- 6. verify both devices ----
            levy = round(fee3 * 0.12) if GATE else 0; sell = 0
            ok("6a player moved to Tiago's squad (both devices)", sT["owner"] == sM["owner"] == "T" and sT["inA"] and not sT["inB"], f"{sT['owner']} {sM['owner']}")
            dT, dM = sT["cA"] - cA0, sT["cB"] - cB0
            ok("6b Tiago's cash fell by the fee", dT == -fee3, f"{cA0:,} -> {sT['cA']:,} ({dT:,})")
            ok("6c Miguel's cash rose by fee minus 12% levy", dM == fee3 - levy - sell, f"{cB0:,} -> {sT['cB']:,} ({dM:,}; levy {levy:,})")
            ok("6d both devices agree on cash, owner and deal state", {k: sT[k] for k in ("owner", "cA", "cB", "st", "fee", "led")} == {k: sM[k] for k in ("owner", "cA", "cB", "st", "fee", "led")})
            ok("6e transfer log line (E.log kind=deal) exists with the fee", len(sT["log"]) == 1 and sT["log"][0][0] == fee3, str(sT["log"]))
            ok("6e2 finance ledger (E.ledger) has a fee line for both clubs", len(sT["led"]) >= 2, f"{len(sT['led'])} lines: {sT['led']}")
            print("  ledger lines:", sT["led"], flush=True)
            await PT.wait_for_timeout(500); await go(PT, "mkdm", {"u": uM}); await PT.wait_for_timeout(900)
            hist = await PT.evaluate("()=>[document.querySelectorAll('.mkmsgs .mksys').length, document.querySelectorAll('.mkchat.st-done').length, document.querySelector('.mkmsgs').innerText]")
            await go(PM, "mkdm", {"u": uT}); await PM.wait_for_timeout(900)
            histM = await PM.evaluate("()=>[document.querySelectorAll('.mkmsgs .mksys').length, document.querySelectorAll('.mkchat.st-done').length]")
            ok("6f deal history in the thread on both devices", hist[0] >= 3 and hist[1] == 1 and histM[0] >= 3 and histM[1] == 1, f"{hist[:2]} {histM}")
            await PT.evaluate("()=>{const m=document.querySelector('.mkmsgs'); m&&(m.scrollTop=0)"+"}"); await shot(PT, "Tiago", "Tiago's thread: the full history, deal done", "thread-tiago-done")
            await shot(PM, "Miguel", "Miguel's thread: the same history", "thread-miguel-done")
            # done-deals feed
            for pg, who in ((PT, "Tiago"), (PM, "Miguel")):
                await go(pg, "mktab", {"k": "feed"}); await pg.wait_for_timeout(700)
            fT = await PT.evaluate("()=>document.querySelector('.mkpanel').innerText"); fM = await PM.evaluate("()=>document.querySelector('.mkpanel').innerText")
            ok("6g Done deals feed lists the transfer on both devices", name in fT and name in fM and "Atlético Ribeira" in fT, fT[:90].replace("\n", " "))
            await shot(PT, "Tiago", "Done deals feed (Tiago)", "feed-tiago"); await shot(PM, "Miguel", "Done deals feed (Miguel)", "feed-miguel")
            # news: league lobby market room 'transfer wire' and the home news
            wire = {}
            for pg, who in ((PT, "Tiago"), (PM, "Miguel")):
                try:
                    await pg.click(".fldock", timeout=4000); await pg.wait_for_timeout(500); await pg.click("[data-o=flroom][data-k=market]"); await pg.wait_for_timeout(900)
                    wire[who] = await pg.evaluate("()=>[...document.querySelectorAll('.flm.sys')].map(x=>x.innerText).join(' | ')")
                    await shot(pg, who, f"Market place room: transfer wire ({who})", f"wire-{who.lower()}")
                except Exception as e: wire[who] = "ERR " + str(e)[:80]
            ok("6h transfer wire (news) posts the signing on both devices", all(name in wire.get(w, "") and "Atlético Ribeira sign" in wire.get(w, "") for w in ("Tiago", "Miguel")), json.dumps(wire)[:200])
            hn = {}
            for pg, who in ((PT, "Tiago"), (PM, "Miguel")):
                try:
                    await pg.locator("button:visible", has_text=re.compile("^\\s*Home\\s*$", re.I)).first.click(timeout=4000); await pg.wait_for_timeout(1500)
                    hn[who] = await pg.evaluate("()=>[...document.querySelectorAll('.mnnews')].map(x=>x.innerText).join(' | ')+' || TICKER '+[...document.querySelectorAll('.ticker span')].map(x=>x.innerText).slice(0,6).join(' | ')")
                    await pg.evaluate("()=>{const n=document.querySelector('.mnnews'); n&&n.scrollIntoView({block:'center'})}"); await pg.wait_for_timeout(500)
                    await shot(pg, who, f"Home news ({who})", f"home-{who.lower()}")
                except Exception as e: hn[who] = "ERR " + str(e)[:80]
            ok("6i home news panel and ticker carry the transfer on both devices", all(name in hn.get(w, "").split("|| TICKER")[0] and "DEAL" in hn.get(w, "") for w in ("Tiago", "Miguel")), json.dumps(hn)[:240])
            errs2 = [e for e in errs if "track is not a function" not in e]; ok("no page errors", not errs2, "; ".join(errs2[:3]))
            print("SUMMARY", json.dumps({"player": name, "pos": pos, "fair": F["fee"], "offer": fee1, "counter": fee2, "agreed": fee3, "levy": levy, "cashT": [cA0, sT["cA"]], "cashM": [cB0, sT["cB"]], "ledger": sT["led"]}), flush=True)
            await b.close()
    finally: srv.kill()
    # ---- MP4: caption bar showing who acts ----
    from PIL import Image, ImageDraw, ImageFont
    fnt = None
    for fp in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf"):
        if os.path.exists(fp): fnt = ImageFont.truetype(fp, 26); break
    fnt = fnt or ImageFont.load_default(); lst = []
    for i, (fn, who, cap) in enumerate(FR):
        im = Image.open(os.path.join(OUT, fn)).convert("RGB"); bar = Image.new("RGB", (im.width, 64), (14, 18, 24)); d = ImageDraw.Draw(bar)
        col = (46, 160, 90) if who == "Tiago" else (60, 120, 220); d.rectangle([0, 0, 190, 64], fill=col); d.text((18, 16), who.upper(), fill="white", font=fnt); d.text((212, 16), f"{i + 1}/{len(FR)}  {cap}", fill=(235, 238, 242), font=fnt)
        c = Image.new("RGB", (im.width, im.height + 64)); c.paste(im, (0, 0)); c.paste(bar, (0, im.height)); c = c.crop((0, 0, c.width - c.width % 2, c.height - c.height % 2)); cf = os.path.join("/tmp", f"tsim_{i:02d}.png"); c.save(cf); lst.append(cf)
    with open("/tmp/tsim_list.txt", "w") as f:
        for cf in lst: f.write(f"file '{cf}'\nduration 2.6\n")
        f.write(f"file '{lst[-1]}'\n")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", "/tmp/tsim_list.txt", "-vf", "fps=25,format=yuv420p", "-c:v", "libx264", MP4], check=True)
    print("MP4", MP4, os.path.getsize(MP4), "bytes,", len(FR), "frames")
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
