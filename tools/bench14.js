// Seeded benchmark: node tools/bench14.js [matches] [engine]. Prints per-team goals, shots, corners, on target, fouls over N matches (same seeds for every engine).
const S = require("../engine/sim.js"); const N = +process.argv[2] || 60, E = +process.argv[3] || 13, OFF = +process.argv[4] || 0;   // OFF: first seed index, so a run can be split over cores
const A = { g: 0, sh: 0, ot: 0, co: 0, fo: 0, xg: 0, off: 0, y: 0 }; const t0 = Date.now();
for (let i = 0; i < N; i++) { const m = S.createMatch(5000 + (OFF + i) * 31, [], { engine: E, ai: [true, true] }); let n = 0; while (m.phase !== "full" && n++ < 400000) m.step(); const st = m.stats;
  A.g += m.score[0] + m.score[1]; for (const k of [0, 1]) { A.sh += st.shots[k]; A.ot += st.onTarget[k]; A.co += st.corners[k]; A.fo += st.fouls[k]; A.xg += st.xg[k]; A.off += st.offsides[k]; } A.y += st.yellow[0] + st.yellow[1]; }
if (process.argv[5] === "raw") { console.log(JSON.stringify(A)); process.exit(0); }
const f = (v, d) => (v / d).toFixed(2);
console.log(JSON.stringify({ engine: E, N, goalsPerMatch: +f(A.g, N), shotsPerTeam: +f(A.sh, 2 * N), onTargetPerTeam: +f(A.ot, 2 * N), cornersPerTeam: +f(A.co, 2 * N), foulsPerTeam: +f(A.fo, 2 * N), offsidesPerTeam: +f(A.off, 2 * N), yellowsPerMatch: +f(A.y, N), msPerMatch: Math.round((Date.now() - t0) / N) }));
