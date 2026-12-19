// Which FM attributes can change a match at all? For each attribute: +4 for every home player, same seed, compare the match hash after N minutes with the
// unchanged match. Identical hash = the engine never read it (a dead stat). node tools/eng16_dead.js <engine> [minutes=30] [simPath|-] [attr,attr]
const E = +process.argv[2] || 16, MIN = +process.argv[3] || 30, S = require(process.argv[4] && process.argv[4] !== "-" ? require("path").resolve(process.argv[4]) : "../engine/sim.js"), FMA = S.FMA;
const POS = ["GK", "LB", "CB", "CB", "RB", "CM", "DM", "CM", "LW", "ST", "RW"];
const sq = (t, bump) => ({ players: POS.map((p, k) => { const P = FMA.make(t + k, p, 124, 26, k % 3); if (bump) P.a[bump] = Math.max(1, Math.min(20, P.a[bump] + 4)); return { num: k + 1, name: t + k, role: p, fm: P.a, a: FMA.engine(P.a, p) }; }), bench: [] });
const play = bump => { const m = S.createMatch(4321, [], { engine: E, ai: [true, true], home: 0, squads: [sq("H", bump), sq("A")] }); let n = 0; while (m.phase !== "full" && n++ < MIN * 3000) m.step(); return S.hash(m); };
const h0 = play(null), G = FMA.G, out = { engine: E, minutes: MIN, dead: [], live: [] };
for (const k of process.argv[5] ? process.argv[5].split(",") : G.tech.concat(G.ment, G.phys, G.gk, G.hid)) (play(k) === h0 ? out.dead : out.live).push(k);
console.log(JSON.stringify(out));
