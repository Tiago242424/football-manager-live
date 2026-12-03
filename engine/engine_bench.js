// Engine benchmark: realism stats and tactic A/B effects. node engine_bench.js [matches]
const S = require("./sim.js");
const N = +process.argv[2] || 40;
function run(seed, t0, t1, engine) {
  const script = [];
  for (const [team, t] of [[0, t0], [1, t1]]) for (const k in t) script.push({ tick: 0, team, key: k, value: t[k] });
  const m = S.createMatch(seed, script, { engine, ai: [false, false], neutral: true });
  let n = 0; while (m.phase !== "full" && n++ < 400000) m.step();
  return m;
}
function batch(label, t0, t1, engine) {
  const A = { g: [0, 0], sh: [0, 0], ot: [0, 0], xg: [0, 0], poss: [0, 0], pa: [0, 0], pok: [0, 0], fo: [0, 0], co: [0, 0], off: [0, 0], cr: [0, 0], w: 0, d: 0, l: 0, avgX: [0, 0] };
  const t = Date.now();
  for (let i = 0; i < N; i++) {
    const m = run(1000 + i * 7, t0, t1, engine), st = m.stats;
    for (const k of [0, 1]) { A.g[k] += m.score[k]; A.sh[k] += st.shots[k]; A.ot[k] += st.onTarget[k]; A.xg[k] += st.xg[k]; A.pa[k] += st.passes[k]; A.pok[k] += st.passesOk[k]; A.fo[k] += st.fouls[k]; A.co[k] += st.corners[k]; A.off[k] += st.offsides[k]; A.cr[k] += st.crosses[k];
      const ps = st.poss[0] + st.poss[1] || 1; A.poss[k] += st.poss[k] / ps; }
    if (m.score[0] > m.score[1]) A.w++; else if (m.score[0] === m.score[1]) A.d++; else A.l++;
  }
  const f = (a, d = 1) => a.map(v => (v / N).toFixed(d)).join("–");
  console.log(`${label.padEnd(28)} goals ${f(A.g, 2)} | shots ${f(A.sh)} | onT ${f(A.ot)} | xG ${f(A.xg, 2)} | poss ${A.poss.map(v => Math.round(v / N * 100)).join("–")}% | passes ${f(A.pa, 0)} (${A.pok.map((v, k) => Math.round(v / A.pa[k] * 100)).join("/")}%) | fouls ${f(A.fo)} | corners ${f(A.co)} | offs ${f(A.off)} | crosses ${f(A.cr)} | W-D-L ${A.w}-${A.d}-${A.l} | ${((Date.now() - t) / N | 0)}ms/match`);
}
const E = +process.argv[3] || 2;
batch("same tactics", {}, {}, E);
batch("attacking v balanced", { mentality: 1 }, {}, E);
batch("defensive v balanced", { mentality: -1 }, {}, E);
batch("high press v low", { press: 2 }, { press: 0 }, E);
batch("fast tempo v slow", { tempo: 2 }, { tempo: 0 }, E);
batch("wide v narrow", { width: 2 }, { width: 0 }, E);
if (E === 2) {
  batch("long passing v short", { passing: 2 }, { passing: 0 }, E);
  batch("flanks v through middle", { focus: 1 }, { focus: 2 }, E);
  batch("counter v balanced", { counter: 1, mentality: -1 }, { mentality: 1 }, E);
  batch("high line v deep", { line: 2 }, { line: 0 }, E);
}
