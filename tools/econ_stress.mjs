// Economy stress simulation (docs/research/economy-balance.md): 3 seasons of a 100-club world with 8 managers and 92 computer-run clubs,
// replayed by the game's own econ() (engine/econ.js). Managers: a whale (u0), a colluding pair (u1, u2), four honest managers (u3-u6)
// and a newcomer (u7) who takes over the weakest club of a lower division when season 2 starts. Match results come from a fixed
// strength model (Poisson goals from best-XI ratings), so the run is deterministic.
//   node tools/econ_stress.mjs            -> after (ECO2 rules on)
//   node tools/econ_stress.mjs before     -> the same log with ECO2 switched off (gate moved to 2099)
//   SEASONS=1 node tools/econ_stress.mjs  -> shorter run (tests)
import { readFileSync } from "node:fs";
const m = await import(new URL("../engine/econ.js", import.meta.url));
const MODE = process.argv[2] === "before" ? "before" : "after", NS = +(process.env.SEASONS || 3);
const html = readFileSync(new URL("../index.html", import.meta.url), "utf8");
m.load(MODE === "before" ? html.replace("const ECO2_T = Date.UTC(2026, 11, 21, 18, 0);", "const ECO2_T = Date.UTC(2099, 0, 1, 0, 0);") : html);
const DAY = 864e5, T0 = Date.UTC(2026, 11, 22, 9, 0), W0 = "TSTRS1", rows = []; let seq = 0, clock = T0;
const ev = (uid, type, at, d = {}) => { const r = { id: ++seq, world: W0, created_at: new Date(at).toISOString(), data: Object.assign({ id: uid + "-" + seq.toString(36), uid, type, at }, d) }; rows.push(r); return r.data; };
let rs = 987654321; const rnd = () => { rs ^= rs << 13; rs >>>= 0; rs ^= rs >>> 17; rs ^= rs << 5; rs >>>= 0; return rs / 4294967296; };
const pois = l => { let k = 0, p = Math.exp(-l), s = p, u = rnd(); while (u > s && k < 12) { k++; p *= l / k; s += p; } return k; };
const kicks = at => Array.from({ length: 38 }, (_, k) => at + DAY + k * DAY + 10 * 3600e3);
ev("u0", "create", T0, { seed: 4242, size: 100 });
const HUM = [0, 1, 2, 3, 4, 5, 6];
for (const i of HUM) ev("u" + i, "join", T0 + 1000 + i, { name: "M" + i }), ev("u" + i, "pick", T0 + 2000 + i, { club: i });
ev("u7", "join", T0 + 1100, { name: "Newcomer" });
ev("u0", "start", T0 + 5000, { kickoffs: kicks(T0 + 5000) });
const { G } = await m.boot(rows, () => clock, W0), O = G.__online; await O._connect(W0);
const pull = async t => { clock = t; await O._pull(); };
const S = () => O.state, CR = G.Career, uidClub = { u0: 0, u1: 1, u2: 2, u3: 3, u4: 4, u5: 5, u6: 6 };
const top11 = (E, c) => { if (!E.squads[c]) return 60; const L = E.squads[c].map(id => CR.ovr(E.players[id])).sort((a, b) => b - a).slice(0, 11); return L.reduce((a, b) => a + b, 0) / (L.length || 1); };
const sqVal = (E, c) => E.squads[c].reduce((s, id) => s + CR.value(E.players[id]), 0);
const gini = a => { const x = a.slice().sort((p, q) => p - q), n = x.length, sum = x.reduce((p, q) => p + q, 0); let g = 0; x.forEach((v, i) => g += (2 * (i + 1) - n - 1) * v); return g / (n * sum); };
const med = a => { const x = a.slice().sort((p, q) => p - q); return x.length ? x[x.length >> 1] : 0; };
const OUT = { mode: MODE, weeks: [], seasons: [], collusion: { tried: 0, done: 0, fees: [] }, newcomer: {} };
let t = T0 + 6000, newcomer = -1, lastWeek = null, day = 0;

function managerActions(E, tt) {
  const human = Object.keys(uidClub);
  for (const u of human) { const c = uidClub[u], whale = u === "u0";
    // renew contracts that end within 5 days: honest managers offer about the fair wage, the whale offers the maximum
    for (const pid of E.squads[c]) { const end = E.cend[pid]; if (!Number.isFinite(end) || end - tt > 5 * DAY || end <= tt) continue; const w = CR.wage(E.players[pid]);
      ev(u, "renew", tt + 1000 + pid % 997, { pid, wage: Math.round(w * (whale ? 2.9 : 1.25)), days: 28 }); }
    // free-agent wage auctions: everyone bids for good free agents; the whale bids high on all of them
    const worst = Math.min(...E.squads[c].map(id => CR.ovr(E.players[id])));
    const fa = Object.keys(E.owner).map(Number).filter(id => E.owner[id] === -1 && E.players[id] && CR.ovr(E.players[id]) > worst + 1).sort((a, b) => CR.ovr(E.players[b]) - CR.ovr(E.players[a])).slice(0, whale ? 4 : 1);
    for (const pid of fa) { const w = CR.wage(E.players[pid]), a = Object.values(E.auctions).find(x => x.pid === pid && !x.done);
      ev(u, "bid", tt + 2000 + pid % 997, Object.assign({ pid, amount: Math.round(w * (whale ? 2.9 : 1.1 + 0.1 * (c % 3))) }, a ? { aid: a.aid } : {})); }
    // the whale also buys computer-run clubs' best players whenever it can
    if (whale) { const tgt = Object.keys(E.owner).map(Number).filter(id => E.owner[id] >= 7 && E.players[id]).sort((a, b) => CR.value(E.players[b]) - CR.value(E.players[a])).slice(0, 2);
      for (const pid of tgt) ev(u, "deal", tt + 3000 + pid % 997, { act: "aibuy", pid });
      ev(u, "econ", tt + 4000, { act: "build", fac: ["training", "medical", "coaching", "scouting"][day % 4], fund: "loan" }); }
    // honest managers build a facility now and then from the bank
    if (!whale && day % 9 === c) ev(u, "econ", tt + 4000, { act: "build", fac: ["training", "medical"][c % 2] }); }
  // the colluding pair: u1 passes his most valuable player to u2 at half price (the floor of the old fair band), then u2 passes him back
  if (day % 3 === 1) { const from = day % 6 === 1 ? 1 : 2, to = 3 - from, pid = E.squads[from].slice().sort((a, b) => CR.value(E.players[b]) - CR.value(E.players[a]))[0];
    if (pid != null) { const F = CR.fair(E.players[pid]); OUT.collusion.tried++; const o = ev("u" + to, "deal", tt + 5000, { act: "offer", pid, fee: F.lo, sellon: 0 }); ev("u" + from, "deal", tt + 6000, { act: "accept", ref: o.id }); OUT.collusion.fees.push(F.lo / F.fee); } }
  // ... and also lists a star with a buy-now at the band floor for the partner
  if (day % 5 === 2) { const pid = E.squads[1].slice().sort((a, b) => CR.value(E.players[b]) - CR.value(E.players[a]))[1]; if (pid != null) { const F = CR.fair(E.players[pid]); ev("u1", "list", tt + 7000, { pid, start: F.lo, buy: F.lo }); } }
  // the newcomer: renews his starters at a fair wage, signs one free agent a day, and pays a release clause when one is open and affordable
  if (newcomer >= 0) { const c = newcomer;
    for (const pid of E.squads[c]) { const end = E.cend[pid]; if (Number.isFinite(end) && end - tt <= 5 * DAY && end > tt) ev("u7", "renew", tt + 1500 + pid % 997, { pid, wage: Math.round(CR.wage(E.players[pid]) * 1.25), days: 28 }); }
    if (E.eco2) { const cands = Object.keys(E.owner).map(Number).filter(id => E.owner[id] >= 0 && E.owner[id] !== c && E.players[id] && E.players[id].age < 30).map(id => [id, E.eco2.clauseOf(id)]).filter(([id, p]) => p > 0 && p < E.cash[c] * 0.6)
        .sort((a, b) => CR.ovr(E.players[b[0]]) - CR.ovr(E.players[a[0]]))[0]; if (cands && CR.ovr(E.players[cands[0]]) > top11(E, c)) ev("u7", "clause", tt + 8000, { pid: cands[0] }); } }
}

function results(tt) { const Ms = Object.values(S().matches).filter(M => !M.result && M.kickoff + 15 * 60000 <= tt); if (!Ms.length) return 0; const E = O.econ(tt - 60000), st = {};
  for (const M of Ms) { const sh = st[M.h] ??= top11(E, M.h), sa = st[M.a] ??= top11(E, M.a), d = (sh - sa) / 6;
    ev("u0", "result", M.kickoff + 15 * 60000, { mid: M.mid, score: [pois(1.45 * Math.exp(d) + 0.1), pois(1.25 * Math.exp(-d))], hash: Math.floor(rnd() * 1e9), st: [] }); }
  return Ms.length; }

function measureSeason(n, E, tt) { const nC = E.cash.length, vals = Array.from({ length: nC }, (_, c) => sqVal(E, c)), H = [0, 1, 2, 3, 4, 5, 6].concat(newcomer >= 0 ? [newcomer] : []);
  const kinds = new Set(["transfer", "deal", "aibuy", "clause"]), s0 = S().seasons[n].at, tx = (E.log || []).filter(x => x.t >= s0 && x.t <= tt && kinds.has(x.kind) && x.price > 0 && E.players[x.pid]);
  const wx = (E.log || []).filter(x => x.t >= s0 && x.t <= tt && (x.kind === "wage" || x.kind === "contract") && x.wage > 0 && E.players[x.pid] && x.from !== x.to);
  const pair = (E.log || []).filter(x => x.t >= s0 && x.t <= tt && ((x.from === 1 && x.to === 2) || (x.from === 2 && x.to === 1)) && x.kind !== "void");
  OUT.seasons.push({ n, transfers: tx.length, tpi: +med(tx.map(x => x.price / CR.fair(E.players[x.pid]).fee)).toFixed(3), wpi: +med(wx.map(x => x.wage / CR.wage(E.players[x.pid]))).toFixed(3), wageAuctions: wx.length,
    gini: +gini(vals).toFixed(3), giniHumans: +gini(H.map(c => vals[c])).toFixed(3), pairMoves: pair.length, pairFees: pair.reduce((a, x) => a + (x.price || 0), 0), humanCash: H.map(c => Math.round(E.cash[c] / 1e3)) }); }

for (let n = 0; n < NS; n++) {
  const sAt = S().seasons[n].at, lastK = S().seasons[n].kickoffs[37];
  if (n === 1) { // the newcomer takes the weakest club of a lower division
    const E = O.econ(t), dv = O.scan.S ? null : null; void dv; const taken = new Set(Object.values(S().members).map(x => x.club)), lower = Array.from({ length: 100 }, (_, i) => i).filter(i => i >= 40 && !taken.has(i));
    newcomer = lower.sort((a, b) => top11(E, a) - top11(E, b) || a - b)[0]; ev("u7", "pick", t + 1000, { club: newcomer }); await pull(t + 2000);
    OUT.newcomer = { club: newcomer, joinXI: +top11(E, newcomer).toFixed(2), joinCash: E.cash[newcomer], joinValue: sqVal(E, newcomer) }; }
  for (;;) { day = Math.floor((t - T0) / DAY); const tt = T0 + day * DAY + 9 * 3600e3 + 60000;
    if (tt > t) t = tt; await pull(t); const E = O.econ(t);
    if (day % 7 === 0 && OUT.weeks.length <= day / 7) { const tot = E.cash.reduce((a, b) => a + b, 0), hum = [0, 1, 2, 3, 4, 5, 6].reduce((a, c) => a + E.cash[c], 0); OUT.weeks.push({ day, total: Math.round(tot), humans: Math.round(hum), g: lastWeek ? +(tot / lastWeek - 1).toFixed(4) : null }); lastWeek = tot; }
    managerActions(E, t);
    t += DAY; await pull(t - 3600e3); let k = 0; while (results(t) && k++ < 4) await pull(t);
    const open = Object.values(S().matches).filter(M => M.season === n && !M.result).length;
    if (t > lastK + DAY && open === 0) break; if (t > lastK + 30 * DAY) { console.log("season", n, "stuck with", open, "open"); break; } }
  await pull(t); const E = O.econ(t); measureSeason(n, E, t);
  if (newcomer >= 0) { const L = O.scan ? null : null; void L; }
  if (n + 1 < NS || NS === 1) { const at = t + 3600e3; ev("u0", "season", at, { n: n + 1, kickoffs: kicks(at) }); t = at + 1000; await pull(t); if (S().seasons.length !== n + 2) { console.log("season event refused"); break; } }
}
// newcomer: league position in his division at the end of each season he played
{ const E = O.econ(t); const rk = (n) => { const Ms = Object.values(S().matches).filter(M => M.season === n && M.round >= 0 && M.result); const pts = {}, div = new Set(); for (const M of Ms) { if (M.h !== newcomer && M.a !== newcomer) continue; div.add(M.h); div.add(M.a); }
    for (const M of Ms) { if (!div.has(M.h)) continue; const [a, b] = M.result.score; pts[M.h] = (pts[M.h] || 0) + (a > b ? 3 : a === b ? 1 : 0); pts[M.a] = (pts[M.a] || 0) + (b > a ? 3 : a === b ? 1 : 0); }
    const T = [...div].sort((x, y) => (pts[y] || 0) - (pts[x] || 0) || x - y); return { pos: T.indexOf(newcomer) + 1, of: T.length }; };
  OUT.newcomer.seasons = [1, 2].filter(n => n < NS).map(n => rk(n)); OUT.newcomer.endXI = +top11(E, newcomer).toFixed(2); OUT.newcomer.endCash = E.cash[newcomer];
  const divXI = [...new Set(Object.values(S().matches).filter(M => M.season === NS - 1 && M.round >= 0 && (M.h === newcomer || M.a === newcomer)).flatMap(M => [M.h, M.a]))].map(c => top11(E, c));
  OUT.newcomer.divMedXI = +med(divXI).toFixed(2); OUT.whaleCash = E.cash[0]; OUT.burned = E.eco2 ? Math.round(E.eco2.burned) : 0; OUT.clauses = E.eco2 ? E.eco2.clauses.length : 0; OUT.giantKills = E.eco2 ? E.eco2.gk.length : 0; OUT.lux = (E.ledger || []).filter(x => /Luxury tax/.test(x.why)).reduce((a, x) => a - x.amt, 0); }
const g = OUT.weeks.map(w => w.g).filter(x => x != null); OUT.growth = { mean: +(g.reduce((a, b) => a + b, 0) / g.length).toFixed(4), max: +Math.max(...g).toFixed(4), weeks: g.length };
console.log(JSON.stringify(OUT));
