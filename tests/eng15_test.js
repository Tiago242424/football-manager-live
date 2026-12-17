// Engine 15: engines 12-14 replay byte-identical to main's engine; engine 15 is deterministic and reports its extra stats.
// node tests/eng15_test.js [mainSimPath]  (default: `git show main:engine/sim.js` written to a temp file)
const fs = require("fs"), cp = require("child_process"), os = require("os"), path = require("path");
const S = require("../engine/sim.js"); let ref = process.argv[2];
if (!ref) { ref = path.join(os.tmpdir(), "sim_main_eng15.js"); fs.writeFileSync(ref, cp.execSync("git show main:engine/sim.js", { cwd: __dirname + "/.." })); }
const M = require(path.resolve(ref)), FMA = S.FMA; let fail = 0;
const ok = (n, c, x = "") => { console.log((c ? "PASS " : "FAIL ") + n, x); if (!c) fail++; };
const POS = ["GK", "LB", "CB", "CB", "RB", "CM", "DM", "CM", "LW", "ST", "RW"];
const sq = t => ({ players: POS.map((p, k) => { const P = FMA.make(t + k, p, 140, 26, k % 3); return { num: k + 1, name: t + k, role: p, fm: P.a, a: FMA.engine(P.a, p) }; }), bench: ["GK", "CB", "CM", "LW", "ST"].map((p, k) => { const P = FMA.make(t + "b" + k, p, 130, 24, 0); return { num: 12 + k, role: p, name: t + "b" + k, fm: P.a, a: FMA.engine(P.a, p) }; }) });
const play = (L, e, seed, fm) => { const m = L.createMatch(seed, [], Object.assign({ engine: e, ai: [true, true], home: 0 }, fm ? { squads: [sq("H"), sq("A")] } : {})); let n = 0; while (m.phase !== "full" && n++ < 400000) m.step(); return m; };
for (const e of [12, 13, 14]) for (const fm of [false, true]) { const a = play(S, e, 4242, fm), b = play(M, e, 4242, fm); ok(`engine ${e}${fm ? " (FM squads)" : ""} identical to main`, S.hash(a) === M.hash(b), S.hash(a) + " " + M.hash(b)); }
const x = play(S, 15, 777, true), y = play(S, 15, 777, true);
ok("engine 15 deterministic", S.hash(x) === S.hash(y), S.hash(x));
ok("engine 15 reports big chances, key passes, distance", x.x15 && x.x15.km[0] > 80 && x.x15.km[0] < 140 && x.x15.keyP[0] + x.x15.keyP[1] > 0, JSON.stringify(x.x15 && { b: x.x15.bigCh, k: x.x15.keyP, km: x.x15.km.map(v => +v.toFixed(1)) }));
process.exit(fail ? 1 : 0);
