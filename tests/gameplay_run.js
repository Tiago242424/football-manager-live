// Gameplay sample runner: node tests/gameplay_run.js <engine> <from> <to> [stride] [simPath]
// One JSON line per seeded match: stats, tactics, strength and sanity checks (stuck ball, players off the pitch).
const [E, A, B, ST] = process.argv.slice(2, 6).map(Number);
const S = require(process.argv[6] || "../engine/sim.js");
const W = S.PITCH.w, H = S.PITCH.h;
const SH = S.SHAPE;
function squad(r, lvl) {
  return { players: SH.map(([role], k) => ({ num: k + 1, name: "P" + k, a: S.makeAttrs(r, role, lvl) })),
    bench: ["GK", "CB", "CM", "LW", "ST"].map((role, k) => ({ num: 12 + k, role, name: "B" + k, a: S.makeAttrs(r, role, lvl - 0.5) })) };
}
for (let i = A; i < B; i += ST || 1) {
  const r = S.rng(9000 + i), strong = i % 2, lv = [11, 11]; lv[strong] = 12.2;
  const sq = [squad(r, lv[0]), squad(r, lv[1])];
  const tac = [0, 1].map(() => ({ line: Math.floor(r() * 3), mentality: Math.floor(r() * 3) - 1, press: Math.floor(r() * 3) }));
  const script = []; tac.forEach((t, team) => { for (const k in t) script.push({ tick: 0, team, key: k, value: t[k] }); });
  const m = S.createMatch(5000 + i, script, Object.assign({ engine: E, ai: [false, false], neutral: true, squads: sq }, JSON.parse(process.env.OPTS || "{}")));
  let n = 0, still = 0, maxStill = 0, offP = 0;
  while (m.phase !== "full" && n++ < 400000) {
    m.step();
    const b = m.ball;
    if (m.phase === "play" && !m.owner && Math.hypot(b.vx, b.vy) < 0.3) { still++; if (still > maxStill) maxStill = still; } else still = 0;
    if (n % 25 === 0) for (const p of m.players) if (!p.off && (p.x < -3 || p.x > W + 3 || p.y < -3 || p.y > H + 3)) offP++;
  }
  const st = m.stats, ps = st.poss[0] + st.poss[1] || 1;
  const offs = m.events.filter(e => e.type === "offside");
  console.log(JSON.stringify({ i, strong, tac, score: m.score, shots: st.shots, onT: st.onTarget, poss: st.poss[0] / ps, fouls: st.fouls, yellow: st.yellow, red: st.red,
    corners: st.corners, offsides: st.offsides, margins: offs.map(e => e.m == null ? null : e.m), stuck: maxStill * S.DT, offP, full: m.phase === "full" }));
}
