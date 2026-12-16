# Balanced starting squads and the youth auction (FMBal): leagues created from BAL_T only. Pure checks on the world builder (every device and the
# server run the same function), plus the release plan and an old league left untouched.
import asyncio, subprocess, time, sys, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PORT = sys.argv[1] if len(sys.argv) > 1 else "9765"
from playwright.async_api import async_playwright
R = []
def ok(n, c, x=''): R.append(bool(c)); print(('PASS' if c else 'FAIL'), n, x, flush=True)
JS = r"""()=>{ const out = []; for (const seed of [777, 3473022557, 12345, 99, 2024, 31337]) for (const eq of [true]) {
    const S0 = { t0: FMBal.BAL_T + 3600e3, seed }, W = Career.create(seed, { mine: 0, size: 8, equal: eq }), G = FMBal.apply(W, S0), G2 = FMBal.apply(Career.create(seed, { mine: 0, size: 8, equal: eq }), S0), rp = FMBal.report(G);
    const ids = Object.keys(G.players).filter(id => G.players[id].club >= 0), maxR = Math.max(...ids.map(id => Career.R(Career.ovr(G.players[id])))), squadIds = [].concat(...G.clubs.filter(c => c && c.squad).map(c => c.squad));
    const ages = rp.clubs.map(m => m.age);
    out.push({ seed, eq, spread: +rp.spread.toFixed(2), depth: +rp.depthSpread.toFixed(2), cover: rp.clubs.every(m => m.ok), maxR: Math.max(...squadIds.map(id => Career.R(Career.ovr(G.players[id])))), same: JSON.stringify(G.clubs.map(c => c.squad)) === JSON.stringify(G2.clubs.map(c => c.squad)),
      clubsOk: squadIds.every(id => G.clubs[G.players[id].club] && G.clubs[G.players[id].club].squad.includes(+id)), ageSpread: +(Math.max(...ages) - Math.min(...ages)).toFixed(1), nProd: G.prodigies.length,
      prodOk: G.prodigies.every(p => p.age >= 17 && p.age <= 19 && Career.R(Career.ovr(p)) >= 63 && Career.R(Career.ovr(p)) <= 71 && p.potR >= 85), sizes: G.clubs.map(c => c.squad.length).join() === W.clubs.map(c => c.squad.length).join() }); }
  const W = Career.create(777, { mine: 0, size: 8, equal: true }), old = FMBal.apply(W, { t0: FMBal.BAL_T - 1, seed: 777 });
  const S0 = { t0: FMBal.BAL_T + 3600e3 }, G = FMBal.apply(Career.create(777, { mine: 0, size: 8, equal: true }), S0), D = 864e5;
  return { out, oldSame: old === W, due0: FMBal.due(S0, G, S0.t0).length, due1: FMBal.due(S0, G, S0.t0 + 2 * D).length, due14: FMBal.due(S0, G, S0.t0 + 15 * D).length, n: G.prodigies.length }; }"""
async def main():
    srv = subprocess.Popen(["python3", "-m", "http.server", PORT, "--directory", ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(); pg = await b.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
            await pg.goto(f"http://localhost:{PORT}/index.html"); await pg.wait_for_function("()=>window.FMBal&&window.Sim")
            r = await pg.evaluate(JS)
            for x in r["out"]:
                tag = f"seed {x['seed']} {'level' if x['eq'] else 'classic'}"
                ok(tag + ": best-XI spread <= 1.5", x["spread"] <= 1.5, x["spread"]); ok(tag + ": depth spread <= 1.5", x["depth"] <= 1.5, x["depth"])
                ok(tag + ": cover 2 GK / 6 DEF / 6 MID / 4 ATT everywhere", x["cover"]); ok(tag + ": nobody above 84", x["maxR"] <= 84, x["maxR"])
                ok(tag + ": deterministic, consistent clubs, same squad sizes", x["same"] and x["clubsOk"] and x["sizes"]); ok(tag + ": age mix within 3 years", x["ageSpread"] <= 3, x["ageSpread"])
                ok(tag + ": prodigies 17-19, 64-70 now, potential 85+", x["nProd"] >= 6 and x["prodOk"], x["nProd"])
            ok("leagues created before BAL_T are untouched", r["oldSame"])
            ok("release plan: none at the start, one after a day, four after two weeks", r["due0"] == 0 and r["due1"] == 1 and r["due14"] == 4, f"{r['due0']} {r['due1']} {r['due14']}")
            ok("no page errors", not errs, str(errs[:2])); await b.close()
    finally: srv.kill()
    print(f"{sum(R)}/{len(R)} passed")
asyncio.run(main())
