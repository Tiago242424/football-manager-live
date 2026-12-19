// Engine 16: engines 12-15 replay byte-identical to main's engine; engine 16 is deterministic, every visible FM attribute feeds a context and changes a match,
// shots carry a type, their own xG and an outcome.   node tests/eng16_test.js [mainSimPath]
const fs = require("fs"), cp = require("child_process"), os = require("os"), path = require("path");
const S = require("../engine/sim.js"); let ref = process.argv[2];
if (!ref) { ref = path.join(os.tmpdir(), "sim_main_eng16.js"); fs.writeFileSync(ref, cp.execSync("git show main:engine/sim.js", { cwd: __dirname + "/..", maxBuffer: 1 << 26 })); }
const M = require(path.resolve(ref)), FMA = S.FMA; let fail = 0;
const ok = (n, c, x = "") => { console.log((c ? "PASS " : "FAIL ") + n, x); if (!c) fail++; };
const POS = ["GK", "LB", "CB", "CB", "RB", "CM", "DM", "CM", "LW", "ST", "RW"];
const sq = (t, bump) => ({ players: POS.map((p, k) => { const P = FMA.make(t + k, p, 124, 26, k % 3); if (bump) P.a[bump] = Math.min(20, P.a[bump] + 4); return { num: k + 1, name: t + k, role: p, fm: P.a, a: FMA.engine(P.a, p) }; }), bench: ["GK", "CB", "CM", "LW", "ST"].map((p, k) => { const P = FMA.make(t + "b" + k, p, 120, 24, 0); return { num: 12 + k, role: p, name: t + "b" + k, fm: P.a, a: FMA.engine(P.a, p) }; }) });
const play = (L, e, seed, fm, ticks, bump) => { const m = L.createMatch(seed, [], Object.assign({ engine: e, ai: [true, true], home: 0 }, fm ? { squads: [sq("H", bump), sq("A")] } : {})); let n = 0; while (m.phase !== "full" && n++ < (ticks || 400000)) m.step(); return m; };
for (const e of [12, 13, 14, 15]) for (const fm of [false, true]) { const a = play(S, e, 4242, fm), b = play(M, e, 4242, fm); ok(`engine ${e}${fm ? " (FM squads)" : ""} identical to main`, S.hash(a) === M.hash(b), S.hash(a) + " " + M.hash(b)); }
const x = play(S, 16, 777, true), y = play(S, 16, 777, true);
ok("engine 16 deterministic", S.hash(x) === S.hash(y), S.hash(x));
const z = play(S, 16, 778, false); ok("engine 16 plays squads without FM attributes (derives them)", z.phase === "full" && z.stats.passes[0] > 200, z.score.join("-"));
const shots = x.events.filter(e => e.type === "shot" || e.type === "header");
ok("every shot has a type, an xG and an outcome", shots.length > 5 && shots.every(e => S.SHOT16[e.st] && e.xg >= 0.01 && e.xg <= 0.95 && /^(goal|saved|blocked|off|post|on)$/.test(e.out)), shots.length + " shots: " + [...new Set(shots.map(e => e.st))].join(","));
ok("shot xG adds up to the team xG", Math.abs(shots.reduce((t, e) => t + e.xg, 0) - x.stats.xg[0] - x.stats.xg[1]) < 0.01 * shots.length + 0.01);
ok("goals are marked on their shots", x.events.filter(e => e.type === "goal").length >= shots.filter(e => e.out === "goal").length);
const used = new Set(); for (const c in S.CTX16) for (const k in S.CTX16[c]) used.add(k); used.add("ldr");
const vis = FMA.G.tech.concat(FMA.G.ment, FMA.G.phys, FMA.G.gk), miss = vis.filter(k => !used.has(k));
ok("every visible FM attribute feeds an engine context", miss.length === 0, miss.join(","));
const T = 45000, h0 = S.hash(play(S, 16, 99, true, T)), same = [];   // 15 minutes of football with +4 on one attribute for the home side
for (const k of ["pas", "vis", "dec", "fir", "cmp", "acc", "agi", "str", "bal", "sta", "nat", "wor", "tea", "otb", "ant", "pos", "cnt", "mar", "tck", "agg", "bra", "dri", "fla", "tec", "pac", "jum", "hea", "cro", "det", "ref"]) if (S.hash(play(S, 16, 99, true, T, k)) === h0) same.push(k);
ok("+4 on an attribute changes the match (30 attributes, 15 minutes each)", same.length === 0, same.join(","));
const d0 = M.hash(play(M, 15, 99, true, T)), dead = ["wor", "tea", "otb", "agg", "str", "bal", "cro", "det", "fla"].filter(k => M.hash(play(M, 15, 99, true, T, k)) === d0);
ok("the same attributes were dead in engine 15 (sample)", dead.length >= 8, dead.join(","));
process.exit(fail ? 1 : 0);
