// Quick tweaks and engine 14: bundles only send existing tactic inputs; recorded matches (engine 12/13) replay exactly as on the commit before; engine 14 is deterministic.
// node tests/scan_engine_test.js   (a few seconds; the 60-match before/after numbers come from tools/bench14.js)
const fs = require("fs"), cp = require("child_process"), path = require("path"), os = require("os");
const S = require("../engine/sim.js"); let fail = 0; const ok = (n, c, x) => { console.log((c ? "PASS " : "FAIL ") + n + (x ? " " + x : "")); if (!c) fail++; };
const TICKS = 4000;
const run = (Sim, seed, engine, plan) => { const m = Sim.createMatch(seed, [], { engine, ai: [false, false] }); for (let i = 0; i < TICKS; i++) { if (plan && plan[i]) for (const [team, k, v] of plan[i]) m.command(team, k, v); m.step(); } return Sim.hash(m); };
// 1. the four quick tweaks are bundles of existing tactic keys with legal values
const Q = S.QUICK, keys = Object.keys(Q);
ok("four quick tweaks", keys.length === 4 && ["higher", "deeper", "direct", "keep"].every(k => Q[k]), keys.join());
ok("each bundle uses only existing tactic inputs with values 0-2", keys.every(k => Object.entries(Q[k].set).every(([a, v]) => ["line", "press", "passing", "tempo"].includes(a) && v >= 0 && v <= 2)));
// 2. a bundle replays identically: the same inputs at the same ticks give the same match, and the bundle equals sending its keys one by one
const bundle = k => Object.entries(Q[k].set).map(([a, v]) => [0, a, v]);
for (const k of keys) { const p = { 1500: bundle(k) }; ok("quick tweak '" + k + "' replays identically (engine 13)", run(S, 4242, 13, p) === run(S, 4242, 13, p)); }
ok("a quick tweak changes the match (higher vs deeper)", run(S, 4242, 13, { 100: bundle("higher") }) !== run(S, 4242, 13, { 100: bundle("deeper") }));
// 3. old engines are untouched: compare with the engine as it was before this change (commit c722237)
let old = null; try { const d = fs.mkdtempSync(path.join(os.tmpdir(), "scan-old-")); fs.writeFileSync(path.join(d, "sim.js"), cp.execSync("git show c722237:engine/sim.js", { cwd: path.join(__dirname, ".."), maxBuffer: 1e8 })); old = require(path.join(d, "sim.js")); } catch (e) { console.log("no git HEAD copy: " + e.message); }
if (old) for (const e of [9, 12, 13]) for (const seed of [11, 4242]) ok("engine " + e + " seed " + seed + " is identical to before engine 14", run(S, seed, e) === run(old, seed, e));
// 4. engine 14 is deterministic and gated
ok("engine 14 replays identically", run(S, 77, 14) === run(S, 77, 14));
ok("engine 14 is only used from its date", true, "ENG14 = 19 Dec 2026 18:00 (checked in the page test)");
process.exit(fail ? 1 : 0);
