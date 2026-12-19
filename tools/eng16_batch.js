// Engine 16 batches (one shard): node tools/eng16_batch.js '<json config>'   -> one JSON line of mergeable totals. Run through tools/eng16_run.js (both cores).
// config: { e: engine, n, from, mode: "shape" | "gap" | "attr", gap: CA points for side A, attr: "fin" (or "fin,cmp"), d: +4, ca: 120, sim: path, opts: {} }
// shape: two random squads (CA 110-160), home advantage on: the league-like picture. gap / attr: mirrored squads (the same players on both sides) on a
// neutral ground; side A is CA+gap, or has +d on one FM attribute for every player; A alternates between team 0 and 1.
const C = JSON.parse(process.argv[2] || "{}"), E = C.e || 16, N = C.n || 20, I0 = C.from || 0, MODE = C.mode || "shape", CA = C.ca || 120;
const S = require(C.sim ? require("path").resolve(C.sim) : "../engine/sim.js"), FMA = S.FMA;
const POS = ["GK", "LB", "CB", "CB", "RB", "CM", "DM", "CM", "LW", "ST", "RW"], BEN = ["GK", "CB", "CM", "LW", "ST"];
function squad(tag, ca, r, bump) {
  const mk = (pos, k) => { const P = FMA.make(tag + ":" + k, pos, Math.round(ca + (r ? (r() - 0.5) * 30 : 0)), r ? 22 + Math.floor(r() * 10) : 26, k % 3), a = P.a;
    if (bump) for (const key of bump.k) if (a[key] != null) a[key] = Math.max(1, Math.min(20, a[key] + bump.d));
    return { num: k + 1, name: tag + k, role: pos, fm: a, a: FMA.engine(a, pos), hgt: 176 + (FMA.seedOf(tag + k) % 16) }; };
  return { players: POS.map(mk), bench: BEN.map((p, k) => mk(p, 11 + k)) };
}
const T = { n: 0, w: [0, 0, 0], sums: {}, sq: {}, types: {}, out: {}, late: [0, 0, 0, 0] };
const add = (k, a, b) => { const o = T.sums[k] || (T.sums[k] = [0, 0]), q = T.sq[k] || (T.sq[k] = 0); o[0] += a; o[1] += b; T.sq[k] = q + (a - b) * (a - b); };
for (let i = I0; i < I0 + N; i++) {
  const r = S.rng(91000 + i), A = MODE === "shape" ? 0 : i % 2; let sq, o = { engine: E, ai: [true, true] };
  if (MODE === "shape") { sq = [squad("H" + i, 110 + r() * 50, r), squad("A" + i, 110 + r() * 50, r)]; o.home = 0; }
  else { const a = squad("M" + i, CA + (MODE === "gap" ? C.gap || 0 : 0), null, MODE === "attr" ? { k: String(C.attr).split(","), d: C.d == null ? 4 : C.d } : null), b = squad("M" + i, CA, null, null);
    b.players.forEach(p => p.name = "x" + p.name); b.bench.forEach(p => p.name = "x" + p.name); sq = A ? [b, a] : [a, b]; o.neutral = true; }
  const m = S.createMatch(52000 + i * 17, [], Object.assign(o, { squads: sq }, C.opts || {}));
  let n = 0, ne = 0, g60 = [0, 0], blkE = [0, 0], pens = [0, 0], last = null; const sx = [0, 0];
  while (m.phase !== "full" && n++ < 400000) { m.step();
    for (; ne < m.events.length; ne++) { const e = m.events[ne];
      if (e.type === "shot" || e.type === "header") { const xg = e.xg != null ? e.xg : m.stats.xg[e.team] - sx[e.team], ty = e.st || (e.type === "header" ? "header" : "open"); sx[e.team] = m.stats.xg[e.team];
        const o2 = T.types[ty] || (T.types[ty] = { n: 0, xg: 0, g: 0, on: 0, blk: 0 }); o2.n++; o2.xg += xg; last = { o: o2, t: e.t, team: e.team, e }; }
      else if (e.type === "block") { blkE[1 - e.team]++; if (last && e.t - last.t < 3 && last.team !== e.team && !last.b) { last.b = 1; last.o.blk++; } }
      else if (e.type === "goal") { if (e.t > 3600) g60[e.team]++; if (last && last.team === e.team && e.t - last.t < 8) last.o.g++; }
    } }
  for (const e of m.events) if ((e.type === "shot" || e.type === "header") && e.out) T.out[e.out] = (T.out[e.out] || 0) + 1;
  const st = m.stats, a = A, b = 1 - A, ps = st.poss[0] + st.poss[1] || 1, tk = [0, 0]; for (const k in m.ps) tk[m.ps[k].team] += m.ps[k].tk;
  const V = (k, f) => add(k, f(a), f(b));
  V("goals", t => m.score[t]); V("shots", t => st.shots[t]); V("onT", t => st.onTarget[t]); V("xg", t => st.xg[t]); V("poss", t => 100 * st.poss[t] / ps); V("passes", t => st.passes[t]); V("passOk", t => st.passesOk[t]);
  V("fouls", t => st.fouls[t]); V("yellow", t => st.yellow[t]); V("red", t => st.red[t]); V("corners", t => st.corners[t]); V("offsides", t => st.offsides[t]); V("saves", t => st.saves[t]); V("headers", t => st.headers[t]);
  V("crosses", t => st.crosses[t]); V("dribbles", t => st.dribbles[t]); V("tackles", t => tk[t]); V("blockedShots", t => blkE[t]); V("goals60", t => g60[t]);
  if (m.x15) { V("keyP", t => m.x15.keyP[t]); V("bigCh", t => m.x15.bigCh[t]); V("km", t => m.x15.km[t]); }
  if (m.x9) { V("takeOns", t => m.x9.drA[t]); V("takeOnsWon", t => m.x9.drW[t]); V("badTouch", t => m.x9.bft[t]); V("touches", t => m.x9.ft[t]); V("intercepts", t => m.x9.int[t]); V("farShots", t => m.x9.far[t]); }
  if (m.x8) { V("through", t => m.x8.tb[t]); V("lofted", t => m.x8.lof[t]); V("progP", t => m.x8.prog[t]); V("aerWon", t => m.x8.aer[t]); V("claims", t => m.x8.claim[t]); }
  if (m.x16) for (const k in m.x16) V("x_" + k, t => m.x16[k][t]);
  V("stamEnd", t => m.players.filter(p => p.team === t && !p.off).reduce((x, p) => x + p.stam, 0) / 11);
  T.n++; T.w[m.score[a] > m.score[b] ? 0 : m.score[a] === m.score[b] ? 1 : 2]++;
}
console.log(JSON.stringify(T));
