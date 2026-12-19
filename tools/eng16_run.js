// Engine 16 batch runner: splits a batch over worker processes (both cores) and merges. node tools/eng16_run.js '<json config>' [workers=2] [out.json]
// Prints per-side means (A = home / stronger / boosted side), the A-B difference with its standard error, W-D-L, and the shot list by type.
const cp = require("child_process"), fs = require("fs"), path = require("path");
const C = JSON.parse(process.argv[2] || "{}"), WK = +process.argv[3] || 2, N = C.n || 40, per = Math.ceil(N / WK);
const jobs = []; for (let w = 0, f = C.from || 0, left = N; w < WK && left > 0; w++) { const n = Math.min(per, left); jobs.push(Object.assign({}, C, { n, from: f })); f += n; left -= n; }
function merge(L) { const T = { n: 0, w: [0, 0, 0], sums: {}, sq: {}, types: {}, out: {} };
  for (const t of L) { T.n += t.n; t.w.forEach((v, i) => T.w[i] += v); for (const k in t.sums) { const o = T.sums[k] || (T.sums[k] = [0, 0]); o[0] += t.sums[k][0]; o[1] += t.sums[k][1]; T.sq[k] = (T.sq[k] || 0) + t.sq[k]; }
    for (const k in t.types) { const o = T.types[k] || (T.types[k] = { n: 0, xg: 0, g: 0, on: 0, blk: 0 }); for (const x in t.types[k]) o[x] += t.types[k][x]; } for (const k in t.out || {}) T.out[k] = (T.out[k] || 0) + t.out[k]; }
  return T; }
function report(T) { const n = T.n, f = (v, d = 2) => +v.toFixed(d), R = { n, win: f(100 * T.w[0] / n, 1), draw: f(100 * T.w[1] / n, 1), loss: f(100 * T.w[2] / n, 1), m: {} };
  for (const k in T.sums) { const a = T.sums[k][0] / n, b = T.sums[k][1] / n, d = a - b, se = Math.sqrt(Math.max(0, T.sq[k] / n - d * d) / n); R.m[k] = [f(a), f(b), f(d), f(se), se ? f(d / se, 1) : 0]; }
  const S = T.sums; R.passPct = [f(100 * S.passOk[0] / S.passes[0], 1), f(100 * S.passOk[1] / S.passes[1], 1)]; R.onTpct = f(100 * (S.onT[0] + S.onT[1]) / (S.shots[0] + S.shots[1]), 1);
  R.totals = { goals: f((S.goals[0] + S.goals[1]) / n), shots: f((S.shots[0] + S.shots[1]) / n, 1), xg: f((S.xg[0] + S.xg[1]) / n), blocked: f((S.blockedShots[0] + S.blockedShots[1]) / n, 1) };
  R.types = {}; for (const k in T.types) { const o = T.types[k]; R.types[k] = { perMatch: f(o.n / n), xgPerShot: f(o.xg / o.n, 3), conv: f(100 * o.g / o.n, 1), blockedPct: f(100 * o.blk / o.n, 1) }; }
  R.out = T.out; return R; }
if (require.main === module) { let done = 0; const L = [];
  jobs.forEach(j => cp.execFile(process.execPath, [path.join(__dirname, "eng16_batch.js"), JSON.stringify(j)], { maxBuffer: 1 << 26 }, (err, out) => { if (err) { console.error(err); process.exit(1); } L.push(JSON.parse(out)); if (++done === jobs.length) { const T = merge(L), R = report(T); R.cfg = C;
    if (process.argv[4]) fs.writeFileSync(process.argv[4], JSON.stringify({ cfg: C, T, R })); console.log(JSON.stringify(R)); } })); }
module.exports = { merge, report };
