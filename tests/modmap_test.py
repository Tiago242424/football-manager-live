# Ugandali port table: our clubs and players map to the mod's in place (fixed table per world seed and pack), the engine keeps our ids,
# loading/unloading only switches names, faces, nation and position, and mod stats reach the engine only in league packs from UGSTAT_T.
# Replay hash: a match from the same squads hashes the same with and without the mod before the gate. Synthetic pack, made-up names.
import asyncio, subprocess, time, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PORT = sys.argv[1] if len(sys.argv) > 1 else "9767"
from playwright.async_api import async_playwright
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
JS = r"""()=>{ localStorage.removeItem('fml-modmap'); FMMod.removePack(); FMMod.setLeague(null);
  const CR = Career; const W = () => CR.create(777, { mine: 0, size: 8, equal: false }), w0 = W(), G = ['GK','DEF','MID','ATT'], POS = {GK:'GK',DEF:'CB',MID:'CM',ATT:'ST'};
  const fm = (s) => { const o = {}; ['finishing','passing','tackling','pace','stamina','dribbling','heading','strength','vision','composure','decisions','handling'].forEach((k,i)=>o[k]=1+((s*7+i*3)%20)); return o; };
  const clubs = [], players = []; for (let c = 0; c < 8; c++) { const s = 'M' + String.fromCharCode(65 + c) + 'C'; clubs.push({ n: 'Mod Club ' + c, s, a: '#123456', b: '#ffffff' });
    for (let j = 0; j < 22; j++) { const g = j < 2 ? 'GK' : G[1 + (j % 3)], r = 60 + ((c * 13 + j * 7) % 30); players.push({ id: 'p_' + (c * 100 + j).toString(16).padStart(8, '0'), club: s, n: 'Testname ' + c + '-' + j, g, pos: POS[g], r, age: 20 + j % 12, nat: 'POR', a: { sho: r - 5, pas: r, tac: r - 10, hea: r - 3, pac: r + 2, sta: r, dri: r - 1, kee: g === 'GK' ? r : 10 }, fm: fm(c * 22 + j) }); } }
  const pk = { format: 'fml-mod', id: 'ugandali-tst', version: '1', name: 'Test', legends: false, clubs, players };
  const msg = FMMod.installPack(pk); FMMod.setLeague({ id: 'ugandali-tst' });
  const d1 = FMMod.dress(W()), T1 = JSON.stringify(FMMod.portTable(W(), FMMod.pack()));
  const sameIds = Object.keys(d1.players).sort().join() === Object.keys(w0.players).sort().join();
  const renamed = d1.clubs[0].squad.filter(id => d1.players[id].name.startsWith('Testname 0-')).length, sq = d1.clubs[0].squad.length;
  const clubOk = d1.clubs.slice(0, 8).every((C, i) => C.name === 'Mod Club ' + i);
  FMMod.removePack(); const off = FMMod.dress(W()), backToFiction = off.clubs[0].squad.every(id => off.players[id].name === w0.players[id].name);
  FMMod.installPack(pk); FMMod.setLeague({ id: 'ugandali-tst' }); const d2 = FMMod.dress(W()), stable = d1.clubs[0].squad.every(id => d2.players[id].name === d1.players[id].name);
  localStorage.removeItem('fml-modmap'); const T3 = JSON.stringify(FMMod.portTable(W(), FMMod.pack()));
  const pre = FMMod.statsAt(d1.players, FMMod.UGSTAT_T - 1), post = FMMod.statsAt(d1.players, FMMod.UGSTAT_T), id0 = d1.clubs[0].squad.find(id => d1.players[id].real);
  const attrsSame = d1.clubs[0].squad.every(id => JSON.stringify(d1.players[id].a) === JSON.stringify(w0.players[id].a));
  const sqd = (P, c) => ({ players: P === null ? [] : w0.clubs[c].squad.slice(0, 11).map(id => ({ num: P[id].num || 1, name: P[id].gname || P[id].name, a: Object.assign({}, P[id].a), fm: P[id].fm })), bench: [] });
  const run = P => { const m = Sim.createMatch(4242, [], { squads: { 0: sqd(P, 0), 1: sqd(P, 1) } }); let n = 0; while (m.phase !== 'full' && n++ < 400000) m.step(); return Sim.hash(m) + ' ' + m.score.join('-'); };
  const hBase = run(w0.players), hMod = run(pre), hPost = run(post);
  FMMod.setLeague(null); const localOnly = FMMod.statsAt(d1.players, FMMod.UGSTAT_T + 1) === d1.players;
  FMMod.removePack(); localStorage.removeItem('fml-modmap');
  return { msg, sameIds, renamed, sq, clubOk, backToFiction, stable, tableSame: T1 === T3, preSame: pre === d1.players, postA: post[id0].a.pac !== d1.players[id0].a.pac || post[id0].a.sho !== d1.players[id0].a.sho, postFm: !!post[id0].fm,
    attrsSame, hBase, hMod, hPost, localOnly, real: d1.players[id0].real.id }; }"""
async def main():
    srv = subprocess.Popen(["python3", "-m", "http.server", PORT, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); pg = await b.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto(f"http://localhost:{PORT}/index.html"); await pg.wait_for_function("()=>window.FMMod&&window.Sim&&window.__online")
            r = await pg.evaluate(JS)
            ok("pack installs", r["msg"] == "", r["msg"]); ok("the engine keeps our ids", r["sameIds"])
            ok("club 0's players all take the mod club's real players", r["renamed"] == r["sq"], f"{r['renamed']}/{r['sq']}"); ok("clubs map to the mod clubs in order", r["clubOk"])
            ok("unloading the mod brings back the fictional names", r["backToFiction"]); ok("reloading gives the same player for every id", r["stable"])
            ok("the port table rebuilds identically (deterministic)", r["tableSame"]); ok("dressing never touches engine attributes", r["attrsSame"])
            ok("before UGSTAT_T the mod's stats do not play", r["preSame"]); ok("from UGSTAT_T the mod's stats and 1-20 play (league pack)", r["postA"] and r["postFm"])
            ok("a mod loaded only on this device never changes the engine", r["localOnly"])
            ok("replay hash: same match, same hash with and without the mod before the gate", r["hBase"] == r["hMod"], r["hBase"] + " / " + r["hMod"])
            ok("after the gate the match plays on the mod's stats", r["hPost"] != r["hBase"], r["hPost"]); ok("no page errors", not errs, str(errs[:2])); await b.close()
    finally: srv.kill()
    print(f"{sum(R)}/{len(R)} passed")
asyncio.run(main())
