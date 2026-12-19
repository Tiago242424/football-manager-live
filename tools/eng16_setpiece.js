// Set-piece attributes measured directly: N penalties and N direct free kicks (22 m, central) for the home side, with and without +4 on one attribute.
// node tools/eng16_setpiece.js [n=150] [simPath]   -> goals and on-target per 100 kicks
const N = +process.argv[2] || 150, S = require(process.argv[3] ? require("path").resolve(process.argv[3]) : "../engine/sim.js"), FMA = S.FMA;
const POS = ["GK", "LB", "CB", "CB", "RB", "CM", "DM", "CM", "LW", "ST", "RW"];
const sq = (t, bump, gk) => ({ players: POS.map((p, k) => { const P = FMA.make(t + k, p, 124, 26, k % 3); if (bump && (gk ? p === "GK" : p !== "GK")) for (const b of bump.split(",")) P.a[b] = Math.max(1, Math.min(20, P.a[b] + 4)); return { num: k + 1, name: t + k, role: p, fm: P.a, a: FMA.engine(P.a, p) }; }), bench: [] });
function run(kind, bumpH, bumpA) { let g = 0, on = 0, n = 0;
  for (let i = 0; i < N; i++) { const m = S.createMatch(9000 + i, kind === "fk" ? [{ tick: 0, team: 0, key: "fk", value: { mode: "shoot" } }] : [], { engine: 16, ai: [true, true], neutral: true, squads: [sq("H", bumpH), sq("A", bumpA, true)] });
    for (let k = 0; k < 200; k++) m.step(); const gx = m._.right(0) ? 105 : 0, d = gx === 0 ? 1 : -1;
    if (kind === "pen") m._.setRestart("penalty", 0, gx + d * 11, 34, 5); else m._.setRestart("freekick", 0, gx + d * 22, 34 + ((i % 5) - 2) * 3, 3);
    const e0 = m.events.length, s0 = m.score[0]; let k = 0, shot = null; while (k++ < 9000 && !shot) { m.step(); shot = m.events.slice(e0).find(e => e.type === "shot" && e.team === 0); } for (k = 0; k < 150; k++) m.step();
    if (shot) { n++; if (m.score[0] > s0) g++; if (shot.out === "goal" || shot.out === "saved") on++; } }
  return { kicks: n, goalsPer100: +(100 * g / n).toFixed(1), onTargetPer100: +(100 * on / n).toFixed(1) }; }
const out = { penalty: { base: run("pen"), "pen+4": run("pen", "pen"), "cmp+4": run("pen", "cmp"), "keeper one,ref+4": run("pen", null, "one,ref") }, freekick: { base: run("fk"), "fre+4": run("fk", "fre"), "fre-4 (base vs +4 other way)": null } };
delete out.freekick["fre-4 (base vs +4 other way)"]; console.log(JSON.stringify(out, null, 1));
