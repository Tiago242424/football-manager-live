// identical squads on both sides; the only difference is who is at home (same design as the lab's Study 15)
const S = require("./sim.js"), J = require("/tmp/replay/jobs.json"), [sh, n, N] = process.argv.slice(2).map(Number), X = JSON.parse(process.env.OPTS || "{}"); const A = { n: 0, hp: 0, ap: 0, hg: 0, ag: 0 };
for (let i = sh + (+process.env.START || 0); i < N; i += n) { const j = J[i % J.length], o = JSON.parse(JSON.stringify(j.opts)); o.squads[1] = JSON.parse(JSON.stringify(o.squads[0])); Object.assign(o, { engine: +process.env.ENGINE || 5, home: 0, neutral: false, ai: [true, true] }, X);
  const m = S.createMatch((j.seed + i * 7919) >>> 0, [], o); let t = 0; while (m.phase !== "full" && t++ < 4e5) m.step(); const [h, a] = m.score; A.n++; A.hg += h; A.ag += a; A.hp += h > a ? 3 : h === a ? 1 : 0; A.ap += a > h ? 3 : h === a ? 1 : 0; }
console.log(JSON.stringify(A));
