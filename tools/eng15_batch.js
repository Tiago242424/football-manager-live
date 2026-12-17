// Engine 15 diagnosis batch: node tools/eng15_batch.js <engine> <matches> [simPath] [from]   (RAW=1 prints mergeable totals; tools/eng15_merge.js adds shards)
// FM-attribute squads (engine 13+ plays on them). Prints one JSON summary: goals, shots, on target, conversion and
// keeper save % by distance band, xG calibration, header and set-piece share, home wins and draws, long-shot scorers.
const E = +process.argv[2] || 14, N = +process.argv[3] || 300;
const S = require(process.argv[4] && process.argv[4] !== "-" ? require("path").resolve(process.argv[4]) : "../engine/sim.js"), FMA = S.FMA;
const POS = ["GK", "LB", "CB", "CB", "RB", "CM", "DM", "CM", "LW", "ST", "RW"];
function squad(r, ca, tag) {
  const mk = (pos, k) => { const P = FMA.make(tag + ":" + k, pos, Math.round(ca + (r() - 0.5) * 30), 22 + Math.floor(r() * 10), Math.floor(r() * 3));
    return { num: k + 1, name: tag + k, role: pos, fm: P.a, a: FMA.engine(P.a, pos), hgt: 172 + Math.floor(r() * 22) }; };
  return { players: POS.map(mk), bench: ["GK", "CB", "CM", "LW", "ST"].map((p, k) => mk(p, 11 + k)) };
}
const band = (d, head) => head ? "head" : d < 12 ? "box<12" : d < 18 ? "12-18" : d < 25 ? "18-25" : "25+";
const B = {}; const bb = k => B[k] || (B[k] = { sh: 0, ot: 0, g: 0, xg: 0, sv: 0 });
const T = { g: 0, sh: 0, ot: 0, xg: 0, head: 0, sp: 0, pen: 0, hw: 0, dr: 0, aw: 0, own: 0, n: 0, far: 0 }, LS = {};
const I0 = +process.argv[5] || 0;
for (let i = I0; i < I0 + N; i++) {
  const r = S.rng(77000 + i), caH = 110 + r() * 50, caA = 110 + r() * 50;
  const m = S.createMatch(31000 + i * 13, [], { engine: E, ai: [true, true], home: 0, squads: [squad(r, caH, "H" + i), squad(r, caA, "A" + i)], ...JSON.parse(process.env.OPTS || "{}") });
  let n = 0, ne = 0, lastShot = [null, null], xg0 = [0, 0], lastRs = null, rsT = -99, open = [];
  while (m.phase !== "full" && n++ < 400000) {
    if (m.phase === "dead" && m.restart) { lastRs = m.restart.type; rsT = m.time; }
    m.step();
    for (; ne < m.events.length; ne++) { const e = m.events[ne];
      if (e.type === "shot" || e.type === "header") { const t = e.team, x = m.stats.xg[t] - xg0[t]; xg0[t] = m.stats.xg[t];
        const head = e.type === "header", d = head ? 8 : e.d, k = band(d, head), rec = { k, onT: head ? m.shot && m.shot.onT : e.onT, num: e.num, name: e.name, t: e.t, sp: m.time - rsT < 12 && /corner|freekick|throw/.test(lastRs) };
        if (lastRs === "penalty" && m.time - rsT < 3) rec.k = "pen";
        lastShot[t] = rec; const o = bb(rec.k); o.sh++; o.xg += x; if (rec.onT) o.ot++; open.push(rec); }
      if (e.type === "save") { const s = lastShot[1 - e.team]; if (s && !s.saved) { s.saved = true; bb(s.k).sv++; } }
      if (e.type === "goal" || e.type === "owngoal") { if (e.type === "owngoal") { T.own++; continue; } const s = lastShot[e.team];
        const k = s && m.time - s.t < 8 ? s.k : "other"; bb(k).g++; if (k === "head") T.head++; if (k === "pen") T.pen++; if (s && s.sp) T.sp++;
        if (k === "25+" || k === "18-25") { const nm = e.name || e.num; LS[nm] = (LS[nm] || 0) + 1; } } }
  }
  const st = m.stats; T.n++; T.g += m.score[0] + m.score[1]; T.sh += st.shots[0] + st.shots[1]; T.ot += st.onTarget[0] + st.onTarget[1]; T.xg += st.xg[0] + st.xg[1];
  if (m.x9) T.far += m.x9.far[0] + m.x9.far[1];
  if (m.score[0] > m.score[1]) T.hw++; else if (m.score[0] === m.score[1]) T.dr++; else T.aw++;
}
T.E = E;
if (process.env.RAW) { console.log(JSON.stringify({ E, T, B, LS })); process.exit(0); }
summary(T, B, LS);
function summary(T, B, LS) {
const f = (v, d = 2) => +v.toFixed(d), out = { engine: T.E, n: T.n, goals: f(T.g / T.n), shots: f(T.sh / T.n, 1), onTpct: f(100 * T.ot / T.sh, 1), xg: f(T.xg / T.n), xgRatio: f(T.g / T.xg),
  farTries: f(T.far / T.n, 1), headerShare: f(100 * T.head / T.g, 1), setPieceShare: f(100 * T.sp / T.g, 1), penShare: f(100 * T.pen / T.g, 1), ownGoals: T.own,
  homeW: f(100 * T.hw / T.n, 1), draw: f(100 * T.dr / T.n, 1), awayW: f(100 * T.aw / T.n, 1), bands: {} };
let outside = 0; for (const k of ["box<12", "12-18", "18-25", "25+", "head", "pen", "other"]) { const o = B[k]; if (!o) continue; if (k === "18-25" || k === "25+") outside += o.g;
  out.bands[k] = { shots: f(o.sh / T.n, 2), conv: f(100 * o.g / Math.max(1, o.sh), 1), onT: f(100 * o.ot / Math.max(1, o.sh), 1), savePct: f(100 * o.sv / Math.max(1, o.ot), 1), goals: o.g, xgPerShot: f(o.xg / Math.max(1, o.sh), 3), gOverXg: f(o.g / Math.max(0.01, o.xg)) }; }
out.outsideBoxGoalShare = f(100 * outside / T.g, 1);   // shots from 18 m+ (outside the box, roughly)
out.longScorers = Object.entries(LS).sort((a, b) => b[1] - a[1]).slice(0, 8);
console.log(JSON.stringify(out, null, 1)); return out;
}
module.exports = { summary };
