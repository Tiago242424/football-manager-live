// Attribute-value study on our engine, same design as FM Match Lab's Study 1: one attribute at a time, whole squad of team 0, -D and +D, paired on match and seed.
// node attrstudy.js shard shards pairs  (env ENGINE, D, ATTRS, OPTS) -> JSON lines {a, sign, i, pts, gd, gf, ga, xgf, xga, sh}
const S = require("./sim.js"), J = require("/tmp/replay/jobs.json"), [sh, n, N] = process.argv.slice(2).map(Number);
const E = +process.env.ENGINE || 4, D = +process.env.D || 5, AT = (process.env.ATTRS || "pac,sho,pas,dri,tac,hea,sta,kee").split(","), X = JSON.parse(process.env.OPTS || "{}");
const cl = v => Math.max(1, Math.min(20, v)); let k = 0;
for (let i = 0; i < N; i++) { const j = J[i % J.length], seed = (j.seed + Math.floor(i / J.length) * 7919) >>> 0;
  for (const a of AT) for (const sg of [-1, 1]) { if (k++ % n !== sh) continue;
    const o = JSON.parse(JSON.stringify(j.opts)); Object.assign(o, { engine: E, neutral: true, ai: [true, true] }, X);
    for (const p of o.squads[0].players.concat(o.squads[0].bench)) p.a[a] = cl(p.a[a] + sg * D);
    const m = S.createMatch(seed, [], o); let t = 0; while (m.phase !== "full" && t++ < 4e5) m.step();
    const [gf, ga] = m.score, st = m.stats;
    console.log(JSON.stringify({ a, sg, i, pts: gf > ga ? 3 : gf === ga ? 1 : 0, gf, ga, xgf: st.xg[0], xga: st.xg[1], sh: st.shots[0], sha: st.shots[1], pos: st.poss ? st.poss[0] : 0 })); } }
