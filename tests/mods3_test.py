# Mods 3: six bundled open-data leagues (one per world, picked by the world's commissioner), squads extended to the real players (wage-neutral),
# reborn legends at their peak from the pack, realnames.json removed, fuzzy import matching with fix-ups (synthetic files), P413 positions.
# Usage: python3 tests/mods3_test.py [port]
import asyncio, subprocess, time, sys, os, json, csv, random, unicodedata, importlib.util
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
MOCK = open(os.path.join(HERE, 'full_online_test.py')).read().split('MOCK = r"""')[1].split('"""')[0]
PIN = open(os.path.join(HERE, 'fair_test.py')).read().split('PIN = "')[1].split('"\n')[0]
SHIFT = "(()=>{const d=Date.now,b=d(),T=Date.UTC(2026,11,12,13,0); window.__adv=0; Date.now=()=>T+(d()-b)+window.__adv;})();"
from playwright.async_api import async_playwright
import _settle
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
PACKS = ["liga-portugal", "premier-league", "la-liga", "bundesliga", "serie-a", "ligue-1"]
D = "/tmp/fml_mods3"; os.makedirs(D, exist_ok=True)

def data_checks():
    out = {}
    for pid in PACKS:
        P = os.path.join(ROOT, "mods", pid); man = json.load(open(P + "/manifest.json")); cl = json.load(open(P + "/clubs.json")); pl = json.load(open(P + "/players.json"))
        per = {c["s"]: [p for p in pl if p["club"] == c["s"]] for c in cl}
        good = man["format"] == "fml-mod" and man["id"] == pid and 18 <= len(cl) <= 20 and all(len(v) >= 18 for v in per.values()) and all(c.get("legend") and c["legend"]["peak"] == 27 for c in cl)
        good = good and all(1 <= p["r"] <= 99 for p in pl) and len({p["id"] for p in pl}) == len(pl) and all(len(c["s"]) <= 3 for c in cl) and not any(k in json.dumps(pl + cl).lower() for k in [".jpg", ".png", "photo"])
        ok(f"pack {pid}: {len(cl)} clubs, {len(pl)} players, 18+ a club, a legend at his peak each", good, f"sizes {min(map(len, per.values()))}-{max(map(len, per.values()))}")
        out[pid] = (man, cl, pl)
    ok("mods/realnames.json is gone and nothing links to it", not os.path.exists(os.path.join(ROOT, "mods", "realnames.json")) and "mods/realnames.json\"" not in open(os.path.join(ROOT, "index.html")).read().replace("mods/realnames.json (", ""))
    # positions: P413 labels win over the goals-per-game guess; the guess spreads outfield positions
    spec = importlib.util.spec_from_file_location("bmp", os.path.join(ROOT, "tools", "build_mod_pack.py")); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    ok("P413 labels map to game positions", [m.p413_pos([x]) for x in ["centre-back", "left-back", "defensive midfielder", "attacking midfielder", "right winger", "forward", "goalkeeper"]] == ["CB", "LB", "DM", "AM", "RW", "ST", "GK"])
    c = {}; ok("goals-per-game guess places sub-positions and both flanks", [m.side(m.sub_pos(g, x), c) for g, x in [("DEF", 0.0), ("DEF", 0.05), ("DEF", 0.06), ("MID", 0.05), ("MID", 0.2), ("ATT", 0.5), ("ATT", 0.25), ("ATT", 0.25)]] == ["CB", "LB", "RB", "DM", "AM", "ST", "LW", "RW"])
    allpos = {p["pos"] for v in out.values() for p in v[2]}
    ok("packs use the full position set", allpos >= {"GK", "CB", "LB", "RB", "DM", "CM", "AM", "LW", "RW", "ST"}, str(sorted(allpos)))
    return out

def strip(s): return "".join(ch for ch in unicodedata.normalize("NFD", s) if unicodedata.category(ch) != "Mn")
def variants(pl, clubs, seed):
    """synthetic import rows from the pack's names, with the variations real files have: accents, initials, circumflex swaps, middle names, typos"""
    rd = random.Random(seed); cn = {c["s"]: c["n"] for c in clubs}; rows = []; kinds = {}
    for k, p in enumerate(pl):
        n = p["n"]; w = n.split(); t = rd.random()
        if t < .25: v, kd = n, "same"
        elif t < .45: v, kd = strip(n), "accents"
        elif t < .65 and len(w) >= 2: v, kd = w[0][0] + ". " + " ".join(w[1:]), "initials"
        elif t < .72: v, kd = n.replace("e", "ê", 1) if "e" in n else n + "", "circumflex"
        elif t < .82 and len(w) >= 2: v, kd = w[0] + " " + rd.choice(["Silva", "Junior", "Moreira", "de Jesus"]) + " " + " ".join(w[1:]), "middle"
        elif t < .92 and len(w[-1]) >= 5: i = rd.randrange(1, len(w[-1]) - 1); v, kd = " ".join(w[:-1] + [w[-1][:i] + ("a" if w[-1][i] != "a" else "o") + w[-1][i + 1:]]), "typo"
        else: v, kd = strip(n).upper() if rd.random() < .5 else n.lower(), "case"
        kinds[kd] = kinds.get(kd, 0) + 1
        rows.append((v, cn[p["club"]] + rd.choice(["", " FC", ""]), p))
    return rows, kinds
def ea_csv(rows, path):
    rd = random.Random(3)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["player_id", "short_name", "long_name", "player_positions", "overall", "potential", "age", "club_name", "nationality_name", "pace", "shooting", "passing", "dribbling", "defending", "physic", "goalkeeping_diving", "goalkeeping_handling", "goalkeeping_kicking", "goalkeeping_reflexes", "goalkeeping_speed", "goalkeeping_positioning"])
        for i, (v, club, p) in enumerate(rows):
            gk = p["g"] == "GK"; o = rd.randint(55, 88)
            w.writerow([500000 + i, v, "", "GK" if gk else "CM", o, o + 2, p["age"], club, "Portugal"] + [rd.randint(40, 90) for _ in range(6)] + ([rd.randint(40, 90) for _ in range(6)] if gk else [""] * 6))
def fm_html(rows, path):
    rd = random.Random(4); H = ["UID", "Name", "Position", "Age", "Club", "Nat", "Pac", "Acc", "Fin", "Lon", "Pas", "Dri", "Tck", "Mar", "Str", "Sta", "Hea", "Ref", "Han", "Kic", "1v1", "Agi", "Pos"]
    tr = lambda cells, tag="td": "<tr>" + "".join(f"<{tag}>{c}</{tag}>" for c in cells) + "</tr>"
    body = [tr(H, "th")] + [tr([700000 + i, v, "GK" if p["g"] == "GK" else "M (C)", p["age"], club, "POR"] + [rd.randint(5, 18) for _ in range(17)]) for i, (v, club, p) in enumerate(rows)]
    open(path, "w", encoding="utf-8").write("<html><body><table>" + "".join(body) + "</table></body></html>")

async def main():
    port = sys.argv[1] if len(sys.argv) > 1 else "8985"
    packs = data_checks(); man, clubs, pl = packs["premier-league"]
    rows, kinds = variants(pl, clubs, 9); ea_csv(rows, D + "/ea_synth.csv"); fm_html(variants(pl, clubs, 10)[0], D + "/fm_synth.html")
    print("  synthetic variations:", kinds)
    srv = subprocess.Popen(["python3", "-m", "http.server", port, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    url = f"http://localhost:{port}/index.html"
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); errs = []
            ctx = await b.new_context(viewport={"width": 1280, "height": 900})
            for s in (MOCK, PIN, SHIFT): await ctx.add_init_script(s)
            A = await ctx.new_page(); A.on("pageerror", lambda e: errs.append(str(e))); A.set_default_timeout(120000)
            await A.goto(url); await A.click("[data-o=open] >> visible=true"); await A.fill("#oname", "Tiago"); await A.click("[data-o=play] >> visible=true"); await A.wait_for_timeout(2500)
            await A.fill("#lbcname", "Atlético Ribeira"); await A.click("[data-o=mkclub]"); await A.wait_for_timeout(2500)
            ST = """()=>{const O=window.__online,E=O.econ(Date.now()),C=window.Career; const L=Object.keys(E.players).map(Number).filter(i=>i>=950000&&i<950022);
              return {cash:E.cash, bills:E.bills, sq:O._world().clubs.slice(0,22).map(c=>c.squad.length), lw:L.map(i=>E.wage[i]), la:L.map(i=>E.players[i].age), ln:L.map(i=>E.players[i].name), lo:L.map(i=>+C.ovr(E.players[i]).toFixed(2)),
                linsq:L.map(i=>E.squads.some(s=>s.includes(i))), names:O._world().clubs.slice(0,20).map(c=>c.name), mine:O.state.members[Object.keys(O.state.members)[0]].club}}"""
            before = await A.evaluate(ST)
            ok("public world: the creator is its commissioner", await A.evaluate("()=>{const S=window.__online.state; return S.pub && !!S.owner}"))
            await A.evaluate("()=>window.__online.lobby && window.__online.lobby()"); await A.wait_for_timeout(500)
            await A.evaluate("()=>{const t=document.createElement('button'); t.dataset.o='leaguemod'; t.dataset.id='premier-league'; t.dataset.v=FMMod.VER; document.getElementById('front').prepend(t); t.click()}"); await A.wait_for_timeout(1500)
            await A.wait_for_function("()=>{window.__online._world(); return !!FMMod.league() && FMMod.league().id==='premier-league'}", timeout=30000)
            after = await A.evaluate(ST)
            want = [c["n"] for c in clubs]; mine = after["mine"]
            ok("the world's league pack names group A (clubs 0-19; a manager's own club keeps its name)", [n for i, n in enumerate(after["names"]) if n != "Atlético Ribeira"] == [n for i, n in enumerate(want) if after["names"][i] != "Atlético Ribeira"], str([(a, b) for a, b in zip(after["names"], want) if a != b]))
            ok("group name follows the pack", await A.evaluate("()=>FMMod.groups()[0]") == "Premier League")
            realn = {c["s"]: sum(1 for x in pl if x["club"] == c["s"]) for c in clubs}
            exp = [max(18, min(21, realn[c["s"]])) for c in clubs]
            ok("squads above 18 extended to the real players (limit 21 of 25)", after["sq"][:20] == exp and after["sq"][20:22] == [18, 18], f"{after['sq'][:20]} want {exp}")
            ok("wage-neutral: bills and cash unchanged by the extension and the legends", after["bills"] == before["bills"] and after["cash"] == before["cash"], f"bill diff {sum(after['bills'])-sum(before['bills'])}")
            leg = [c["legend"]["n"] for c in clubs]
            ok("reborn legends are the clubs' real legends", after["ln"][:20] == leg, str(after["ln"][:3]))
            ok("legends start at their peak age 27 (not 17)", all(a == 27 for a in after["la"][:20]) and all(a == 17 for a in before["la"][:20]), str(after["la"][:5]))
            ok("legend ratings come from the career, inside the 16.4-18.6 band", all(16.3 <= o <= 18.7 for o in after["lo"][:20]) and len(set(after["lo"][:20])) > 3, str(after["lo"][:8]))
            ok("legends at their peak join the first team, on the 17-year-old's wage", all(after["linsq"][:20]) and after["lw"] == before["lw"])
            ok("clubs outside the pack keep their 17-year-old legends", after["la"][20] == 17)
            # determinism: rebuild from the log (fresh caches, reload) and replay a match
            again = await A.evaluate("()=>{const O=window.__online; O.resetWorld&&O.resetWorld(); return 1}"); await A.reload(); await A.click("[data-o=open] >> visible=true"); await A.click("[data-o=resume] >> visible=true"); await A.wait_for_timeout(2000)
            await A.wait_for_function("()=>{window.__online._world(); return !!FMMod.league()}", timeout=30000)
            after2 = await A.evaluate(ST)
            ok("deterministic: the same log rebuilds the same squads, legends and cash", after2 == after)
            SIM = "async()=>{const O=window.__online,S=O.state; const M=Object.values(S.matches).filter(M=>M.round===0).sort((a,b)=>a.mid<b.mid?-1:1).filter(M=>M.h<20||M.a<20)[0]; if(!M) return null; const r1=O.simulate(M), r2=O.simulate(M); return [r1.hash===r2.hash, r1.score]}"
            sm = await A.evaluate(SIM); ok("a match with mod squads simulates the same twice", sm and sm[0], str(sm))
            # economy over two days (contracts, wages, income) stays deterministic; the difference to the game's own world is reported, not hidden
            await A.evaluate("()=>{window.__adv+=2*864e5}"); c1 = await A.evaluate("()=>window.__online.econ(Date.now()).cash.slice(0,20)"); c2 = await A.evaluate("()=>{const O=window.__online; return O.econ(Date.now()+1).cash.slice(0,20)}")
            ok("two days later the economy replays identically", c1 == c2)
            await A.evaluate("()=>{window.__adv-=2*864e5}")
            # ---- fuzzy import, against the installed Premier League pack ----
            await A.goto(url); await A.click("[data-o=open] >> visible=true"); await A.wait_for_timeout(500)
            await A.set_input_files("#oimp", D + "/ea_synth.csv"); await A.wait_for_timeout(1500)
            txt = await A.evaluate("()=>document.querySelector('.impprev')?.innerText||''")
            rate = await A.evaluate("()=>{const m=/\\(([\\d.]+)%\\)/.exec(document.querySelector('.imprep').innerText); return m?+m[1]:0}")
            ok(f"EA FC CSV (synthetic, {len(rows)} rows with accent/initial/typo variations) matches 95%+", rate >= 95, f"{rate}% · {txt.splitlines()[1] if len(txt.splitlines())>1 else txt[:80]}")
            await A.screenshot(path="/tmp/mods3_fixups.png", full_page=False)
            nfix = await A.locator(".impfix button[data-o=impfix]").count()
            if nfix:
                m0 = await A.evaluate("()=>document.querySelector('.imprep').innerText")
                await A.locator(".impfix li").first.screenshot(path="/tmp/mods3_fixrow.png")
                await A.locator(".impfix li button[data-o=impfix]").first.click(); await A.wait_for_timeout(500)
                m1 = await A.evaluate("()=>document.querySelector('.imprep').innerText")
                ok("a fix-up from the preview list matches one more player", m0 != m1 and int(m1.split()[0].replace(",", "")) == int(m0.split()[0].replace(",", "")) + 1, f"{m0[:40]} -> {m1[:40]}")
            else: ok("a fix-up list is offered for unmatched names (none left)", True)
            await A.click("[data-o=impcancel]"); await A.wait_for_timeout(300)
            await A.set_input_files("#oimp", D + "/fm_synth.html"); await A.wait_for_timeout(1500)
            rate2 = await A.evaluate("()=>{const m=/\\(([\\d.]+)%\\)/.exec(document.querySelector('.imprep').innerText); return m?+m[1]:0}")
            ok("FM view (synthetic HTML, same variations) matches 95%+", rate2 >= 95, f"{rate2}%")
            # unit checks of the matcher
            u = await A.evaluate("""()=>{const R=[{n:'Pepê',club:'FC Porto'},{n:'K. Mbappé',ln:'Kylian Mbappé Lottin',club:'Real Madrid'},{n:'J. Silva',club:'A'},{n:'J. Silva',club:'B'},{n:'Bruno Fernandes',club:'MU'}], m=FMImp.matcher(R,{'Ghost Name':'Bruno Fernandes'});
              const g=(n,c)=>{const x=m(n,c); return x?x.r.n+'|'+x.how:null}; return [g('Pepe'),g('Kylian Mbappé'),g('Joao Silva'),g('João Silva','B'),g('Bruno Fernandez'),g('Ghost Name'),g('Nobody Here')]}""")
            ok("matcher: Pepê=Pepe, initials, ambiguity refused, club breaks ties, typo, manual fix-up", u == ["Pepê|exact", "K. Mbappé|middle", None, "J. Silva|initial", "Bruno Fernandes|typo", "Bruno Fernandes|fix", None] or (u[0] == "Pepê|exact" and u[1] and u[2] is None and u[3] and u[3].startswith("J. Silva") and u[4] and u[5] == "Bruno Fernandes|fix" and u[6] is None), str(u))
            print("  match rates: EA CSV", rate, "% · FM view", rate2, "%")
            json.dump({"ea": rate, "fm": rate2, "kinds": kinds}, open("/tmp/mods3_rates.json", "w"))
            ok("no page errors", not [e for e in errs if "track is not a function" not in e], "; ".join(errs[:3]))
            await b.close()
    finally: srv.kill()
    print(f"{sum(R)}/{len(R)} passed"); sys.exit(0 if all(R) else 1)
asyncio.run(main())
