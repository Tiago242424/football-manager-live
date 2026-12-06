const L = require("fs").readFileSync(process.argv[2], "utf8").trim().split("\n").filter(Boolean).map(l => JSON.parse(l)), D = +process.env.D || 5, by = {};
for (const r of L) (by[r.a + "|" + r.i] = by[r.a + "|" + r.i] || {})[r.sg] = r;
const A = {}; for (const k in by) { const p = by[k]; if (!p[1] || !p[-1]) continue; const a = k.split("|")[0]; (A[a] = A[a] || []).push(p); }
const ms = v => { const n = v.length, m = v.reduce((x, y) => x + y, 0) / n, s = Math.sqrt(v.reduce((x, y) => x + (y - m) ** 2, 0) / (n - 1) / n); return [m, m / (s || 1)]; };
const f = (v, d = 2) => (v[0] >= 0 ? "+" : "") + v[0].toFixed(d) + " (" + v[1].toFixed(1) + ")";
console.log("per +5 for the whole squad (t in brackets)   n pairs / attr:", Object.values(A)[0].length);
{ const g = L.reduce((x, r) => x + r.gf + r.ga, 0) / L.length; console.log("goals per game over all runs:", g.toFixed(2)); }
console.log("attr  points        goals for     goals ag.     conversion    shots");
for (const a in A) { const P = A[a], sc = 5 / (2 * D), d = g => ms(P.map(p => (g(p[1]) - g(p[-1])) * sc));
  console.log(a.padEnd(5), f(d(r => r.pts)).padEnd(13), f(d(r => r.gf)).padEnd(13), f(d(r => r.ga)).padEnd(13), f(d(r => r.gf - r.xgf)).padEnd(13), f(d(r => r.sh), 1)); }
